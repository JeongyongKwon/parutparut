"""5단계: 경로 값 확보 + 운전시간·도보거리 상한 필터.

- USE_MOCK_ROUTES=true 이면 호출 없이 직선거리 기반 추정값을 쓴다 (쿼터 절약).
- 실제 호출이 실패한 값은 추정값으로 대신하고 source="estimate" 로 표시한다.
- 같은 (출발, 도착) 조합은 5분간 캐시한다.
"""
import asyncio
import time
from dataclasses import dataclass

import httpx

from app.clients import kakao_route
from app.clients.kakao_local import KakaoError
from app.core import rules
from app.core.config import settings
from app.core.geo import haversine_m
from app.schemas import Parking, Preferences

CONCURRENCY = 5
CACHE_TTL_SEC = 300


@dataclass
class RouteResult:
    drive_min: float
    walk_m: int
    driving_source: str = "estimate"
    walking_source: str = "estimate"
    source: str = "estimate" # "kakao" | "estimate"


_cache: dict[tuple, tuple[float, tuple[int, int]]] = {}


async def _cached(kind: str, fn, client, a: tuple[float, float], b: tuple[float, float]):
    key = (kind, round(a[0], 5), round(a[1], 5), round(b[0], 5), round(b[1], 5))
    hit = _cache.get(key)
    if hit and time.monotonic() - hit[0] < CACHE_TTL_SEC:
        return hit[1]
    value = await fn(client, a[0], a[1], b[0], b[1])
    _cache[key] = (time.monotonic(), value)
    return value


def estimate(lot: Parking, origin: tuple[float, float], dest: tuple[float, float]) -> RouteResult:
    to_lot = haversine_m(origin[0], origin[1], lot.latitude, lot.longitude)
    drive_min = (
        to_lot * rules.DRIVE_DETOUR / (rules.DRIVE_SPEED_KMH * 1000 / 60) + rules.DRIVE_BASE_MIN
    )
    walk_m = haversine_m(lot.latitude, lot.longitude, dest[0], dest[1]) * rules.WALK_DETOUR
    return RouteResult(drive_min=round(drive_min, 1), walk_m=int(round(walk_m)), source="estimate")


async def fetch_many(
    client: httpx.AsyncClient,
    origin: tuple[float, float],
    dest: tuple[float, float],
    lots: list[Parking],
) -> tuple[dict[int, RouteResult], list[str]]:
    """(parking_id → 경로, 호출 실패 메시지 목록). 실패한 값은 추정값으로 채워진다."""
    if settings.use_mock_routes:
        return {l.parking_id: estimate(l, origin, dest) for l in lots}, []
    if not lots:
        return {}, []

    sem = asyncio.Semaphore(CONCURRENCY)
    errors: list[str] = []

    async def one(lot: Parking) -> tuple[int, RouteResult]:
        est = estimate(lot, origin, dest)
        lot_pos = (lot.latitude, lot.longitude)
        async with sem:
            try:
                _, drive_sec = await _cached("drive", kakao_route.drive, client, origin, lot_pos)
                drive_min: float | None = round(drive_sec / 60, 1)
            except KakaoError as e:
                errors.append(str(e))
                drive_min = None
            try:
                walk_m, _ = await _cached("walk", kakao_route.walk, client, lot_pos, dest)
            except KakaoError as e:
                errors.append(str(e))
                walk_m = None
        both = drive_min is not None and walk_m is not None
        return lot.parking_id, RouteResult(
            drive_min=drive_min if drive_min is not None else est.drive_min,
            walk_m=walk_m if walk_m is not None else est.walk_m,
            source="kakao" if both else "estimate",
            driving_source="kakao" if drive_min is not None else "estimate",
            walking_source="kakao" if walk_m is not None else "estimate",
        )

    results = dict(await asyncio.gather(*(one(l) for l in lots)))
    return results, errors


def limit_filter(
    cands: list[tuple[Parking, object]],
    routes: dict[int, RouteResult],
    prefs: Preferences,
) -> tuple[list[tuple[Parking, object]], list[tuple[Parking, str]]]:
    """운전시간·도보거리 상한 필터. (통과, [(제외, 사유)])"""
    within, over = [], []
    for lot, risk in cands:
        r = routes[lot.parking_id]
        if prefs.max_drive_min is not None and r.drive_min > prefs.max_drive_min:
            over.append((lot, f"운전 {r.drive_min:g}분이 상한 {prefs.max_drive_min}분을 넘습니다."))
        elif prefs.max_walk_m is not None and r.walk_m > prefs.max_walk_m:
            over.append((lot, f"도보 {r.walk_m:,}m가 상한 {prefs.max_walk_m:,}m를 넘습니다."))
        else:
            within.append((lot, risk))
    return within, over
