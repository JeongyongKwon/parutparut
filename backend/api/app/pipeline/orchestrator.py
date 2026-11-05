"""추천 파이프라인 1~6단계.

흐름: 목적지 좌표 확정 → 카카오 PK6 탐색(거리순) → DB 대조 → 가격 필터 → 위험 필터
      → 경로(운전·도보) 확보 → 운전·도보 상한 필터 → (후보 부족하면 반경 확대 후 반복)
      → 추천 점수 계산·정렬 → top3
"""
import httpx

from app.clients.kakao_local import KakaoError, geocode, search_pk6
from app.clients.kma import fetch_weather
from app.core import pipeline_config as cfg
from app.core.config import settings
from app.pipeline.prefilter import prefilter
from app.pipeline.risk import risk_filter
from app.pipeline.route import fetch_many, limit_filter
from app.pipeline.score import Candidate, score_candidates
from app.repo.base import ParkingRepo
from app.schemas import (
    ExcludedItem,
    Meta,
    Parking,
    ParkingRef,
    RecommendRequest,
    RecommendResponse,
    SearchedItem,
    Top3Item,
)


class PipelineError(Exception):
    """사용자에게 그대로 보여도 되는 오류 (키 등 비밀 정보 미포함)."""

    def __init__(self, message: str, status: int = 502):
        super().__init__(message)
        self.status = status


async def _resolve_destination(req: RecommendRequest, client: httpx.AsyncClient):
    if req.destination is not None:
        return req.destination.lat, req.destination.lng
    try:
        place = await geocode(client, (req.destination_query or "").strip())
    except KakaoError as e:
        raise PipelineError(f"목적지 위치를 확인하지 못했습니다: {e}") from e
    if place is None:
        raise PipelineError("목적지를 찾을 수 없습니다. 다른 이름으로 검색해 보세요.", status=404)
    return place.lat, place.lng


async def run(
    req: RecommendRequest, client: httpx.AsyncClient, repo: ParkingRepo | None
) -> RecommendResponse:
    warnings: list[str] = []
    degraded = False
    prefs = req.preferences

    dest_lat, dest_lng = await _resolve_destination(req, client)

    if settings.backend_path:  # BE 분 코드가 연결되어 있으면 그쪽 평가·점수를 쓴다
        from app.pipeline.be_pipeline import run_be

        return await run_be(req, client, dest_lat, dest_lng, PipelineError)

    if repo is None:
        raise PipelineError("BACKEND_PATH 가 비어 있고 기존 DB 도 없습니다.", status=500)

    # 도보거리는 직선거리보다 짧을 수 없으므로, 도보 상한이 곧 탐색 반경의 상한이다.
    max_radius = cfg.MAX_RADIUS_M
    if prefs.max_walk_m is not None:
        max_radius = min(max_radius, prefs.max_walk_m)
    radius = min(cfg.INITIAL_RADIUS_M, max_radius)
    radius_used = radius

    seen: set[str] = set()
    searched: list[SearchedItem] = []
    filtered: list[ParkingRef] = []
    excluded: list[ExcludedItem] = []
    safe: list[Candidate] = []  # 위험·경로 상한까지 모두 통과한 후보
    all_routes: dict[int, object] = {}
    route_errors: list[str] = []
    weather: dict = {"simulate_rain": req.simulate_rain, "current_mm": None,
                     "forecast_mm": [], "recent_cum_mm": None, "max_mm": None}
    if not settings.use_mock_kma and settings.kma_service_key:
        w = await fetch_weather(client, dest_lat, dest_lng)  # 목적지 격자 기준, 10분 캐시
        weather.update(current_mm=w.current_mm, forecast_mm=w.forecast_mm, max_mm=w.max_mm)
        warnings += w.warnings
    else:
        warnings.append("기상청 연동이 꺼져 있습니다 (KMA_SERVICE_KEY 없음 또는 USE_MOCK_KMA=true).")
    capped = False

    while True:
        try:
            places = await search_pk6(client, dest_lat, dest_lng, radius)
        except KakaoError as e:
            if not seen:
                raise PipelineError(f"주변 주차장을 검색하지 못했습니다: {e}") from e
            degraded = True
            warnings.append(f"반경 {radius}m 검색에 실패해 이전 결과까지만 사용했습니다: {e}")
            break
        radius_used = radius
        if len(places) >= cfg.KAKAO_RESULT_CAP:
            capped = True

        new = [p for p in places if p.kakao_id not in seen]
        seen |= {p.kakao_id for p in new}

        db_map = {
            p.kakao_id: p for p in await repo.get_by_kakao_ids([p.kakao_id for p in new])
        }
        in_db: list[Parking] = []
        for place in new:
            lot = db_map.get(place.kakao_id)
            searched.append(
                SearchedItem(
                    kakao_id=place.kakao_id,
                    parking_id=lot.parking_id if lot else None,
                    name=place.name,
                    lat=place.lat,
                    lng=place.lng,
                    distance_m=place.distance_m,
                    in_db=lot is not None,
                )
            )
            if lot is None:
                excluded.append(
                    ExcludedItem(
                        kakao_id=place.kakao_id,
                        name=place.name,
                        stage="not_in_db",
                        reason="침수 정보가 없어 추천 대상에서 제외했습니다.",
                    )
                )
            else:
                in_db.append(lot)

        passed, dropped = prefilter(in_db, prefs)
        for lot, reason in dropped:
            excluded.append(
                ExcludedItem(
                    kakao_id=lot.kakao_id, parking_id=lot.parking_id,
                    name=lot.name, stage="prefilter", reason=reason,
                )
            )
        filtered += [ParkingRef(parking_id=l.parking_id, name=l.name) for l in passed]

        flood = await repo.get_flood_records([l.parking_id for l in passed])
        ok, risky = risk_filter(passed, flood, weather)
        for lot, reason in risky:
            excluded.append(
                ExcludedItem(
                    kakao_id=lot.kakao_id, parking_id=lot.parking_id,
                    name=lot.name, stage="risk", reason=reason,
                )
            )

        # 경로는 위험 필터를 통과한 후보에게만 호출한다 (호출 수 절약)
        routes, errs = await fetch_many(
            client, (req.origin.lat, req.origin.lng), (dest_lat, dest_lng), [l for l, _ in ok]
        )
        all_routes.update(routes)
        route_errors += errs
        within, over = limit_filter(ok, routes, prefs)
        for lot, reason in over:
            excluded.append(
                ExcludedItem(
                    kakao_id=lot.kakao_id, parking_id=lot.parking_id,
                    name=lot.name, stage="limit", reason=reason,
                )
            )
        safe += [Candidate(lot, risk, routes[lot.parking_id]) for lot, risk in within]

        if len(safe) >= cfg.TARGET_SAFE or radius >= max_radius:
            break
        radius = min(radius + cfg.RADIUS_STEP_M, max_radius)

    # ── 점수 계산 ──
    scored = score_candidates(safe, prefs)
    top3 = [Top3Item(rank=i + 1, **sc.model_dump()) for i, sc in enumerate(scored[:3])]

    # ── 안내 문구 ──
    n_unknown = sum(1 for c in safe if c.risk.level == "unknown")
    if n_unknown:
        warnings.append(f"{n_unknown}곳은 위험정보를 확인하지 못했습니다(위험 평가 미확정).")
    n_nofee = sum(1 for c in safe if c.lot.fee_per_hour is None)
    if n_nofee and prefs.max_fee_per_hour is not None:
        warnings.append(f"{n_nofee}곳은 요금 정보가 없어 요금 상한을 확인하지 못했습니다.")
    if capped:
        warnings.append("카카오 검색은 최대 45개까지만 제공되어 먼 주차장은 일부 빠질 수 있습니다.")
    if all_routes:
        n_est = sum(1 for r in all_routes.values() if r.source == "estimate")
        if settings.use_mock_routes:
            warnings.append("경로는 직선거리 기반 추정값입니다 (USE_MOCK_ROUTES=true).")
        elif n_est:
            degraded = True
            first = route_errors[0] if route_errors else "원인 미상"
            warnings.append(f"{n_est}곳의 경로는 호출 실패로 추정값을 썼습니다 (예: {first}).")
    warnings.append("추천 점수는 임시 가중치로 계산한 값입니다.")

    reason = None
    if not safe:
        reason = f"조건에 맞는 후보가 없습니다 (반경 {radius_used}m까지 탐색)."
    elif len(safe) < cfg.TARGET_SAFE:
        reason = f"후보가 {len(safe)}개입니다 (목표 {cfg.TARGET_SAFE}개, 반경 {radius_used}m까지 탐색)."

    return RecommendResponse(
        searched=searched,
        filtered=filtered,
        scored=scored,
        top3=top3,
        excluded=excluded,
        meta=Meta(radius_used_m=radius_used, degraded=degraded, warnings=warnings, reason=reason),
    )
