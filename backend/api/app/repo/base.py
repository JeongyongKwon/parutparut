"""DB 접근 인터페이스. 파이프라인은 이 타입만 알고, 실제 DB는 구현체가 숨긴다.
BE 분 DB(스키마 확정 후)로 바꿀 때는 sqlite.py 한 파일만 고치거나 새 구현체를 추가한다."""
from typing import Protocol

from app.schemas import FloodRecord, Parking


class ParkingRepo(Protocol):
    async def get_by_kakao_ids(self, kakao_ids: list[str]) -> list[Parking]:
        """카카오 ID 로 주차장 조회. DB에 없는 ID 는 결과에서 빠진다."""
        ...

    async def get_many(self, parking_ids: list[int]) -> list[Parking]:
        """내부 id 로 조회. 요청한 순서를 유지하고, 없는 id 는 빠진다."""
        ...

    async def list_all(self, limit: int, offset: int) -> list[Parking]: ...

    async def get_flood_records(
        self, parking_ids: list[int]
    ) -> dict[int, list[FloodRecord]]:
        """주차장 id → 침수 레코드 목록. 기록이 없는 주차장은 빈 목록."""
        ...
