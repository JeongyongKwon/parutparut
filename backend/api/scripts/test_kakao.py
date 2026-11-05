"""카카오 PK6 탐색 확인용. 프로젝트 루트에서 실행:
    python -m scripts.test_kakao          # 반경 600m
    python -m scripts.test_kakao 2000     # 반경 2000m
"""
import asyncio
import sys

import httpx

from app.clients.kakao_local import KakaoError, search_pk6

CENTER = (37.2819, 127.0143)  # 화성행궁 근처 (위도, 경도)


async def main(radius_m: int) -> None:
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            places = await search_pk6(client, CENTER[0], CENTER[1], radius_m)
        except KakaoError as e:
            print("실패:", e)
            return
    print(f"반경 {radius_m}m: {len(places)}개")
    for p in places[:15]:
        print(p.kakao_id, p.name, p.distance_m)


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 600))
