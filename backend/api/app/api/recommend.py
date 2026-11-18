from fastapi import APIRouter, HTTPException, Request

from app.pipeline.orchestrator import PipelineError, run
from app.schemas import RecommendRequest, RecommendResponse


router = APIRouter(prefix="/api", tags=["recommend"])


@router.post("/recommend", response_model=RecommendResponse)
async def recommend(req: RecommendRequest, request: Request) -> RecommendResponse:
    """카카오 탐색, DB 대조, 가격·위험 필터 및 반경 확대를 실행한다."""
    try:
        return await run(req, request.app.state.http)
    except PipelineError as exc:
        raise HTTPException(status_code=exc.status, detail=str(exc)) from exc
