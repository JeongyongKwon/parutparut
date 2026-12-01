"""UNREGISTERED template: teammate may copy into api/app/api/flood_overlays.py.

This file is intentionally outside backend/api and is never imported by the
current application. See docs/FLOOD_OVERLAY_HANDOFF.md for registration order.
"""

import json
import sqlite3
import sys
from functools import lru_cache

from fastapi import APIRouter, HTTPException, Query, Response

from app.api.deps import resolve_backend_path

backend_root = resolve_backend_path()
if str(backend_root) not in sys.path:
    sys.path.insert(0, str(backend_root))

from flood_overlay import FloodOverlayStore, OverlayQueryError, OverlayTooLargeError

router = APIRouter(prefix="/api/flood-overlays", tags=["flood-overlays"])


@lru_cache
def get_store():
    return FloodOverlayStore(backend_root / "data" / "flood_overlay_data")


def unavailable():
    return HTTPException(status_code=503, detail="침수지도 데이터를 불러올 수 없습니다.")


@router.get("/catalog")
def catalog():
    try:
        return get_store().catalog()
    except (OSError, sqlite3.DatabaseError, RuntimeError, ValueError) as exc:
        raise unavailable() from exc


@router.get("/geojson")
def geojson(
    bbox: str = Query(..., description="west,south,east,north (경도,위도)"),
    mode: str = Query(default='auto', description='auto: 기본 통합 영역, 필터가 있으면 개별 레이어'),
    flood_type: list[str] | None = Query(default=None),
    return_period: list[int] | None = Query(default=None),
    district_code: list[str] | None = Query(default=None),
    limit: int = Query(default=2000, ge=1, le=10000),
    offset: int = Query(default=0, ge=0),
):
    try:
        bounds = [float(x) for x in bbox.split(",")]
        result = get_store().query(bbox=bounds, mode=mode, flood_types=flood_type, return_periods=return_period,
                                   district_codes=district_code, limit=limit, offset=offset)
    except OverlayTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except (OverlayQueryError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (OSError, sqlite3.DatabaseError, RuntimeError) as exc:
        raise unavailable() from exc
    return Response(content=json.dumps(result, ensure_ascii=False, separators=(",", ":")),
                    media_type="application/geo+json", headers={"Cache-Control": "public, max-age=300"})
