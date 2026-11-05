"""실제 카카오 경로 API 확인: python -m scripts.test_routes  (키는 출력하지 않음)
화성행궁 → 수원시 팔달구청 근처. 도보·운전 각각 성공/실패와 값만 보여준다."""
import asyncio

import httpx

from app.clients.kakao_route import drive, walk
from app.clients.kakao_local import KakaoError
from app.core.config import settings

S = (37.2820, 127.0184)
E = (37.2829, 127.0113)


async def main() -> None:
    async with httpx.AsyncClient(timeout=settings.http_timeout_sec) as c:
        for name, fn in (("도보", walk), ("운전", drive)):
            try:
                dist, sec = await fn(c, *S, *E)
                print(f"{name}: {dist}m, {sec}초")
            except KakaoError as e:
                print(f"{name} 실패: {e}")


asyncio.run(main())
