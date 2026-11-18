"""주차장 목록·상세 API의 DB 접근 인터페이스."""
from typing import Protocol

from app.schemas import Parking


class ParkingRepo(Protocol):
    async def get_by_kakao_ids(self, kakao_ids: list[str]) -> list[Parking]:
        """카카오 ID 로 주차장 조회. DB에 없는 ID 는 결과에서 빠진다."""
        ...

    async def get_many(self, parking_ids: list[int]) -> list[Parking]:
        """내부 id 로 조회. 요청한 순서를 유지하고, 없는 id 는 빠진다."""
        ...

    async def list_all(self, limit: int, offset: int) -> list[Parking]: ...

