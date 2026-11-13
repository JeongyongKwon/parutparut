"""기상청 기상특보 조회서비스(WthrWrnInfoService) — 수원 호우주의보/경보 여부.

getPwnStatus(특보현황조회)는 지역 필터가 없고, 응답 t6 에 '특보 종류별 지역 목록'이 문장으로 온다.
  예) "o 호우주의보 : 수원, 성남 ..."  →  줄 단위로 읽어 지역명이 들어 있는지 확인한다.
결과: none / advisory / warning / unknown (파싱·호출 실패는 unknown, 임의로 none 처리하지 않음)
"""
import re
import time
from dataclasses import dataclass
from urllib.parse import unquote

import httpx

from app.core.config import settings

URL = "http://apis.data.go.kr/1360000/WthrWrnInfoService/getPwnStatus"
CACHE_TTL = 300
_cache: tuple[float, "WarningStatus"] | None = None


@dataclass
class WarningStatus:
    level: str            # none | advisory | warning | unknown
    detail: str | None = None
    tm_ef: str | None = None   # 특보 발효 현황 시각(년월일시분)


def parse_status(t6: str | None, area: str) -> str:
    """t6 텍스트에서 area 가 호우경보/주의보 줄에 있는지. 경보가 우선."""
    if t6 is None:
        return "unknown"
    level = "none"
    for line in re.split(r"[\r\n]+|(?=o\s*[가-힣]+(?:주의보|경보))", str(t6)):
        if "호우" not in line:
            continue
        head, _, tail = line.partition(":")
        if area not in tail:
            continue
        if "경보" in head:   # 호우경보, 호우중대경보
            return "warning"
        if "주의보" in head:
            level = "advisory"
    return level


async def fetch_warning(client: httpx.AsyncClient) -> WarningStatus:
    global _cache
    if settings.use_mock_warning:
        return WarningStatus("none", "mock")
    if _cache and time.monotonic() - _cache[0] < CACHE_TTL:
        return _cache[1]
    params = {"serviceKey": unquote(settings.kma_service_key), "numOfRows": 10,
              "pageNo": 1, "dataType": "JSON"}
    try:
        r = await client.get(URL, params=params)
        if r.status_code != 200:
            return WarningStatus("unknown", f"HTTP {r.status_code}")
        body = r.json()["response"]
        code = str(body["header"]["resultCode"])
        if code in ("3", "03"):          # NODATA = 최근 7일 특보 없음
            st = WarningStatus("none", "no data")
        elif code not in ("0", "00"):
            return WarningStatus("unknown", f"오류 {code}")
        else:
            items = body.get("body", {}).get("items")
            items = items["item"] if isinstance(items, dict) else []
            items = items if isinstance(items, list) else [items]
            if not items:
                st = WarningStatus("none")
            else:
                latest = max(items, key=lambda i: str(i.get("tmFc", "")))
                st = WarningStatus(parse_status(latest.get("t6"), settings.warning_area_name),
                                   None, latest.get("tmEf"))
    except Exception as e:   # 키 오류(XML) 등: 키는 로그/응답에 포함하지 않는다
        return WarningStatus("unknown", f"조회 실패({type(e).__name__})")
    _cache = (time.monotonic(), st)
    return st
