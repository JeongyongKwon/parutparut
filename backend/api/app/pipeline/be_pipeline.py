"""BE 분 평가·점수 함수(score_candidates)를 쓰는 추천 파이프라인.

흐름: 카카오 PK6 탐색 → BE DB 대조(find_parking) → 요금 사전 필터 → (DB에 있는 후보만) 경로
      → 후보 격자별 기상청 호출 → score_candidates(전체 누적 후보) → 적격 3개 미만이면 후보 보충.
"""
import asyncio
from types import SimpleNamespace

import httpx

from app.clients import be_backend
from app.clients.kakao_local import KakaoError, KakaoPlace, search_pk6
from app.clients.kma import fetch_weather_grid
from app.clients.warning import fetch_warning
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
SIM_CURRENT = 105
SIM_FORECAST = [105, 105, 105]

REASON = {  # BE excluded.reason → (단계, 사용자 문구)
    "db_unregistered": ("not_in_db", "DB에 등록되지 않은 카카오 ID입니다."),
    "urban_flood_map": ("risk", "해당 빈도의 도시침수지도에 포함되어 제외했습니다."),
    "local_river_flood_map": ("risk", "해당 빈도의 지방하천 침수지도에 포함되어 제외했습니다."),
    "national_river_flood_map": ("risk", "해당 빈도의 국가하천 침수지도에 포함되어 제외했습니다."),
    "river_adjacent_warning": ("risk", "하천 인접 주차장에 호우특보가 적용되어 제외했습니다."),
    "underground_warning": ("risk", "지하주차장에 호우특보가 적용되어 제외했습니다."),
    "parking_tower_warning": ("risk", "주차타워 또는 독립 주차빌딩에 호우특보가 적용되어 제외했습니다."),
    "near_river_unavailable": ("risk", "하천 인접 여부를 확인하지 못해 제외했습니다."),
    "warning_unavailable": ("risk", "하천 인접 주차장의 호우특보 정보를 확인하지 못해 제외했습니다."),
    "weather_unavailable": ("risk", "판정에 필요한 현재 또는 미래 3시간 기상이 누락되어 제외했습니다."),
    "flood_map_unavailable": ("risk", "판정에 필요한 빈도의 지도 포함 정보가 누락되어 제외했습니다."),
    "fee_per_hour_missing": ("limit", "시간당 주차요금이 미확인입니다."),
    "driving_time_min_missing": ("route", "운전시간이 누락되었습니다."),
    "walking_distance_m_missing": ("route", "도보거리가 누락되었습니다."),
    "same_parking_alias": ("policy", "같은 주차장의 다른 입구가 있어 한 곳만 남겼습니다."),
    "fee_per_hour_limit": ("limit", "시간당 요금이 상한을 넘습니다."),
    "driving_time_min_limit": ("limit", "운전시간이 상한을 넘습니다."),
    "walking_distance_m_limit": ("limit", "도보거리가 상한을 넘습니다."),
}


def _response_risk(risk: dict | None) -> dict | None:
    if risk is None or "weather_metadata" not in risk:
        return risk
    metadata = {key: value for key, value in risk["weather_metadata"].items()
                if key != "raw_values"}
    return {**risk, "weather_metadata": metadata}


async def _warning_status(client: httpx.AsyncClient, simulate: bool, warnings: list[str]) -> tuple[str, dict]:
    """수원 호우특보 상태와 BE에 넘길 warning_metadata. 조회 실패는 unknown(none으로 바꾸지 않는다)."""
    meta = {"area": settings.warning_area_name, "source": "기상청 기상특보 조회서비스(getPwnStatus)"}
    if simulate:
        # 시연: 기상청에서 호우경보가 발령된 상황과 똑같이 처리한다(특보 필터 포함)
        warnings.append(f"{settings.warning_area_name}에 호우경보가 발효 중입니다. (시연 가정)")
        return "warning", {**meta, "source": "시연 가정(호우경보)", "detail": "시연을 위해 호우경보 발효를 가정"}
    if settings.use_mock_kma or not settings.kma_service_key:
        return "unknown", {**meta, "detail": "기상청 키 없음 또는 mock"}
    st = await fetch_warning(client)
    meta.update(detail=st.detail, effective_time=st.tm_ef)
    if st.level == "unknown":
        extra = f" ({st.detail})" if st.detail else ""
        warnings.append(f"호우특보를 확인하지 못했습니다{extra}. 하천 인접 주차장은 안전을 위해 제외될 수 있습니다.")
    elif st.level in ("advisory", "warning"):
        label = "호우주의보" if st.level == "advisory" else "호우경보"
        warnings.append(f"{settings.warning_area_name}에 {label}가 발효 중입니다.")
    return st.level, meta


def _assumptions() -> list[str]:
    return [
        "위험 판정 임계값(시간당·누적 강수량)은 임시값이며 전문가 확인 전입니다.",
        "침수지도 포함 여부는 주차장 대표점을 기준으로 판단하며, 하천 인접 여부는 DB의 검토값을 사용합니다.",
        "1mm 미만은 계산용 대표값 0.5mm를 사용하고, 닫힌 범위는 평균으로 환산합니다. 그 밖의 단측 범위는 결측으로 처리합니다.",
    ]


async def _weather_rows(
    client: httpx.AsyncClient, grids: set[tuple[int, int]], simulate: bool, warnings: list[str],
    warning_level: str = "unknown", warning_metadata: dict | None = None,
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
                "warning_level": warning_level, "warning_metadata": dict(warning_metadata or {}),
                "source": "시연용 가상 강수량"}})
        return rows, False
    if settings.use_mock_kma or not settings.kma_service_key:
        warnings.append("기상청 연동이 꺼져 있어 필요한 기상이 없어 후보가 제외됩니다.")
        return [{"nx": nx, "ny": ny, "weather": None} for nx, ny in sorted(grids)], True

    ordered = sorted(grids)
    results = await asyncio.gather(*(fetch_weather_grid(client, nx, ny) for nx, ny in ordered))
    for (nx, ny), w in zip(ordered, results):
        missing = w.current_mm is None or any(v is None for v in w.forecast_mm)
        if missing:
            degraded = True
            warnings.append(f"격자 {nx},{ny}: 기상 자료 누락, 필요 기상 누락 시 후보 제외")
        if w.warnings:
            degraded = True
            warnings.append(f"격자 {nx},{ny}: " + " / ".join(w.warnings))
        rows.append({"nx": nx, "ny": ny, "weather": {
            "current_mm_h": w.current_mm, "forecast_mm_h": w.forecast_mm,
            "recent_cum_mm": None, "window_h": None, "degraded": bool(w.warnings) or missing,
            "warning_level": warning_level, "warning_metadata": dict(warning_metadata or {}),
            "raw_values": w.raw_values,
            "source": "기상청 초단기실황·초단기예보"}})
    return rows, degraded


async def run_be(req: RecommendRequest, client: httpx.AsyncClient, dest_lat: float,
                 dest_lng: float) -> RecommendResponse:
    """600~2000m에서 신규 시설 10곳씩 평가, 누적 적격 3곳이면 최대 5곳 반환."""
    from collections import Counter
    from app.core.geo import haversine_m
    limits = {key: value for key, value in {
        'fee_per_hour': req.preferences.max_fee_per_hour,
        'driving_time_min': req.preferences.max_drive_min,
        'walking_distance_m': req.preferences.max_walk_m}.items() if value is not None}
    current = {'lon': req.origin.lng, 'lat': req.origin.lat}
    destination = {'lon': dest_lng, 'lat': dest_lat}
    places, rows, candidates, routes = {}, {}, {}, {}
    pending: dict[int, list[KakaoPlace]] = {}
    searched, warnings, preexcluded = [], [], {}
    weather_cache = {}
    radius, exhausted, degraded, capped = cfg.INITIAL_RADIUS_M, False, False, False
    warning_level, warning_metadata = await _warning_status(client, req.simulate_rain, warnings)
    termination = None
    result = await be_backend.score([], [], current, destination, limits)

    def reject(p, reason, row=None):
        preexcluded[p.kakao_id] = dict(kakao_id=p.kakao_id, reason=reason,
                                      parking_id=row['parking_id'] if row else None)

    async def search():
        nonlocal exhausted, degraded, capped, termination
        try:
            found = await search_pk6(client, dest_lat, dest_lng, radius)
        except KakaoError as error:
            exhausted = True
            degraded = True
            termination = 'search_failed'
            warnings.append(f'반경 {radius}m 검색 실패: {error}')
            return
        capped = capped or len(found) >= cfg.KAKAO_RESULT_CAP
        # 페이지/반경 중복을 제거하고 거리가 같으면 고정 ID로 결정한다.
        found = sorted(found, key=lambda p: (p.distance_m if p.distance_m is not None else
                       haversine_m(dest_lat, dest_lng, p.lat, p.lng), p.kakao_id))
        fresh = []
        for p in found:
            if p.kakao_id not in places:
                places[p.kakao_id] = p
                fresh.append(p)
        matched = await be_backend.find_parking([p.kakao_id for p in fresh])
        for p in fresh:
            row = matched.get(p.kakao_id)
            searched.append(SearchedItem(kakao_id=p.kakao_id, parking_id=row['parking_id'] if row else None,
                name=p.name, lat=p.lat, lng=p.lng, distance_m=p.distance_m, in_db=row is not None))
            if row is None:
                reject(p, 'db_unregistered')
                continue
            rows[p.kakao_id] = row
            fee = row.get('fee_per_hour')
            if fee is None:
                reject(p, 'fee_per_hour_missing', row)
                continue
            if limits.get('fee_per_hour') is not None and fee > limits['fee_per_hour']:
                reject(p, 'fee_per_hour_limit', row)
                continue
            pending.setdefault(row['parking_id'], []).append(p)
        if radius >= cfg.MAX_RADIUS_M:
            exhausted = True

    await search()
    while True:
        facilities = set()
        batch = []
        # 한 시설의 검색된 입구를 함께 평가하며, 순위 결정 때 시설당 한 곳을 선택한다.
        while len(facilities) < 10:
            while pending and len(facilities) < 10:
                parking_id = next(iter(pending))
                facilities.add(parking_id)
                batch.extend(pending.pop(parking_id))
            if len(facilities) == 10 or exhausted:
                break
            radius = min(radius + cfg.RADIUS_STEP_M, cfg.MAX_RADIUS_M)
            await search()
        if batch:
            lots = [SimpleNamespace(parking_id=p.kakao_id, latitude=p.lat, longitude=p.lng) for p in batch]
            fresh_routes, errors = await fetch_many(client, (req.origin.lat, req.origin.lng), (dest_lat, dest_lng), lots)
            routes.update(fresh_routes)
            warnings.extend(errors)
            for p in batch:
                r = routes[p.kakao_id]
                candidates[p.kakao_id] = dict(kakao_id=p.kakao_id, driving_time_min=r.drive_min, walking_distance_m=r.walk_m)
                degraded = degraded or r.source == 'estimate'
            grids = {(rows[k]['kma_nx'], rows[k]['kma_ny']) for k in candidates
                     if rows[k].get('kma_nx') is not None and rows[k].get('kma_ny') is not None}
            missing = grids - weather_cache.keys()
            if missing:
                weather_rows, weather_degraded = await _weather_rows(
                    client, missing, req.simulate_rain, warnings, warning_level, warning_metadata)
                weather_cache.update({(r['nx'], r['ny']): r for r in weather_rows})
                degraded = degraded or weather_degraded
            result = await be_backend.score(list(candidates.values()), list(weather_cache.values()), current, destination, limits)
        if not result['needs_more_candidates']:
            termination = 'minimum_candidates_reached'
            break
        if exhausted and not pending:
            termination = termination or ('search_limit' if capped else 'max_radius_exhausted')
            break
    if capped:
        warnings.append('검색 반환 한도에 도달하여 주변 전체 후보를 확인하지 못했을 수 있습니다.')
    if any(r.source == 'estimate' for r in routes.values()):
        warnings.append('일부 경로는 위치 기반 추정값입니다.')
    # 누적 재평가 결과는 마지막 결과만 합산한다. 집계 단위는 고유 카카오 ID이다.
    merged = dict(preexcluded)
    merged.update({e['kakao_id']: e for e in result['excluded']})
    counts = dict(Counter(e['reason'] for e in merged.values()))
    excluded = []
    for kid, ex in sorted(merged.items()):
        code = ex['reason']
        stage, message = REASON.get(code, ('other', code))
        excluded.append(ExcludedItem(kakao_id=kid, parking_id=rows.get(kid, {}).get('parking_id'),
            name=places[kid].name, stage=stage, reason=message, reason_code=code, reason_codes=ex.get("reason_codes",[code]),
            lat=places[kid].lat, lng=places[kid].lng, risk=_response_risk(ex.get("risk"))))
    recs = []
    for rank, r in enumerate(result['recommendations'], 1):
        p, route = places[r['kakao_id']], routes[r['kakao_id']]
        fields = {k: v for k, v in r.items() if k in Recommendation.model_fields}
        fields["risk"] = _response_risk(r["risk"])
        recs.append(Recommendation(rank=rank, **fields,
            lat=p.lat, lng=p.lng, route_source=route.source,
            driving_source=route.driving_source, walking_source=route.walking_source))
    scored = [ScoredParking(parking_id=r.parking_id, name=r.name, score=r.score,
        fee_per_hour=r.fee_per_hour, drive_min=r.driving_time_min, walk_m=int(r.walking_distance_m),
        risk_level=r.risk.get('grade') or r.risk.get('status'), route_source=r.route_source) for r in recs]
    reasons = [] if len(recs)==5 else sorted(set(counts) | {termination, 'eligible_candidates_insufficient'})
    return RecommendResponse(searched=searched, scored=scored,
        top3=[Top3Item(rank=i+1, **r.model_dump()) for i,r in enumerate(scored[:3])],
        excluded=excluded, recommendations=recs, count=len(recs), requested_count=5, shortfall=5-len(recs),
        status=result['status'], needs_more_candidates=False, termination_reason=termination,
        excluded_counts=counts, shortfall_reasons=reasons,
        meta=Meta(radius_used_m=radius, degraded=degraded, warnings=list(dict.fromkeys(warnings)),
                  reason=termination, warning_level=warning_level, assumptions=_assumptions()))
