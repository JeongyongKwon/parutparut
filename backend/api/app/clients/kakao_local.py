"""카카오 로컬 API: 목적지 주변 주차장(PK6) 탐색.

- 키는 .env 의 KAKAO_REST_API_KEY 에서만 읽는다. 로그·오류 메시지에 키를 넣지 않는다.
- USE_MOCK_KAKAO=true 이면 쿼터를 쓰지 않고 가짜 응답을 돌려준다.
"""
import httpx
from pydantic import BaseModel

from app.core.config import settings

CATEGORY_URL = "https://dapi.kakao.com/v2/local/search/category.json"
KEYWORD_URL = "https://dapi.kakao.com/v2/local/search/keyword.json"
PARKING_CODE = "PK6"   # 주차장
PAGE_SIZE = 15         # 카카오 카테고리 검색의 페이지당 최대 개수
MAX_PAGES = 5          # 한 번의 탐색에서 읽을 최대 페이지 수
MAX_RADIUS_M = 20000   # 카카오 반경 상한


class KakaoPlace(BaseModel):
    kakao_id: str
    name: str
    lat: float
    lng: float
    distance_m: int | None = None
    address: str | None = None


class KakaoError(Exception):
    """카카오 호출 실패. 메시지는 사용자·로그에 그대로 써도 안전하다(키 미포함)."""


def _to_place(doc: dict) -> KakaoPlace:
    dist = doc.get("distance")
    return KakaoPlace(
        kakao_id=str(doc["id"]),
        name=doc["place_name"],
        lat=float(doc["y"]),   # y = 위도
        lng=float(doc["x"]),   # x = 경도
        distance_m=int(dist) if dist not in (None, "") else None,
        address=doc.get("road_address_name") or doc.get("address_name") or None,
    )


def _mock_places(radius_m: int) -> list[KakaoPlace]:
    # 개발용 가짜 데이터. 좌표는 실제와 다른 임의 값이다.
    items = [
        ("1310605407", "수원시립미술관 주차장", 37.2840, 127.0160, 163),
        ("20593324", "한우물주차장", 37.2832, 127.0151, 185),
        ("20596061", "팔달중앙주차장", 37.2801, 127.0160, 233),
        ("20588137", "팔창주차장", 37.2805, 127.0120, 264),
        ("1640941162", "행궁제2주차장", 37.2810, 127.0115, 278),
    ]
    return [
        KakaoPlace(kakao_id=i, name=n, lat=la, lng=lo, distance_m=d)
        for i, n, la, lo, d in items
        if d <= radius_m
    ]


async def search_pk6(
    client: httpx.AsyncClient,
    lat: float,
    lng: float,
    radius_m: int,
    max_pages: int = MAX_PAGES,
) -> list[KakaoPlace]:
    """(lat, lng) 중심 반경 radius_m 이내 주차장을 거리순으로 반환한다."""
    radius_m = max(1, min(int(radius_m), MAX_RADIUS_M))

    if settings.use_mock_kakao:
        return _mock_places(radius_m)

    key = settings.kakao_rest_api_key.strip()
    if not key:
        raise KakaoError("KAKAO_REST_API_KEY 가 설정되지 않았습니다.")
    headers = {"Authorization": f"KakaoAK {key}"}

    places: list[KakaoPlace] = []
    for page in range(1, max_pages + 1):
        params = {
            "category_group_code": PARKING_CODE,
            "x": lng,
            "y": lat,
            "radius": radius_m,
            "sort": "distance",
            "page": page,
            "size": PAGE_SIZE,
        }
        try:
            resp = await client.get(CATEGORY_URL, headers=headers, params=params)
        except httpx.TimeoutException as e:
            raise KakaoError("카카오 응답 시간 초과") from e
        except httpx.HTTPError as e:
            raise KakaoError(f"카카오 호출 실패: {type(e).__name__}") from e

        if resp.status_code != 200:
            raise KakaoError(f"카카오 오류 {resp.status_code}: {resp.text[:200]}")

        data = resp.json()
        places.extend(_to_place(d) for d in data.get("documents", []))
        if data.get("meta", {}).get("is_end", True):
            break
    return places


async def geocode(client: httpx.AsyncClient, query: str) -> KakaoPlace | None:
    """목적지 텍스트(예: '화성행궁')를 좌표로 바꾼다. 결과가 없으면 None."""
    if settings.use_mock_kakao:
        return KakaoPlace(kakao_id="mock", name=query, lat=37.2819, lng=127.0143)

    key = settings.kakao_rest_api_key.strip()
    if not key:
        raise KakaoError("KAKAO_REST_API_KEY 가 설정되지 않았습니다.")
    try:
        resp = await client.get(
            KEYWORD_URL,
            headers={"Authorization": f"KakaoAK {key}"},
            params={"query": query, "size": 1},
        )
    except httpx.TimeoutException as e:
        raise KakaoError("카카오 응답 시간 초과") from e
    except httpx.HTTPError as e:
        raise KakaoError(f"카카오 호출 실패: {type(e).__name__}") from e
    if resp.status_code != 200:
        raise KakaoError(f"카카오 오류 {resp.status_code}: {resp.text[:200]}")
    docs = resp.json().get("documents", [])
    return _to_place(docs[0]) if docs else None
