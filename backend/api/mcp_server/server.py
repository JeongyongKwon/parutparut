"""파릇파릇 침수 위험 반영 주차장 추천 — MCP 서버 (ChatGPT Apps / 다른 MCP 클라이언트용 초안).

FastAPI 서버(API_BASE_URL)를 HTTP로 호출해 결과를 GPT용으로 줄여 돌려준다. 판정 로직은 건드리지 않는다.
실행(로컬 테스트):  python -m mcp_server.server        → http://127.0.0.1:8001/mcp
외부 접속(ChatGPT Apps)은 HTTPS 주소가 필요하다. 배포 방법은 README_MCP.md 참고.
"""
import os

import httpx
from mcp.server.fastmcp import FastMCP

from mcp_server.shape import DISCLAIMER, shape_response

API_BASE_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = float(os.environ.get("MCP_API_TIMEOUT_SEC", "30"))

mcp = FastMCP(
    "parutparut-parking",
    instructions=(
        "수원시 주차장을 침수 위험을 반영해 추천한다. 결과를 전달할 때는 추천된 주차장뿐 아니라 "
        "제외된 주차장과 그 사유, 호우특보 상태, notes의 임시 가정과 disclaimer를 함께 알려준다. "
        "'안전하다'고 단정하지 않는다."
    ),
    host=os.environ.get("MCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("MCP_PORT", "8001")),
)


@mcp.tool()
async def recommend_parking(
    destination_lat: float,
    destination_lng: float,
    origin_lat: float | None = None,
    origin_lng: float | None = None,
    max_fee_per_hour: int | None = None,
    max_drive_min: int | None = None,
    max_walk_m: int | None = None,
    simulate_rain: bool = False,
) -> dict:
    """목적지 주변 주차장을 침수 위험을 반영해 최대 5곳 추천한다(제외된 주차장과 사유 포함).

    Args:
        destination_lat: 목적지 위도(WGS84)
        destination_lng: 목적지 경도(WGS84)
        origin_lat: 현재 위치 위도. 없으면 목적지를 쓴다.
        origin_lng: 현재 위치 경도. 없으면 목적지를 쓴다.
        max_fee_per_hour: 시간당 요금 상한(원)
        max_drive_min: 현재 위치→주차장 운전시간 상한(분)
        max_walk_m: 주차장→목적지 도보거리 상한(m)
        simulate_rain: 시연용. true면 호우 상황을 가정한다(실제 기상 아님).
    """
    body = {
        "origin": {"lat": origin_lat if origin_lat is not None else destination_lat,
                   "lng": origin_lng if origin_lng is not None else destination_lng},
        "destination": {"lat": destination_lat, "lng": destination_lng},
        "preferences": {k: v for k, v in {
            "max_fee_per_hour": max_fee_per_hour,
            "max_drive_min": max_drive_min,
            "max_walk_m": max_walk_m}.items() if v is not None},
        "simulate_rain": simulate_rain,
    }
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            r = await client.post(f"{API_BASE_URL}/api/recommend", json=body)
            r.raise_for_status()
        except httpx.HTTPError as e:
            return {"error": f"추천 API 호출에 실패했습니다({type(e).__name__}).", "disclaimer": DISCLAIMER}
    return shape_response(r.json())


@mcp.tool()
async def get_parking(parking_id: int) -> dict:
    """주차장 1곳의 기본 정보(이름, 주소, 요금, 용량, 지상/지하, 시설 형태)를 조회한다."""
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            r = await client.get(f"{API_BASE_URL}/api/parkings/{parking_id}")
            if r.status_code == 404:
                return {"error": "해당 주차장이 없습니다."}
            r.raise_for_status()
        except httpx.HTTPError as e:
            return {"error": f"조회에 실패했습니다({type(e).__name__})."}
    d = r.json()
    keep = ("parking_id", "name", "address", "latitude", "longitude", "fee_per_hour", "capacity",
            "roof_type", "facility_type", "near_river")
    return {k: d.get(k) for k in keep}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
