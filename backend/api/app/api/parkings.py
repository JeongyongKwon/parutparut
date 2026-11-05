from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.deps import get_repo
from app.repo.base import ParkingRepo
from app.schemas import FloodRecord, Parking, ParkingDetail

router = APIRouter(prefix="/api", tags=["parkings"])


def _detail(p: Parking, flood: list[FloodRecord]) -> ParkingDetail:
    depths = [f.depth_m for f in flood if f.depth_m is not None]
    return ParkingDetail(
        **p.model_dump(),
        flood_record_count=len(flood),
        max_flood_depth_m=max(depths) if depths else None,
        flood_records=flood,
    )


@router.get("/parkings", response_model=list[ParkingDetail])
async def list_parkings(
    ids: str | None = Query(None, description="쉼표로 구분한 id 목록 (예: 1,2,3). 있으면 이 id 들만 조회"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    repo: ParkingRepo = Depends(get_repo),
):
    """주차장 상세 목록. 프론트는 추천 결과의 id 들을 ids 로 한 번에 조회한다."""
    if ids is not None:
        try:
            id_list = [int(x) for x in ids.split(",") if x.strip()]
        except ValueError:
            raise HTTPException(422, "ids 는 쉼표로 구분한 정수여야 합니다. 예: 1,2,3")
        if len(id_list) > 100:
            raise HTTPException(422, "ids 는 한 번에 100개까지 조회할 수 있습니다.")
        parkings = await repo.get_many(id_list)
    else:
        parkings = await repo.list_all(limit, offset)
    flood = await repo.get_flood_records([p.parking_id for p in parkings])
    return [_detail(p, flood.get(p.parking_id, [])) for p in parkings]


@router.get("/parkings/{parking_id}", response_model=ParkingDetail)
async def get_parking(parking_id: int, repo: ParkingRepo = Depends(get_repo)):
    found = await repo.get_many([parking_id])
    if not found:
        raise HTTPException(404, f"주차장 {parking_id} 을(를) 찾을 수 없습니다.")
    flood = await repo.get_flood_records([parking_id])
    return _detail(found[0], flood.get(parking_id, []))
