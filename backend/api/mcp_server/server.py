"""파릇파릇 침수 위험 반영 주차장 추천 — MCP 서버 (ChatGPT Apps / 다른 MCP 클라이언트용 초안).

추천 API를 호출해 결과를 GPT용으로 줄여 돌려준다. 판정 로직은 건드리지 않는다.
두 가지 방식으로 쓴다.
 1) FastAPI 앱에 붙여서 같이 실행(배포 방식): app/main.py가 /mcp 경로에 붙이고, 같은 프로세스 안에서 API를 호출한다.
    실행: uvicorn app.main:app --reload        → http://127.0.0.1:8000/mcp
 2) 따로 실행(로컬 테스트): API_BASE_URL의 FastAPI 서버를 HTTP로 호출한다.
    실행: python -m mcp_server.server          → http://127.0.0.1:8001/mcp
외부 접속(ChatGPT Apps)은 HTTPS 주소가 필요하다. 배포 방법은 루트 README.md 참고.
"""
import os
from pathlib import Path
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

try:  # mcp 1.10 이상
    from mcp.server.transport_security import TransportSecuritySettings
except ImportError:  # 오래된 버전이면 호스트 검사가 없으므로 아래 설정을 쓰지 않는다
    TransportSecuritySettings = None

from mcp_server.shape import DISCLAIMER, shape_response

API_BASE_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = float(os.environ.get("MCP_API_TIMEOUT_SEC", "30"))

# FastAPI 앱에 붙여 쓸 때는 app.main이 앱 객체를 넘겨준다(set_asgi_app). 이때는 네트워크 없이 같은 프로세스 안에서 호출한다.
_ASGI_APP = None


def set_asgi_app(app) -> None:
    global _ASGI_APP
    _ASGI_APP = app


def _api_client() -> httpx.AsyncClient:
    if _ASGI_APP is not None:
        return httpx.AsyncClient(transport=httpx.ASGITransport(app=_ASGI_APP), base_url="http://app", timeout=TIMEOUT)
    return httpx.AsyncClient(base_url=API_BASE_URL, timeout=TIMEOUT)


def _csv_env(name: str) -> list[str]:
    return [v.strip() for v in os.environ.get(name, "").split(",") if v.strip()]


# MCP SDK는 기본으로 localhost 주소(Host 헤더)만 허용한다(DNS 리바인딩 방어).
# 터널·배포 주소로 접속하려면 그 호스트 이름을 환경변수로 추가해야 한다. 예(PowerShell):
#   $env:MCP_ALLOWED_HOSTS="abc-def.trycloudflare.com"; python -m mcp_server.server
# 여러 개는 쉼표로 구분한다. 접속 주소가 바뀔 때마다(임시 터널은 켤 때마다 바뀜) 다시 설정한다.
_extra_hosts = _csv_env("MCP_ALLOWED_HOSTS")
_extra_origins = _csv_env("MCP_ALLOWED_ORIGINS")
_security_kwargs = {}
if TransportSecuritySettings is not None:
    _security_kwargs["transport_security"] = TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=["127.0.0.1:*", "localhost:*", "[::1]:*", *_extra_hosts],
        allowed_origins=["http://127.0.0.1:*", "http://localhost:*", "http://[::1]:*",
                         *[o if o.startswith("http") else f"https://{o}" for o in _extra_hosts], *_extra_origins],
    )

mcp = FastMCP(
    "parutparut-parking",
    instructions=(
        "수원시 주차장을 침수 위험을 반영해 추천한다. 결과를 전달할 때는 추천된 주차장뿐 아니라 "
        "제외된 주차장과 그 사유, 호우특보 상태, notes의 임시 가정과 disclaimer를 함께 알려준다. "
        "'안전하다'고 단정하지 않는다. "
        "운전시간은 현재 위치에서 주차장까지의 시간이므로, 사용자의 현재 위치를 모르면 추측하지 말고 "
        "먼저 현재 위치를 물어본 뒤 origin_lat, origin_lng에 넣는다."
    ),
    host=os.environ.get("MCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("MCP_PORT", "8001")),
    stateless_http=True,   # 서버리스(Vercel)에서는 요청마다 새로 뜨므로 세션을 서버에 저장하지 않는다
    json_response=True,
    **_security_kwargs,
)


# ChatGPT Apps 위젯: recommend_parking 결과를 카드 UI로 보여준다(Apps SDK의 outputTemplate).
# HTML을 고치면 URI의 버전(v1)을 올린다. ChatGPT가 위젯을 캐시하기 때문이다.
WIDGET_URI = "ui://widget/parking-v2.html"
WIDGET_HTML = (Path(__file__).parent / "widget" / "parking.html").read_text(encoding="utf-8")


@mcp.resource(
    WIDGET_URI,
    name="parking-widget",
    title="파릇파릇 주차 추천 카드",
    mime_type="text/html+skybridge",
    meta={
        "openai/widgetDescription": "추천 주차장 카드(요금·운전시간·도보거리), 호우특보 상태, 제외된 주차장과 사유를 보여준다.",
        "openai/widgetPrefersBorder": True,
        # 지도(전체화면)에서만 외부 리소스를 쓴다: Leaflet(unpkg.com), OSM 타일(tile.openstreetmap.org)
        "openai/widgetCSP": {"connect_domains": [],
                             "resource_domains": ["https://unpkg.com", "https://tile.openstreetmap.org"]},
    },
)
def parking_widget() -> str:
    return WIDGET_HTML


@mcp.tool(
    meta={
        "openai/outputTemplate": WIDGET_URI,
        "openai/toolInvocation/invoking": "침수 위험을 확인하며 주차장을 찾는 중…",
        "openai/toolInvocation/invoked": "주차장 추천 완료",
        "openai/widgetAccessible": True,
    },
    structured_output=True,  # 결과를 structuredContent로도 보내야 위젯(window.openai.toolOutput)이 받는다(반환 타입은 dict[str, Any])
)
async def recommend_parking(
    destination_lat: float,
    destination_lng: float,
    origin_lat: float | None = None,
    origin_lng: float | None = None,
    max_fee_per_hour: int | None = None,
    max_drive_min: int | None = None,
    max_walk_m: int | None = None,
    simulate_rain: bool = False,
    destination_name: str | None = None,
) -> dict[str, Any]:
    """목적지 주변 주차장을 침수 위험을 반영해 최대 5곳 추천한다(제외된 주차장과 사유 포함).

    Args:
        destination_lat: 목적지 위도(WGS84)
        destination_lng: 목적지 경도(WGS84)
        origin_lat: 현재 위치 위도. 사용자에게 현재 위치를 물어보고 넣는다. 비우면 목적지를 대신 쓰며, 이때 운전시간은 목적지 기준 값이 된다.
        origin_lng: 현재 위치 경도. origin_lat과 함께 넣는다.
        max_fee_per_hour: 시간당 요금 상한(원)
        max_drive_min: 현재 위치→주차장 운전시간 상한(분)
        max_walk_m: 주차장→목적지 도보거리 상한(m)
        simulate_rain: 시연용. true면 호우 상황을 가정한다(실제 기상 아님).
        destination_name: 목적지 이름(예: "화서시장"). 위젯 제목("OO 인근 주차장")에만 쓴다.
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
    async with _api_client() as client:
        try:
            r = await client.post("/api/recommend", json=body)
            r.raise_for_status()
        except httpx.HTTPError as e:
            return {"error": f"추천 API 호출에 실패했습니다({type(e).__name__}).", "disclaimer": DISCLAIMER}
    result = shape_response(r.json())
    # 위젯 표시용: 목적지(제목·지도 표시)와 시연용 호우 여부
    result["destination"] = {"name": destination_name, "lat": destination_lat, "lng": destination_lng}
    result["simulated_rain"] = simulate_rain
    if origin_lat is None or origin_lng is None:
        result.setdefault("notes", []).append(
            "현재 위치를 입력하지 않아 운전시간은 목적지를 기준으로 계산한 값입니다.")
    return result


@mcp.tool(
    meta={"openai/widgetAccessible": True},  # 위젯의 추천 상세 화면이 callTool로 부른다
    structured_output=True,
)
async def get_parking(parking_id: int) -> dict[str, Any]:
    """주차장 1곳의 기본 정보(이름, 주소, 요금, 용량, 지상/지하, 시설 형태)를 조회한다."""
    async with _api_client() as client:
        try:
            r = await client.get(f"/api/parkings/{parking_id}")
            if r.status_code == 404:
                return {"error": "해당 주차장이 없습니다."}
            r.raise_for_status()
        except httpx.HTTPError as e:
            return {"error": f"조회에 실패했습니다({type(e).__name__})."}
    d = r.json()
    keep = ("parking_id", "name", "address", "latitude", "longitude", "fee_per_hour", "capacity",
            "facility_type", "near_river")
    return {k: d.get(k) for k in keep}


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
