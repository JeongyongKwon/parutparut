"""목적지를 확인하고 현재 추천 파이프라인을 실행한다."""
import httpx

from app.clients.kakao_local import KakaoError, geocode
from app.pipeline.be_pipeline import run_be
from app.schemas import RecommendRequest, RecommendResponse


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


async def run(req: RecommendRequest, client: httpx.AsyncClient) -> RecommendResponse:
    dest_lat, dest_lng = await _resolve_destination(req, client)
    return await run_be(req, client, dest_lat, dest_lng)
