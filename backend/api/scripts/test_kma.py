"""기상청 키·연동 확인: python -m scripts.test_kma   (키는 .env 의 KMA_SERVICE_KEY, 출력하지 않음)"""
import asyncio

import httpx

from app.clients.kma import KmaError, fetch_weather, parse_rn1
from app.core.config import settings

LAT, LNG = 37.2820, 127.0184  # 화성행궁 근처 (nx=61, ny=121 이어야 함)


async def main() -> None:
    print("키 길이:", len(settings.kma_service_key), "(비어 있으면 .env 확인)")
    for s in ["강수없음", "1mm 미만", "30~50mm", "50.0mm 이상", "2.5", None]:
        print(f"  parse_rn1({s!r}) = {parse_rn1(s)}")
    async with httpx.AsyncClient(timeout=settings.http_timeout_sec) as c:
        w = await fetch_weather(c, LAT, LNG)
    print("격자:", w.nx, w.ny)
    print("현재 mm:", w.current_mm)
    print("예보 mm:", w.forecast_mm)
    print("경고:", w.warnings or "없음")


asyncio.run(main())
