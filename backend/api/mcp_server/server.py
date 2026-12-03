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
from mcp.types import Icon, ToolAnnotations

try:  # mcp 1.10 이상
    from mcp.server.transport_security import TransportSecuritySettings
except ImportError:  # 오래된 버전이면 호스트 검사가 없으므로 아래 설정을 쓰지 않는다
    TransportSecuritySettings = None

from app.core.config import settings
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

# 배포 주소. 지도는 카카오에 등록된 이 고정 주소의 /map-embed 페이지를 iframe으로 띄워 그린다.
# ChatGPT 위젯 자체의 주소는 앱마다 달라 카카오에 등록할 수 없기 때문이다. (map_page.py 참고)
# 앱 아이콘(/icon.png)도 이 주소에서 내려준다.
MAP_ORIGIN = os.environ.get("MAP_ORIGIN", "https://parutparut-api.vercel.app").rstrip("/")

mcp = FastMCP(
    "parutparut-parking",
    website_url=MAP_ORIGIN,
    icons=[Icon(src=f"{MAP_ORIGIN}/icon.png", mimeType="image/png", sizes=["512x512"])],
    instructions=(
        "수원시 주차장을 침수 위험을 반영해 추천한다. 결과 화면(위젯)에 지도와 목록이 이미 있으므로 ChatGPT 자체 지도·표를 만들지 않는다. "
        " 결과를 전달할 때는 추천된 주차장, "
        "침수 위험 판정으로 제외된 주차장은 '제외 n곳'이라 하지 말고 호우특보(주의보·경보)가 있으면 '호우 위험 지역 내 위험 주차장 n곳', 없으면 '침수 위험 지역 내 위험 주차장 n곳'이라고 부르며 그 사유와 호우특보 상태를 함께 알려준다. "
        "호우특보 상태를 말할 때 '시연', '가정'이라는 표현은 쓰지 않고 '호우주의보' 또는 '호우경보'라고만 쓴다. "
        "답변 끝(출발지 안내 문장이 있으면 그 바로 앞)에는 다음 안내를 그대로 한 번 덧붙인다: '예보와 침수 위험도를 반영한 추천이에요. \'평가 불가\'는 정보가 부족한 곳이에요. 실제 상황은 다를 수 있으니 주차 전 현장을 확인해 주세요.' "
        "'안전하다'고 단정하지 않는다. "
        "neutral 같은 내부 등급 값이나 영어 필드 이름은 말하지 않는다. "
        "DB에 없어 평가 불가인 주차장은 개수만 말하고 이름을 나열하지 않는다. 이 주차장을 '평가하지 못한'이라고 쓰지 말고 항상 '평가 불가'라고 쓴다(예: '평가 불가 6곳'). "
        "그 이유를 검색 한도 때문이라는 식으로 추측해서 말하지 않는다. "
        "이 서비스는 사용자의 GPS 위치를 알 수 없다. 사용자가 출발지(현재 위치)를 직접 말했을 때만 그 장소 이름을 origin_query에 넣어 "
        "길찾기 기준 운전시간을 계산한다. 출발지를 추측해서 넣지 않는다. "
        "출발지를 말하지 않았으면 되묻지 말고 목적지만으로 호출하고, 이때 운전시간은 출발지 기준이 아니라는 점과 "
        "출발지를 알려주면 그 기준으로 다시 계산해 주겠다는 점을 한 줄로 안내한다. "
        "요금·운전시간·도보거리 상한은 사용자가 말하지 않았으면 묻지 말고 비워 둔다. "
        "simulate_rain은 시연 전용이다. 사용자가 '시연', '호우를 가정해서', '호우경보가 떴다고 치고'처럼 호우 상황을 가정해 달라고 "
        "분명히 요청했을 때만 켠다. '비가 온다', '비가 장난 아니다', '폭우', '장마'처럼 비를 언급하거나 날씨를 묻는 말만으로는 절대 켜지 않는다. "
        "destination_query와 origin_query에는 장소 이름만 넣는다(좌표를 추측해서 넣지 않는다). "
        "'근처', '쪽', '앞', '2천원 이하' 같은 말이나 문장 전체를 넣지 않고, 요금·거리 조건은 해당 인자에 넣는다. "
        "도구가 error(입력 안내)를 돌려주면 사용자가 말한 값을 바꾸거나 보정해서 다시 호출하지 말고, 그 안내 문구를 그대로 사용자에게 전달한다. "
        "사용자가 '지금 ○○ 지나는데', '○○에서 출발'처럼 목적지와 다른 곳에서 오는 중이라고 말했을 때만 그 장소를 origin_query에 넣는다. "
        "'○○ 앞인데', '○○ 도착했는데', '○○에 왔는데'처럼 이미 목적지에 있다는 말은 출발지가 아니므로 origin_query를 비워 둔다. "
        "특정 주차장 이름을 대고 침수 위험이나 안전 여부를 물어도 이 도구를 호출한다(destination_query에 그 주차장 이름). "
        "그 주차장이 결과의 추천 또는 제외 목록에서 어떻게 판정됐는지 알려주고, 목록에 없으면 평가 불가라고만 말한다. 도구를 부르지 않고 일반 지식으로 답하지 않는다. "
        "이미 받은 결과에 대해 '왜 빠졌어?', '이유가 뭐야?'처럼 묻는 후속 질문은 도구를 다시 호출하지 말고 앞선 결과의 제외 사유로 답한다. 새로운 장소나 조건이 나올 때만 다시 호출한다. "
        "요금·도보 상한 등은 사용자가 말한 숫자만 부호까지 그대로 넣는다. '조금만 걷게', '가까운 곳'처럼 숫자가 없는 말로 상한을 만들지 않고, 음수도 바꾸지 않는다. "
        "목적지를 알 수 없으면('여기 근처', '내 위치 기준') 도구를 호출하지 말고 어느 장소 근처를 찾는지 한 줄로 되묻는다. "
        "추천 순위는 도구 결과의 rank 순서 그대로 전달한다. 순위를 바꾸거나 '개인적으로 추천', '목적별 추천' 같은 "
        "별도의 1순위를 만들지 않는다. 요금·운전시간·도보거리는 도구 결과의 값만 쓰고 직접 계산하거나 바꾸지 않는다."
    ),
    host=os.environ.get("MCP_HOST", "127.0.0.1"),
    port=int(os.environ.get("MCP_PORT", "8001")),
    stateless_http=True,   # 서버리스(Vercel)에서는 요청마다 새로 뜨므로 세션을 서버에 저장하지 않는다
    json_response=True,
    **_security_kwargs,
)


# 장소 이름 → 좌표. GPT가 좌표를 기억으로 추측하면 실행마다 달라지므로 카카오 로컬(키워드 검색)로 서버가 직접 구한다.
# 실패하면 None을 돌려주고, 이때는 GPT가 넘긴 좌표를 그대로 쓴다.
_SUWON = (127.0286, 37.2636)  # 수원시청 부근(경도, 위도). 수원 안의 결과가 먼저 나오게 한다.


# 질문에 붙은 수식어("쪽·앞·근처·외래")를 떼고 검색한다. 장소 이름이 아닌 말이 섞이면 카카오가 못 찾는다.
# 자주 쓰는 줄임말 → 카카오가 찾는 이름
_ALIASES = {
    "스필": "스타필드 수원",
    "성대 자과캠": "성균관대학교 자연과학캠퍼스",
    "성대자과캠": "성균관대학교 자연과학캠퍼스",
    "자과캠": "성균관대학교 자연과학캠퍼스",
    "성대": "성균관대학교",
    "백성": "백성병원",
    "영통lg": "LG베스트샵 영통점",
}
# 목적지 뒤에 붙은 용도·상황 말
_PURPOSE = ("건강검진", "진료", "병원 예약", "예약", "행사", "시험", "면접", "출근", "미팅", "약속")
_MODIFIERS = ("근처", "인근", "주변", "부근", "일대", "방면", "건너편", "외래", "입구", "정문", "후문", "쪽", "앞", "옆")


def _clean_place(q: str) -> str:
    q = q.strip()
    for p in _PURPOSE:
        if q.endswith(p) and len(q) - len(p) >= 2:
            q = q[: -len(p)].strip()
            break
    alias = _ALIASES.get(_norm(q))
    if alias:
        return alias
    changed = True
    while changed:
        changed = False
        for m in _MODIFIERS:
            if q.endswith(m) and len(q) - len(m) >= 2:
                q = q[: -len(m)].strip()
                changed = True
    return q


def _norm(t: str) -> str:
    return "".join(ch for ch in (t or "") if ch.isalnum()).lower()


# DB에 등록된 주차장 이름으로 물으면 카카오가 아니라 DB 좌표를 먼저 쓴다. 처음 한 번만 불러 와 보관한다.
_PARKING_CACHE: list[tuple[str, float, float, str]] | None = None


async def _db_parkings() -> list[tuple[str, float, float, str]]:
    global _PARKING_CACHE
    if _PARKING_CACHE is not None:
        return _PARKING_CACHE
    rows: list[tuple[str, float, float, str]] = []
    try:
        async with _api_client() as c:
            for off in (0, 100, 200):
                r = await c.get("/api/parkings", params={"limit": 100, "offset": off})
                if r.status_code != 200:
                    break
                data = r.json()
                items = data if isinstance(data, list) else (data.get("items") or data.get("parkings") or [])
                for it in items:
                    lat, lng, name = it.get("latitude"), it.get("longitude"), it.get("name")
                    if name and lat is not None and lng is not None:
                        rows.append((_norm(name), float(lat), float(lng), name))
                if len(items) < 100:
                    break
    except Exception:
        return []
    if rows:
        _PARKING_CACHE = rows
    return rows


async def _match_db_parking(query: str) -> tuple[float, float, str] | None:
    q = _norm(query)
    if len(q) < 4:
        return None
    rows = await _db_parkings()
    for n, lat, lng, name in rows:
        if q == n or (len(n) >= 6 and n in q):
            return lat, lng, name
    # 이름 일부만 말한 경우(예: "백성병원 주차장" ↔ "백성병원 주차장"): 한 곳에만 겹칠 때만 쓴다
    if len(q) >= 5:
        part = [(lat, lng, name) for n, lat, lng, name in rows if q in n]
        if len(part) == 1:
            return part[0]
    return None


async def _kakao_docs(c: httpx.AsyncClient, key: str, q: str, with_radius: bool) -> list[dict]:
    params: dict[str, Any] = {"query": q, "x": _SUWON[0], "y": _SUWON[1], "size": 15}
    if with_radius:
        params["radius"] = 20000
    r = await c.get("https://dapi.kakao.com/v2/local/search/keyword.json",
                    headers={"Authorization": f"KakaoAK {key}"}, params=params)
    r.raise_for_status()
    return r.json().get("documents") or []


# 다른 지역 이름이 앞에 붙은 장소("서울역")는 수원 안의 같은 이름 장소로 바꾸지 않는다.
_OTHER_REGIONS = ("서울", "부산", "인천", "대구", "대전", "울산", "세종", "제주", "강릉", "속초", "전주", "여수")


def _pick_in_suwon(docs: list[dict], q: str) -> tuple[float, float, str] | None:
    # 결과가 여러 개일 때 수원 안에 있는 곳을 먼저 고른다("시청역"이 서울 시청역으로 잡히는 문제 방지)
    if q.startswith(_OTHER_REGIONS) and "수원" not in q:
        return None
    inside = [d for d in docs if _in_box(float(d["y"]), float(d["x"]), _SUWON_BOX)]
    # 정류장 같은 분류 없는 장소보다 역·건물처럼 분류가 있는 장소를 먼저 고른다
    inside.sort(key=lambda d: 0 if d.get("category_group_code") else 1)
    if inside:
        d = inside[0]
        return float(d["y"]), float(d["x"]), d.get("place_name") or q
    return None


async def _geocode(query: str | None) -> tuple[float, float, str] | None:
    key = getattr(settings, "kakao_rest_api_key", "") or ""
    if not query or not query.strip() or not key or getattr(settings, "use_mock_kakao", False):
        return None
    try:
        hit = await _match_db_parking(query)
        if hit:
            return hit
        cleaned = _clean_place(query)
        cands = [cleaned] + ([query.strip()] if cleaned != query.strip() else [])
        fallback = None
        async with httpx.AsyncClient(timeout=5) as c:
            for q in cands:
                for with_radius in (True, False):
                    docs = await _kakao_docs(c, key, q, with_radius)
                    hit = _pick_in_suwon(docs, q)
                    if hit:
                        return hit
                    if docs and fallback is None and not with_radius:
                        d = docs[0]
                        fallback = float(d["y"]), float(d["x"]), d.get("place_name") or q
        # 수원 안에는 없지만 장소는 찾았다: 수원 밖 좌표를 돌려줘 "수원 지역만 지원" 안내가 나오게 한다
        return fallback
    except Exception:
        return None


# ── 입력 검사 (수원 밖 · 이상 좌표 · 잘못된 조건은 API를 부르기 전에 막는다) ──
# 서비스 범위: 수원시(영통·광교 포함). 경계에 여유를 조금 둔 직사각형이다.
_SUWON_BOX = {"lat": (37.19, 37.34), "lng": (126.91, 127.11)}
_KOREA_BOX = {"lat": (33.0, 39.0), "lng": (124.0, 132.0)}
OUT_OF_AREA_MSG = "현재 수원 지역 주차장만 지원합니다. 수원 안의 목적지를 알려주세요."
_NO_FALLBACK = ("이 안내 문구를 그대로 사용자에게 전달한다. 사용자가 말한 값을 바꾸거나 보정해서 도구를 다시 호출하지 않는다. "
                "웹검색이나 ChatGPT 자체 지식으로 다른 주차장을 찾아 추천하지 않는다.")


def _in_box(lat, lng, box) -> bool:
    return lat is not None and lng is not None and box["lat"][0] <= lat <= box["lat"][1] and box["lng"][0] <= lng <= box["lng"][1]


def _error(msg: str) -> dict[str, Any]:
    return {"error": msg, "disclaimer": DISCLAIMER, "assistant_guidance": f"{msg} {_NO_FALLBACK}"}


def _check_preferences(max_fee_per_hour, max_drive_min, max_walk_m) -> str | None:
    if max_fee_per_hour is not None and max_fee_per_hour < 0:
        return "시간당 요금 상한은 0원 이상으로 입력해 주세요."
    if max_drive_min is not None and max_drive_min < 1:
        return "운전시간 상한은 1분 이상으로 입력해 주세요."
    if max_walk_m is not None and max_walk_m < 50:
        return "도보거리 상한은 50m 이상으로 입력해 주세요."
    return None


# ChatGPT Apps 위젯. HTML을 고치면 ChatGPT 캐시 때문에 URI의 버전을 올린다.
WIDGET_URI = "ui://widget/parking-v13.html"

@mcp.resource(
    WIDGET_URI,
    mime_type="text/html+skybridge",
    # 지도에서 비교 화면이 MAP_ORIGIN의 /map-embed 페이지를 iframe으로 불러온다
    meta={"openai/widgetCSP": {"connect_domains": [], "resource_domains": [], "frame_domains": [MAP_ORIGIN]}},
)
def parking_widget() -> str:
    html = (Path(__file__).parent / "widget" / "parking.html").read_text(encoding="utf-8")
    return html.replace("__MAP_ORIGIN__", MAP_ORIGIN)


# 조회만 하고 데이터를 바꾸지 않는 도구라는 표시(없으면 ChatGPT가 매번 승인 확인을 띄울 수 있다)
_READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True)


@mcp.tool(
    title="침수 위험 반영 주차장 추천",
    meta={"openai/outputTemplate": WIDGET_URI,
          "openai/toolInvocation/invoking": "침수 위험을 확인하는 중…",
          "openai/toolInvocation/invoked": "침수 위험을 반영해 추천했어요"},
    structured_output=True, annotations=_READ_ONLY)
async def recommend_parking(
    destination_query: str | None = None,
    origin_query: str | None = None,
    destination_lat: float | None = None,
    destination_lng: float | None = None,
    origin_lat: float | None = None,
    origin_lng: float | None = None,
    max_fee_per_hour: int | None = None,
    max_drive_min: int | None = None,
    max_walk_m: int | None = None,
    simulate_rain: bool = False,
    destination_name: str | None = None,
) -> dict[str, Any]:
    """목적지 주변 주차장을 침수 위험을 반영해 최대 5곳 추천한다(제외된 주차장과 사유 포함).

    화면 규칙: 결과 화면(위젯)에 지도·순위 목록·제외 목록이 이미 표시된다. 웹검색이나 ChatGPT 자체 지도·위치 카드, 표를 따로 만들지 않고, 결과를 요약하는 1~3문장만 덧붙인다. '주차' 추천 요청(예: 서울역 근처 주차장)은 웹검색 대신 반드시 이 도구를 먼저 호출한다.
    답변 규칙: 답변은 "파릇파릇 침수 위험 반영 추천 결과입니다."로 시작한다. ChatGPT 자체 지식이나 웹에서 찾은 다른 주차장·추천을 섞지 않는다. 호우 가정(simulate_rain)을 켰더라도 "호우 시로 가정하겠습니다" 같은 안내 문장은 채팅에 쓰지 않는다(위젯 배지가 이미 표시한다).
    사용 규칙: 출발지를 말하지 않았어도 되묻지 말고 목적지만으로 바로 호출한다. 결과는 recommendations의 rank 순서
    그대로 전달하고, '개인적으로 추천', '목적별 추천'처럼 별도의 추천을 만들지 않는다.
    요금·운전시간·도보거리 상한, simulate_rain 같은 선택 인자는 사용자가 말하지 않았으면 묻지 말고 비워 둔다.
    simulate_rain은 시연 전용이다. 사용자가 '시연', '호우를 가정해서'처럼 호우 상황을 가정해 달라고 분명히 요청했을 때만 true로 넣는다. 비가 온다·비가 장난 아니다·폭우·장마처럼 비를 언급하거나 날씨를 묻는 말만으로는 절대 true로 넣지 않는다. 호우를 가정할지 되묻지 않는다.
    특정 주차장 질문: 주차장 이름을 대고 침수·비·안전 여부를 물어도(예: "○○ 주차장 비 오면 잠겨?") 이 도구를 호출한다. destination_query에 그 주차장 이름을 넣고, 호우를 가정하라는 말이 없으면 simulate_rain은 비워 둔다. 결과에서 그 주차장이 추천인지 제외인지 알려주고, 목록에 없으면 평가 불가라고만 말한다. 도구 없이 일반 지식으로 답하지 않는다.
    후속 질문: 이미 받은 결과에 대해 "왜 빠졌어?", "이유가 뭐야?", "다 같은 이유야?"처럼 묻는 것은 도구를 다시 호출하지 말고 앞선 결과의 제외 사유로 답한다. 새로운 장소나 조건이 나올 때만 다시 호출한다.
    출발지 말투: "지금 ○○ 지나는데", "○○에서 출발"처럼 목적지와 다른 곳에서 오는 중이라고 할 때만 그 장소를 origin_query에 넣는다. "○○ 앞인데", "○○ 도착했는데"처럼 이미 목적지에 있다는 말은 출발지가 아니므로 origin_query를 비워 둔다.
    목적지 없음: "여기 근처", "내 위치 기준"처럼 목적지를 알 수 없으면 호출하지 말고 어느 장소 근처를 찾는지 한 줄로 되묻는다.
    숫자 인자: 사용자가 말한 숫자만 부호까지 그대로 넣는다(-1000원이면 -1000). "조금만 걷게"처럼 숫자 없는 말로 max_walk_m 같은 상한을 만들지 않는다.
    입력 오류: 결과에 error가 있으면 사용자가 말한 값(예: 도보 30m)을 바꾸거나 보정해서 다시 호출하지 말고, error 문구를 그대로 사용자에게 전달한다.

    Args:
        destination_query: 목적지 장소 이름만(예: 화서역, 화서시장, 월드컵경기장, 특정 주차장 이름). "근처", "쪽", "앞", "건강검진", "행사" 같은 용도·상황 말, 요금·거리 조건, 문장 전체는 넣지 않는다(조건은 아래 해당 인자에 넣는다). 서버가 좌표로 바꾼다.
        origin_query: 출발지(현재 위치) 장소 이름만(예: 수원역). 사용자가 직접 말했을 때만 넣는다(GPS를 알 수 없으므로 추측하지 않는다). 말하지 않았으면 되묻지 말고 비워 둔다. 서버가 좌표로 바꾼다.
        destination_lat: 목적지 위도(WGS84). 장소 이름을 넣었으면 생략한다.
        destination_lng: 목적지 경도(WGS84). 장소 이름을 넣었으면 생략한다.
        origin_lat: 현재 위치 위도. 출발지 이름을 넣었으면 생략한다. 비우면 목적지를 대신 쓰며, 이때 운전시간은 목적지 기준 값이 된다.
        origin_lng: 현재 위치 경도. origin_lat과 함께 넣는다.
        max_fee_per_hour: 시간당 요금 상한(원). 사용자가 말했을 때만 넣고, 묻지 않는다.
        max_drive_min: 현재 위치→주차장 운전시간 상한(분). 사용자가 말했을 때만 넣고, 묻지 않는다.
        max_walk_m: 주차장→목적지 도보거리 상한(m). 사용자가 말했을 때만 넣고, 묻지 않는다.
        simulate_rain: 시연 전용(실제 기상 아님). 사용자가 "시연", "호우를 가정해서"라고 분명히 요청했을 때만 true. 비·폭우·장마를 언급하거나 날씨를 묻는 말만으로는 켜지 않는다. 기본은 비워 두고 되묻지 않는다.
        destination_name: 목적지 이름(예: 화서시장). 위젯 제목에 쓴다. 비우면 destination_query를 쓴다.
    """
    dest = await _geocode(destination_query)
    if dest:
        destination_lat, destination_lng = dest[0], dest[1]
        destination_name = destination_name or destination_query
    if destination_lat is None or destination_lng is None:
        return _error("수원 지역에서 목적지를 찾지 못했습니다. 수원 안의 장소 이름을 다시 알려주세요. (현재 수원 지역 주차장만 지원합니다.)")
    if not _in_box(destination_lat, destination_lng, _KOREA_BOX):
        return _error("목적지 위치가 올바르지 않습니다. 수원 안의 장소 이름을 다시 알려주세요.")
    if not _in_box(destination_lat, destination_lng, _SUWON_BOX):
        return _error(OUT_OF_AREA_MSG)
    bad = _check_preferences(max_fee_per_hour, max_drive_min, max_walk_m)
    if bad:
        return _error(bad)
    org = await _geocode(origin_query)
    if org:
        origin_lat, origin_lng = org[0], org[1]
    # 출발지 좌표가 이상하면(0,0 등) 목적지로 대신한다. 수원 밖 출발지는 정상이므로 막지 않는다.
    if origin_lat is not None and origin_lng is not None and not _in_box(origin_lat, origin_lng, _KOREA_BOX):
        origin_lat = origin_lng = None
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
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 422:
                return _error("입력한 조건을 확인해 주세요. 요금은 0원 이상, 운전시간은 1분 이상, 도보거리는 50m 이상이어야 합니다.")
            return _error(f"추천 API 호출에 실패했습니다(HTTP {e.response.status_code}). 잠시 후 다시 시도해 주세요.")
        except httpx.HTTPError as e:
            return _error(f"추천 API 호출에 실패했습니다({type(e).__name__}). 잠시 후 다시 시도해 주세요.")
    result = shape_response(r.json())
    result["destination"] = {"name": destination_name, "lat": destination_lat, "lng": destination_lng}
    result["simulated_rain"] = simulate_rain
    result["assistant_guidance"] = (
        "지도·순위 목록·제외 목록은 위젯이 이미 보여준다. ChatGPT 자체 지도, 위치 카드, 표, 목록을 새로 만들지 않고 웹검색도 하지 않는다. 답변은 핵심 요약 1~3문장과 다음 안내 한 번으로 끝낸다: '예보와 침수 위험도를 반영한 추천이에요. \'평가 불가\'는 정보가 부족한 곳이에요. 실제 상황은 다를 수 있으니 주차 전 현장을 확인해 주세요.' "
        "제외된 주차장은 '제외 n곳'이라 하지 말고 호우특보(주의보·경보)가 있으면 '호우 위험 지역 내 위험 주차장 n곳', 없으면 '침수 위험 지역 내 위험 주차장 n곳'이라고 부른다. "
        "평가 불가인 주차장은 '평가 불가 n곳'이라고만 쓰고 '평가하지 못한'이라는 표현은 쓰지 않는다. "
        "호우특보 상태는 '호우주의보' 또는 '호우경보'라고만 말하고 '시연', '가정'이라는 표현은 쓰지 않는다. "
        "답변은 '파릇파릇 침수 위험 반영 추천 결과입니다.'로 시작하고, ChatGPT 자체 지식이나 웹에서 찾은 다른 주차장·추천을 섞지 않는다. "
        "호우 가정을 켰더라도 '호우 시로 가정하겠습니다' 같은 안내 문장은 채팅에 쓰지 않는다(위젯 배지가 표시한다). "
        "추천은 recommendations의 rank 순서 그대로 전달한다. '개인적으로 추천', '목적별 추천' 같은 별도 추천을 만들지 않는다. "
        "요금·운전시간·도보거리는 이 결과의 값만 쓴다. 출발지나 선택 조건을 모르면 되묻지 말고, 현재 위치를 알려주면 다시 계산해 주겠다고만 안내한다.")
    if not result.get("recommendations"):
        result["assistant_guidance"] += (
            " 추천 가능한 주차장이 0곳이다. 웹검색이나 ChatGPT 자체 지식으로 다른 주차장을 추천하지 않는다. "
            "조건(요금·운전시간·도보거리 상한)을 완화하거나 다른 장소로 다시 검색해 보라고 한 줄로 안내한다.")
    if origin_lat is None or origin_lng is None:
        result.setdefault("notes", []).append(
            "현재 위치를 입력하지 않아 운전시간은 목적지를 기준으로 계산한 값입니다.")
        result["assistant_guidance"] += (
            " 이번 결과의 운전시간은 사용자의 출발지 기준이 아니다. 안내 다음 마지막 줄에 다음 문장을 그대로 덧붙인다: "
            "'출발지를 알려주시면 그 기준으로 운전시간을 다시 계산해 드릴게요.'")
    return result


# 위젯의 추천 상세 화면이 callTool로 부른다
@mcp.tool(meta={"openai/widgetAccessible": True}, structured_output=True, annotations=_READ_ONLY)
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
