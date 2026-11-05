"""파이프라인 확인용. 프로젝트 루트에서:
    python -m scripts.test_pipeline
    python -m scripts.test_pipeline --rain --fee 800 --walk 700
"""
import argparse
import asyncio

import httpx

from app.api.deps import get_repo
from app.pipeline.orchestrator import PipelineError, run
from app.schemas import LatLng, Preferences, RecommendRequest


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rain", action="store_true", help="호우 시뮬레이션 켜기")
    ap.add_argument("--fee", type=int, default=None, help="시간당 요금 상한(원)")
    ap.add_argument("--walk", type=int, default=None, help="도보거리 상한(m)")
    ap.add_argument("--drive", type=int, default=None, help="운전시간 상한(분)")
    args = ap.parse_args()

    req = RecommendRequest(
        origin=LatLng(lat=37.2660, lng=127.0007),
        destination=LatLng(lat=37.2819, lng=127.0143),  # 화성행궁 근처
        preferences=Preferences(max_fee_per_hour=args.fee, max_walk_m=args.walk, max_drive_min=args.drive),
        simulate_rain=args.rain,
    )
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            res = await run(req, client, get_repo())
        except PipelineError as e:
            print("실패:", e)
            return

    print(f"사용 반경 {res.meta.radius_used_m}m / degraded={res.meta.degraded}")
    print(f"탐색 {len(res.searched)}곳 → 가격 필터 통과 {len(res.filtered)}곳 → 제외 {len(res.excluded)}곳")
    print("\n[TOP3]")
    for t in res.top3:
        print(f"  {t.rank}위 {t.name} 점수 {t.score} | {t.fee_per_hour}원/h 운전 {t.drive_min}분 도보 {t.walk_m}m "
              f"위험={t.risk_level} 경로={t.route_source}")
    print(f"\n[후보 전체] {len(res.scored)}곳")
    for sc in res.scored:
        print(f"  {sc.parking_id} {sc.name} {sc.score}")
    print("\n[제외]")
    for x in res.excluded:
        print(f"  ({x.stage}) {x.name}: {x.reason}")
    print("\n[meta]", res.meta.reason)
    for w in res.meta.warnings:
        print("  -", w)


if __name__ == "__main__":
    asyncio.run(main())
