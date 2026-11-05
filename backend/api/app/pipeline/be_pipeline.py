"""BE 분 평가·점수 함수(score_candidates)를 쓰는 추천 파이프라인.

흐름: 카카오 PK6 탐색 → BE DB 대조(find_parking) → 요금 사전 필터 → (DB에 있는 후보만) 경로
      → 후보 격자별 기상청 호출 → score_candidates(전체 누적 후보) → 5개 미만이면 반경 확대 후 재호출.
BACKEND_PATH 가 설정되어 있을 때만 orchestrator.run 이 이 파이프라인을 쓴다.
"""
import asyncio
from types import SimpleNamespace

import httpx

from app.clients import be_backend
from app.clients.kakao_local import KakaoError, KakaoPlace, search_pk6
from app.clients.kma import fetch_weather_grid
from app.core import pipeline_config as cfg
from app.core.config import settings
from app.pipeline.route import fetch_many
from app.schemas import (
    ExcludedItem,
    Meta,
    Recommendation,
    RecommendRequest,
    RecommendResponse,
    ScoredParking,
    SearchedItem,
    Top3Item,
)

# 시연용 호우(simulate_rain): 모든 격자에 동일한 가상 강수량
SIM_CURRENT = 40
SIM_FORECAST = [20, 40, 60, 70, 80, 90]

REASON = {  # BE excluded.reason → (단계, 사용자 문구)
    "db_unregistered": ("not_in_db", "침수 정보가 없어 추천 대상에서 제외했습니다."),
    "very_dangerous": ("risk", "침수 위험이 매우 높아 제외했습니다."),
    "flood_data_unavailable": ("risk", "침수 자료가 없어 위험을 확인할 수 없어 제외했습니다."),
    "dangerous_neutral_threshold": ("policy", "중립 후보가 충분해 위험 후보는 제외했습니다."),
    "same_parking_alias": ("policy", "같은 주차장의 다른 입구라 점수가 더 높은 쪽만 남겼습니다."),
    "fee_per_hour_limit": ("limit", "시간당 요금이 상한을 넘습니다."),
    "driving_time_min_limit": ("limit", "운전시간이 상한을 넘습니다."),
    "walking_distance_m_limit": ("limit", "도보거리가 상한을 넘습니다."),
}


def _pad6(values: list) -> list:
    return (list(values) + [None] * 6)[:6]


async def _weather_rows(
    client: httpx.AsyncClient, grids: set[tuple[int, int]], simulate: bool, warnings: list[str]
) -> tuple[list[dict], bool]:
    """BE 입력 weather_by_grid 행 목록과 degraded 여부."""
    rows: list[dict] = []
    degraded = False
    if simulate:
        warnings.append("시연용 호우 시나리오를 적용했습니다(실제 기상 아님).")
        for nx, ny in sorted(grids):
            rows.append({"nx": nx, "ny": ny, "weather": {
                "current_mm_h": SIM_CURRENT, "forecast_mm_h": list(SIM_FORECAST),
                "recent_cum_mm": None, "window_h": None, "degraded": False,
                "source": "시연용 가상 강수량"}})
        return rows, False
    if settings.use_mock_kma or not settings.kma_service_key:
        warnings.append("기상청 연동이 꺼져 있어 위험 평가를 생략했습니다.")
        return [{"nx": nx, "ny": ny, "weather": None} for nx, ny in sorted(grids)], True

    ordered = sorted(grids)
    results = await asyncio.gather(*(fetch_weather_grid(client, nx, ny) for nx, ny in ordered))
    for (nx, ny), w in zip(ordered, results):
        ok = w.current_mm is not None and bool(w.forecast_mm)
        if w.warnings:
            degraded = True
            warnings.append(f"격자 {nx},{ny}: " + " / ".join(w.warnings))
        rows.append({"nx": nx, "ny": ny, "weather": {
            "current_mm_h": w.current_mm, "forecast_mm_h": _pad6(w.forecast_mm),
            "recent_cum_mm": None, "window_h": None, "degraded": bool(w.warnings),
            "source": "기상청 초단기실황·초단기예보"} if ok else None})
    return rows, degraded


async def run_be(
    req: RecommendRequest, client: httpx.AsyncClient, dest_lat: float, dest_lng: float, PipelineError
) -> RecommendResponse:
    prefs = req.preferences
    warnings: list[str] = []
    degraded = False
    origin = (req.origin.lat, req.origin.lng)
    dest = (dest_lat, dest_lng)

    limits = {}
    if prefs.max_fee_per_hour is not None:
        limits["fee_per_hour"] = prefs.max_fee_per_hour
    if prefs.max_drive_min is not None:
        limits["driving_time_min"] = prefs.max_drive_min
    if prefs.max_walk_m is not None:
        limits["walking_distance_m"] = prefs.max_walk_m

    max_radius = cfg.MAX_RADIUS_M
    if prefs.max_walk_m is not None:
        max_radius = min(max_radius, prefs.max_walk_m)
    radius = min(cfg.INITIAL_RADIUS_M, max_radius)
    radius_used = radius

    places: dict[str, KakaoPlace] = {}
    rows: dict[str, dict] = {}            # kakao_id → BE DB 행(DB에 있는 것만)
    cands: dict[str, dict] = {}           # kakao_id → BE 입력 후보
    all_routes: dict[str, object] = {}
    route_errors: list[str] = []
    searched: list[SearchedItem] = []
    excluded: list[ExcludedItem] = []
    result: dict | None = None
    capped = False
    weather_degraded = False
    weather_warnings: list[str] = []

    while True:
        try:
            found_places = await search_pk6(client, dest_lat, dest_lng, radius)
        except KakaoError as e:
            if not places:
                raise PipelineError(f"주변 주차장을 검색하지 못했습니다: {e}") from e
            degraded = True
            warnings.append(f"반경 {radius}m 검색에 실패해 이전 결과까지만 사용했습니다: {e}")
            break
        radius_used = radius
        capped = capped or len(found_places) >= cfg.KAKAO_RESULT_CAP
        new = [p for p in found_places if p.kakao_id not in places]
        for p in new:
            places[p.kakao_id] = p

        try:
            found = await be_backend.find_parking([p.kakao_id for p in new])
        except be_backend.BackendUnavailable as e:
            raise PipelineError(str(e), status=500) from e
        except Exception as e:  # DB 열기 실패, 중복 ID 검증 오류 등
            raise PipelineError(f"DB 조회에 실패했습니다: {type(e).__name__}: {e}", status=503) from e

        in_db: list[KakaoPlace] = []
        for p in new:
            row = found.get(p.kakao_id)
            searched.append(SearchedItem(
                kakao_id=p.kakao_id, parking_id=row["parking_id"] if row else None,
                name=p.name, lat=p.lat, lng=p.lng, distance_m=p.distance_m, in_db=row is not None))
            if row is None:
                excluded.append(ExcludedItem(
                    kakao_id=p.kakao_id, name=p.name, stage="not_in_db", reason=REASON["db_unregistered"][1]))
                continue
            rows[p.kakao_id] = row
            fee_cap = limits.get("fee_per_hour")
            if fee_cap is not None and row.get("fee_per_hour") is not None and row["fee_per_hour"] > fee_cap:
                excluded.append(ExcludedItem(
                    kakao_id=p.kakao_id, parking_id=row["parking_id"], name=row["name"], stage="prefilter",
                    reason=f"시간당 {row['fee_per_hour']:,}원이 상한 {fee_cap:,}원을 넘습니다."))
                continue
            in_db.append(p)

        if in_db:  # 경로는 DB에 있고 요금 조건을 통과한 새 후보에게만 호출한다
            lots = [SimpleNamespace(parking_id=p.kakao_id, latitude=p.lat, longitude=p.lng) for p in in_db]
            routes, errs = await fetch_many(client, origin, dest, lots)
            all_routes.update(routes)
            route_errors += errs
            for p in in_db:
                r = routes[p.kakao_id]
                cands[p.kakao_id] = {
                    "kakao_id": p.kakao_id, "driving_time_min": r.drive_min, "walking_distance_m": r.walk_m}

        if cands:
            grids = {(rows[k]["kma_nx"], rows[k]["kma_ny"]) for k in cands
                     if rows[k].get("kma_nx") is not None and rows[k].get("kma_ny") is not None}
            weather_warnings = []  # 마지막 반복의 결과만 안내한다
            wrows, weather_degraded = await _weather_rows(client, grids, req.simulate_rain, weather_warnings)
            try:
                result = await be_backend.score(
                    list(cands.values()), wrows,
                    {"lon": req.origin.lng, "lat": req.origin.lat},
                    {"lon": dest_lng, "lat": dest_lat}, limits)
            except be_backend.BackendUnavailable as e:
                raise PipelineError(str(e), status=500) from e
            except ValueError as e:
                raise PipelineError(f"추천 계산 입력 오류: {e}", status=500) from e
            except Exception as e:
                raise PipelineError(f"추천 계산에 실패했습니다: {type(e).__name__}: {e}", status=503) from e

        if (result and result.get("status") == "ok") or radius >= max_radius:
            break
        radius = min(radius + cfg.RADIUS_STEP_M, max_radius)

    # ── 안내 문구 (기상은 마지막 반복의 결과만 한 번 요약한다) ──
    warnings += weather_warnings
    degraded = degraded or weather_degraded

    # ── 응답 조립 ──
    recs: list[Recommendation] = []
    excluded_counts: dict[str, int] = {}
    status = None
    shortfall = None
    shortfall_reasons: list[str] = []
    requested = None
    if result:
        status = result.get("status")
        shortfall = result.get("shortfall")
        requested = result.get("requested_count")
        shortfall_reasons = list(result.get("shortfall_reasons") or [])
        excluded_counts = dict(result.get("excluded_counts") or {})
        for i, r in enumerate(result.get("recommendations") or [], start=1):
            kid = r.get("kakao_id")
            pl = places.get(kid)
            recs.append(Recommendation(
                rank=i, parking_id=r["parking_id"], kakao_id=kid, kakao_ids=list(r.get("kakao_ids") or []),
                name=r["name"], lat=pl.lat if pl else None, lng=pl.lng if pl else None,
                fee_per_hour=r.get("fee_per_hour"), driving_time_min=r.get("driving_time_min"),
                walking_distance_m=r.get("walking_distance_m"), score=r["score"],
                risk=r.get("risk") or {}, warning=r.get("warning")))
        for ex in result.get("excluded") or []:
            kid = ex.get("kakao_id")
            reason = ex.get("reason", "")
            stage, text = REASON.get(
                reason, ("limit" if reason.endswith("_limit") else "other", f"제외 사유: {reason}"))
            row = rows.get(kid)
            pl = places.get(kid)
            excluded.append(ExcludedItem(
                kakao_id=kid, parking_id=row["parking_id"] if row else None,
                name=(row or {}).get("name") or (pl.name if pl else str(kid)), stage=stage, reason=text))

    n_unavail = sum(1 for r in recs if r.risk.get("status") == "weather_unavailable")
    if n_unavail:
        warnings.append(f"{n_unavail}곳은 기상 자료가 없어 위험 평가를 생략했습니다.")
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

    reason = None
    if not recs:
        reason = f"조건에 맞는 후보가 없습니다 (반경 {radius_used}m까지 탐색)."
    elif status == "insufficient":
        why = f" 사유: {', '.join(shortfall_reasons)}" if shortfall_reasons else ""
        reason = f"후보가 {len(recs)}개입니다 (목표 {requested or 5}개, 반경 {radius_used}m까지 탐색).{why}"

    scored = [
        ScoredParking(
            parking_id=r.parking_id, name=r.name, score=r.score, fee_per_hour=r.fee_per_hour,
            drive_min=r.driving_time_min, walk_m=int(r.walking_distance_m) if r.walking_distance_m is not None else None,
            risk_level=r.risk.get("grade") or r.risk.get("status"),
            route_source=getattr(all_routes.get(r.kakao_id), "source", None))
        for r in recs
    ]
    top3 = [Top3Item(rank=i + 1, **sc.model_dump()) for i, sc in enumerate(scored[:3])]

    return RecommendResponse(
        searched=searched, scored=scored, top3=top3, excluded=excluded,
        meta=Meta(radius_used_m=radius_used, degraded=degraded, warnings=warnings, reason=reason),
        status=status, recommendations=recs, count=len(recs), requested_count=requested,
        shortfall=shortfall, excluded_counts=excluded_counts, shortfall_reasons=shortfall_reasons)
