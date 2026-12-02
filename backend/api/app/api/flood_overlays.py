"""침수지도(기상 조건별 시나리오 영역) 조회 API. 지도 표시 전용이다.

- GET  /api/flood-overlays/catalog : 데이터 목록(격자·시나리오)
- POST /api/flood-overlays/geojson : 지도 범위(bbox) 안의 침수 영역을 GeoJSON으로 돌려준다.
  요청에 weather_by_grid가 없으면 서버가 추천과 같은 방식으로 현재 기상(또는 simulate_rain)을 조회해 쓴다.
  meta.next_offset이 null이 될 때까지 offset을 올려 다음 페이지를 조회한다.
"""
import json
import logging
import sqlite3
import sys
import time
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.pipeline.be_pipeline import _warning_status, _weather_rows

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/flood-overlays", tags=["flood-overlays"])

try:
    from app.api.deps import resolve_backend_path
    _BACKEND = Path(resolve_backend_path())
except Exception:  # 경로 도우미를 못 찾으면 이 파일 위치(backend/api/app/api)로 계산한다
    _BACKEND = Path(__file__).resolve().parents[3]

_WEATHER_TTL_SEC = 60  # 같은 기상으로 여러 페이지를 받을 때 기상청을 매번 부르지 않는다
_weather_cache: dict[bool, tuple[float, list[dict]]] = {}


def _unavailable() -> HTTPException:
    return HTTPException(status_code=503, detail="침수지도 데이터를 불러올 수 없습니다.")


@lru_cache
def get_store():
    # 가져오기 실패가 서버 전체를 멈추지 않도록, 모듈은 처음 쓸 때 불러온다
    if str(_BACKEND) not in sys.path:
        sys.path.insert(0, str(_BACKEND))
    from flood_overlay import FloodOverlayStore
    return FloodOverlayStore(_BACKEND / "data" / "flood_overlay_data")


@lru_cache
def _grids() -> frozenset[tuple[int, int]]:
    return frozenset((g["nx"], g["ny"]) for g in get_store().catalog()["grids"])


async def _current_weather(request: Request, simulate: bool) -> list[dict]:
    cached = _weather_cache.get(simulate)
    if cached and time.monotonic() - cached[0] < _WEATHER_TTL_SEC:
        return cached[1]
    client = request.app.state.http
    warnings: list[str] = []
    level, meta = await _warning_status(client, simulate, warnings)
    rows, _ = await _weather_rows(client, set(_grids()), simulate, warnings, level, meta)
    _weather_cache[simulate] = (time.monotonic(), rows)
    return rows


class OverlayRequest(BaseModel):
    bbox: list[float] | None = Field(default=None, min_length=4, max_length=4,
                                     description="west,south,east,north (경도,위도). 없으면 전체")
    simulate_rain: bool = Field(default=False, description="시연용 호우 가정(추천과 같은 값)")
    weather_by_grid: list[dict] | None = Field(default=None,
        description="추천 계산에 쓴 기상 행 목록([{nx,ny,weather}]). 없으면 서버가 조회")
    limit: int = Field(default=2000, ge=1, le=10000)
    offset: int = Field(default=0, ge=0)


@router.get("/catalog")
def catalog():
    try:
        return get_store().catalog()
    except (OSError, sqlite3.DatabaseError, RuntimeError, ValueError, KeyError, ImportError) as exc:
        log.exception("flood overlay catalog failed")
        raise _unavailable() from exc


@router.post("/geojson")
async def geojson(body: OverlayRequest, request: Request):
    from flood_overlay import OverlayQueryError, OverlayTooLargeError  # get_store가 경로를 먼저 맞춘다
    try:
        store = get_store()
        weather = body.weather_by_grid if body.weather_by_grid is not None else \
            await _current_weather(request, body.simulate_rain)
        result = await run_in_threadpool(
            store.query, weather_by_grid=weather, bbox=body.bbox, limit=body.limit, offset=body.offset)
    except OverlayTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except (OverlayQueryError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (OSError, sqlite3.DatabaseError, RuntimeError, KeyError, ImportError) as exc:
        log.exception("flood overlay query failed")
        raise _unavailable() from exc
    return Response(content=json.dumps(result, ensure_ascii=False, separators=(",", ":")),
                    media_type="application/geo+json", headers={"Cache-Control": "public, max-age=60"})
