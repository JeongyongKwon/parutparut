from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.deps import get_repo_optional
from app.pipeline.orchestrator import PipelineError, run
from app.repo.base import ParkingRepo

from app.schemas import (
    ExcludedItem,
    Meta,
    ParkingRef,
    Recommendation,
    RecommendRequest,
    RecommendResponse,
    ScoredParking,
    SearchedItem,
    Top3Item,
)

router = APIRouter(prefix="/api", tags=["recommend"])


@router.post("/recommend", response_model=RecommendResponse)
async def recommend(
    req: RecommendRequest,
    request: Request,
    repo: ParkingRepo | None = Depends(get_repo_optional),
) -> RecommendResponse:
    """추천 파이프라인 실행 (카카오 탐색 → DB 대조 → 가격·위험 필터 → 반경 확대)."""
    try:
        return await run(req, request.app.state.http, repo)
    except PipelineError as e:
        raise HTTPException(status_code=e.status, detail=str(e))


@router.post("/recommend/sample", response_model=RecommendResponse)
async def recommend_sample(req: RecommendRequest) -> RecommendResponse:
    """프론트·GPT apps 개발용 고정 샘플 응답(v2 형식). 실제 계산은 하지 않는다."""
    risk_ok = {"status": "evaluated", "grade": "neutral", "excluded": False, "reason_codes": [],
               "message": "이번 규칙의 제외 조건에 해당하지 않음"}
    risk_bad = {"status": "excluded", "grade": "excluded", "excluded": True,
                "reason": "urban_flood_map", "reason_codes": ["urban_flood_map"],
                "message": "추천 제외: urban_flood_map (샘플)"}
    recs = [
        Recommendation(rank=1, parking_id=1, kakao_id="20593324", kakao_ids=["20593324"],
                       name="한우물주차장", lat=37.2832, lng=127.0151, fee_per_hour=1800,
                       driving_time_min=12.0, walking_distance_m=185, score=82.0, risk=risk_ok,
                       route_source="estimate"),
        Recommendation(rank=2, parking_id=2, kakao_id="20596061", kakao_ids=["20596061"],
                       name="팔달중앙주차장", lat=37.2801, lng=127.0160, fee_per_hour=2400,
                       driving_time_min=11.0, walking_distance_m=233, score=74.0, risk=risk_ok,
                       route_source="estimate"),
    ]
    scored = [ScoredParking(parking_id=r.parking_id, name=r.name, score=r.score,
                            fee_per_hour=r.fee_per_hour, drive_min=r.driving_time_min,
                            walk_m=int(r.walking_distance_m), risk_level=r.risk["grade"],
                            route_source="estimate") for r in recs]
    return RecommendResponse(
        searched=[
            SearchedItem(kakao_id="20593324", parking_id=1, name="한우물주차장",
                         lat=37.2832, lng=127.0151, distance_m=185, in_db=True),
            SearchedItem(kakao_id="20596061", parking_id=2, name="팔달중앙주차장",
                         lat=37.2801, lng=127.0160, distance_m=233, in_db=True),
            SearchedItem(kakao_id="20588137", parking_id=3, name="팔창주차장",
                         lat=37.2805, lng=127.0120, distance_m=264, in_db=True),
            SearchedItem(kakao_id="1640941162", parking_id=None, name="행궁제2주차장",
                         lat=37.2810, lng=127.0115, distance_m=278, in_db=False),
        ],
        filtered=[ParkingRef(parking_id=1, name="한우물주차장"),
                  ParkingRef(parking_id=2, name="팔달중앙주차장")],
        scored=scored,
        top3=[Top3Item(rank=i + 1, **sp.model_dump()) for i, sp in enumerate(scored[:3])],
        excluded=[
            ExcludedItem(kakao_id="20588137", parking_id=3, name="팔창주차장", stage="risk",
                         reason="해당 빈도의 도시침수지도에 포함되어 제외했습니다.", reason_code="urban_flood_map",
                         reason_codes=["urban_flood_map"],
                         lat=37.2805, lng=127.0120, risk=risk_bad),
            ExcludedItem(kakao_id="1640941162", name="행궁제2주차장", stage="not_in_db",
                         reason="DB에 등록되지 않은 카카오 ID입니다.", reason_code="db_unregistered",
                         lat=37.2810, lng=127.0115),
        ],
        recommendations=recs, count=2, requested_count=5, shortfall=3, status="insufficient",
        termination_reason="max_radius_exhausted",
        excluded_counts={"urban_flood_map": 1, "db_unregistered": 1},
        shortfall_reasons=["db_unregistered", "eligible_candidates_insufficient", "urban_flood_map"],
        meta=Meta(
            radius_used_m=2000, degraded=False,
            warnings=["샘플 응답입니다. 실제 계산 결과가 아닙니다."],
            reason="max_radius_exhausted", warning_level="none",
            assumptions=["위험 판정 임계값(시간당·누적 강수량)은 임시값이며 전문가 확인 전입니다."],
        ),
    )
