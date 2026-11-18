"""기상청 단기예보 API (공공데이터포털 VilageFcstInfoService_2.0).

- 초단기실황 getUltraSrtNcst : 현재 1시간 강수량(RN1)
- 초단기예보 getUltraSrtFcst : 다음 정시부터 3시간의 시간별 강수량(RN1)을 판정에 사용
BE 합의: 누적 강수량은 생략(recent_cum_mm=None), 범위 문자열은 평균값, 모르면 None(0 아님).
격자(nx, ny)별로 10분 캐시한다.
"""
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote
import re

import httpx

from app.core.config import settings
from app.core.geo import to_kma_grid

BASE = "http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0"
KST = timezone(timedelta(hours=9))
CACHE_TTL = 600
FORECAST_HOURS = 3
_cache: dict[tuple[int, int], tuple[float, datetime, "Weather"]] = {}


class KmaError(Exception):
    pass


@dataclass
class Weather:
    nx: int
    ny: int
    warning_level: str = "unknown"  # 실제 특보 공급처 연결은 팀원 담당
    warning_metadata: dict = field(default_factory=dict)
    raw_values: dict = field(default_factory=dict)
    current_mm: float | None = None            # 현재 1시간 강수량(mm)
    forecast_mm: list[float | None] = field(default_factory=lambda: [None] * FORECAST_HOURS)
    recent_cum_mm: float | None = None         # 누적: 생략 합의 → 항상 None
    simulate_rain: bool = False
    warnings: list[str] = field(default_factory=list)

    @property
    def max_mm(self) -> float | None:
        vals = [v for v in [self.current_mm, *self.forecast_mm] if v is not None]
        return max(vals) if vals else None


def parse_rn1(text) -> float | None:
    """강수량을 정규화하며 '1mm 미만'에는 계산용 대표값 0.5를 사용한다."""
    if text is None:
        return None
    s = str(text).strip()
    if s in ("", "-", "null"):
        return None
    if "강수없음" in s:
        return 0.0
    if re.fullmatch(r'1\s*mm\s*미만', s):
        return 0.5
    if '미만' in s or '이상' in s: return None
    if re.fullmatch(r'\d+(?:\.\d+)?(?:\s*mm)?', s): return float(re.search(r'\d+(?:\.\d+)?',s)[0])
    match=re.fullmatch(r'(\d+(?:\.\d+)?)\s*(?:~|～|-)\s*(\d+(?:\.\d+)?)\s*(?:mm)?',s)
    if match:
        low,high=map(float,match.groups())
        return (low+high)/2 if low<=high else None
    return None



def _key() -> str:
    return unquote(settings.kma_service_key)  # Encoding 키를 붙여도 이중 인코딩 방지


async def _get(client: httpx.AsyncClient, op: str, base_date: str, base_time: str, nx: int, ny: int) -> list[dict]:
    params = {
        "serviceKey": _key(), "pageNo": 1, "numOfRows": 100, "dataType": "JSON",
        "base_date": base_date, "base_time": base_time, "nx": nx, "ny": ny,
    }
    try:
        r = await client.get(f"{BASE}/{op}", params=params)
    except httpx.HTTPError as e:
        raise KmaError(f"기상청 호출 실패({type(e).__name__})") from e
    if r.status_code != 200:
        raise KmaError(f"기상청 HTTP {r.status_code}")
    try:
        body = r.json()["response"]
    except Exception:
        # 키 오류 등은 JSON이 아니라 XML/텍스트로 오는 경우가 있다 (키 값은 포함하지 않고 요약만)
        m = re.search(r"<returnAuthMsg>(.*?)</returnAuthMsg>", r.text)
        raise KmaError(f"기상청 응답 오류: {m.group(1) if m else r.text[:80]}") from None
    code = body["header"]["resultCode"]
    if code != "00":
        raise KmaError(f"기상청 오류 {code}: {body['header'].get('resultMsg')}")
    items = body.get("body", {}).get("items")
    return items["item"] if isinstance(items, dict) else []


def _ncst_base(now: datetime) -> tuple[str, str]:
    # 실황은 매시 정각 기준, 약 10분 뒤부터 제공
    t = now if now.minute >= 10 else now - timedelta(hours=1)
    return t.strftime("%Y%m%d"), t.strftime("%H00")


def _fcst_base(now: datetime) -> tuple[str, str]:
    # 예보는 매시 30분 기준 발표, 약 45분 뒤부터 제공
    t = now if now.minute >= 45 else now - timedelta(hours=1)
    return t.strftime("%Y%m%d"), t.strftime("%H30")


async def fetch_weather(client: httpx.AsyncClient, lat: float, lng: float) -> Weather:
    nx, ny = to_kma_grid(lat, lng)
    return await fetch_weather_grid(client, nx, ny)


def to_spec(w: Weather) -> dict:
    """BE 입력 형식 weather_by_grid[] 한 칸. 둘 다 못 가져왔으면 weather=None."""
    ok = w.current_mm is not None or any(v is not None for v in w.forecast_mm)
    return {
        "nx": w.nx, "ny": w.ny,
        "weather": {
            "current_mm_h": w.current_mm,
            "forecast_mm_h": w.forecast_mm,
            "recent_cum_mm": None,
            "window_h": None,
        } if ok else None,
    }


def forecast_slots(rows, now):
    """다음 정시부터 3시간을 맞추고 누락 시간은 None으로 보존한다."""
    first = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    indexed = {(row["fcstDate"], row["fcstTime"]): row.get("fcstValue") for row in rows}
    hours = [first + timedelta(hours=i) for i in range(FORECAST_HOURS)]
    return [parse_rn1(indexed.get((hour.strftime("%Y%m%d"), hour.strftime("%H%M"))))
            for hour in hours]


async def fetch_weather_grid(client: httpx.AsyncClient, nx: int, ny: int) -> Weather:
    now = datetime.now(KST)
    current_hour = now.replace(minute=0, second=0, microsecond=0)
    hit = _cache.get((nx, ny))
    if hit and hit[1] == current_hour and time.monotonic() - hit[0] < CACHE_TTL:
        return hit[2]

    w = Weather(nx, ny)
    try:
        d, t = _ncst_base(now)
        for it in await _get(client, "getUltraSrtNcst", d, t, nx, ny):
            if it.get("category") == "RN1":
                w.raw_values["current"] = it.get("obsrValue")
                w.current_mm = parse_rn1(it.get("obsrValue"))
    except KmaError as e:
        w.warnings.append(f"현재 강수 실황을 가져오지 못했습니다: {e}")
    try:
        d, t = _fcst_base(now)
        rows = [i for i in await _get(client, "getUltraSrtFcst", d, t, nx, ny) if i.get("category") == "RN1"]
        rows.sort(key=lambda i: (i["fcstDate"], i["fcstTime"]))
        w.raw_values["forecast"] = rows
        w.forecast_mm = forecast_slots(rows, now)
        if any(v is None for v in w.forecast_mm):
            w.warnings.append(f"향후 {FORECAST_HOURS}시간 예보 일부 또는 전체 누락")
    except KmaError as e:
        w.warnings.append(f"강수 예보를 가져오지 못했습니다: {e}")

    if w.current_mm is not None and not w.warnings:
        _cache[(nx, ny)] = (time.monotonic(), current_hour, w)
    return w
