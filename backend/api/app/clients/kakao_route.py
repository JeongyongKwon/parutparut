"""경로 조회 원시 호출 (도보: 카카오맵, 운전: 카카오모빌리티).

- 도보: GET https://dapi.kakao.com/v2/routing/walk   (카카오 공식 문서 확인)
- 운전: GET https://apis-navi.kakaomobility.com/v1/directions
        ⚠️ 블로그 글 기준으로 작성했고 공식 문서는 확인하지 못했다. 실제 호출 시 응답을 확인할 것.
        카카오모빌리티 쪽이라 앱에서 자동차 길찾기 사용 설정이 따로 필요할 수 있다.
- 실패하면 KakaoError. 오류 메시지에는 키가 들어가지 않는다.
"""
import httpx

from app.clients.kakao_local import KakaoError
from app.core.config import settings

WALK_URL = "https://dapi.kakao.com/v2/routing/walk"
DRIVE_URL = "https://apis-navi.kakaomobility.com/v1/directions"


def _headers() -> dict:
    key = settings.kakao_rest_api_key.strip()
    if not key:
        raise KakaoError("KAKAO_REST_API_KEY 가 설정되지 않았습니다.")
    return {"Authorization": f"KakaoAK {key}"}


async def _get(client: httpx.AsyncClient, url: str, params: dict, label: str) -> dict:
    try:
        resp = await client.get(url, headers=_headers(), params=params)
    except httpx.TimeoutException as e:
        raise KakaoError(f"{label} 응답 시간 초과") from e
    except httpx.HTTPError as e:
        raise KakaoError(f"{label} 호출 실패: {type(e).__name__}") from e
    if resp.status_code != 200:
        raise KakaoError(f"{label} 오류 {resp.status_code}: {resp.text[:200]}")
    try:
        return resp.json()
    except ValueError as e:
        raise KakaoError(f"{label} 응답을 해석하지 못했습니다") from e


async def walk(client, s_lat: float, s_lng: float, e_lat: float, e_lng: float) -> tuple[int, int]:
    """도보 (거리 m, 시간 초)."""
    data = await _get(
        client, WALK_URL,
        {"start_x": s_lng, "start_y": s_lat, "end_x": e_lng, "end_y": e_lat},
        "도보 경로",
    )
    route = data.get("route")
    if not route:
        raise KakaoError(f"도보 경로를 찾지 못했습니다 ({data.get('status', '알 수 없음')})")
    try:
        p = route["properties"]
        return int(p["totalDistance"]), int(p["totalTime"])
    except (KeyError, TypeError, ValueError) as e:
        raise KakaoError("도보 경로 응답 형식이 예상과 다릅니다") from e


async def drive(client, s_lat: float, s_lng: float, e_lat: float, e_lng: float) -> tuple[int, int]:
    """운전 (거리 m, 시간 초)."""
    data = await _get(
        client, DRIVE_URL,
        {"origin": f"{s_lng},{s_lat}", "destination": f"{e_lng},{e_lat}", "priority": "TIME"},
        "자동차 경로",
    )
    routes = data.get("routes") or []
    if not routes:
        raise KakaoError("자동차 경로를 찾지 못했습니다")
    r = routes[0]
    if r.get("result_code", 0) != 0:
        raise KakaoError(f"자동차 경로 실패: {r.get('result_msg', r.get('result_code'))}")
    try:
        s = r["summary"]
        return int(s["distance"]), int(s["duration"])
    except (KeyError, TypeError, ValueError) as e:
        raise KakaoError("자동차 경로 응답 형식이 예상과 다릅니다") from e
