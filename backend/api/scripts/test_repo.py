"""DB 읽기 확인용. 프로젝트 루트에서: python -m scripts.test_repo"""
import asyncio

from app.api.deps import get_repo


async def main() -> None:
    repo = get_repo()
    lots = await repo.list_all(limit=50, offset=0)
    print(f"주차장 {len(lots)}곳")
    for p in lots:
        print(f"  {p.parking_id:>2} {p.name:<14} kakao_id={p.kakao_id}  {p.fee_per_hour}원/h  격자=({p.kma_nx},{p.kma_ny})")

    kakao_ids = [p.kakao_id for p in lots if p.kakao_id][:3] + ["0000000"]  # 마지막은 없는 ID
    found = await repo.get_by_kakao_ids(kakao_ids)
    print(f"\n카카오 ID {kakao_ids} 조회 → {[p.name for p in found]} (없는 ID는 빠져야 함)")

    flood = await repo.get_flood_records([p.parking_id for p in lots[:3]])
    for pid, recs in flood.items():
        print(f"침수 기록 parking_id={pid}: {len(recs)}건")


if __name__ == "__main__":
    asyncio.run(main())
