from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.deps import get_repo_optional
from app.pipeline.orchestrator import PipelineError, run
from app.repo.base import ParkingRepo

from app.schemas import (
    ExcludedItem,
    Meta,
    ParkingRef,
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
    """프론트 개발용 고정 샘플 응답. 실제 계산은 하지 않는다."""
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
        filtered=[
            ParkingRef(parking_id=1, name="한우물주차장"),
            ParkingRef(parking_id=2, name="팔달중앙주차장"),
        ],
        scored=[
            ScoredParking(parking_id=1, name="한우물주차장", score=0.82),
            ScoredParking(parking_id=2, name="팔달중앙주차장", score=0.74),
        ],
        top3=[
            Top3Item(rank=1, parking_id=1, name="한우물주차장", score=0.82),
            Top3Item(rank=2, parking_id=2, name="팔달중앙주차장", score=0.74),
        ],
        excluded=[
            ExcludedItem(parking_id=3, name="팔창주차장", stage="risk",
                         reason="침수 위험 후보 (샘플)"),
            ExcludedItem(kakao_id="1640941162", name="행궁제2주차장", stage="not_in_db",
                         reason="침수 정보가 없어 추천에서 제외 (샘플)"),
        ],
        meta=Meta(
            radius_used_m=600,
            degraded=False,
            warnings=["샘플 응답입니다. 실제 계산 결과가 아닙니다."],
            reason="후보가 5개보다 적습니다 (샘플)",
        ),
    )
