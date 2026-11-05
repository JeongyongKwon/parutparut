"""기상청 단기예보 API (공공데이터포털 VilageFcstInfoService_2.0).

- 초단기실황 getUltraSrtNcst : 현재 1시간 강수량(RN1)
- 초단기예보 getUltraSrtFcst : 이후 6시간 시간별 강수량(RN1)
BE 합의: 누적 강수량은 생략(recent_cum_mm=None), 범위 문자열은 상한값, 모르면 None(0 아님).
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
_cache: dict[tuple[int, int], tuple[float, "Weather"]] = {}


class KmaError(Exception):
    pass


@dataclass
class Weather:
    nx: int
    ny: int
    current_mm: float | None = None            # 현재 1시간 강수량(mm)
    forecast_mm: list[float | None] = field(default_factory=list)  # 이후 6시간
    recent_cum_mm: float | None = None         # 누적: 생략 합의 → 항상 None
    simulate_rain: bool = False
    warnings: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)   # 정보성 안내(오류 아님, 캐시 허용)

    @property
    def max_mm(self) -> float | None:
        vals = [v for v in [self.current_mm, *self.forecast_mm] if v is not None]
        return max(vals) if vals else None


def parse_rn1(text) -> float | None:
    """'강수없음'→0, '1mm 미만'→1, '30~50mm'→50, '50.0mm 이상'→50, '2.5'→2.5, 이해 못 하면 None."""
    if text is None:
        return None
    s = str(text).strip()
    if s in ("", "-", "null"):
        return None
    if "강수없음" in s:
        return 0.0
    nums = re.findall(r"\d+(?:\.\d+)?", s)
    if not nums:
        return None
    return float(nums[-1])  # 범위면 상한, '미만/이상'이면 그 숫자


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
    """기준 시각 다음 정시부터 6시간을 맞추고 누락 시간은 None으로 보존한다."""
    first = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    indexed = {(r['fcstDate'], r['fcstTime']): parse_rn1(r.get('fcstValue')) for r in rows}
    return [indexed.get(((first+timedelta(hours=i)).strftime('%Y%m%d'),
                         (first+timedelta(hours=i)).strftime('%H%M'))) for i in range(6)]


def fill_horizon(slots: list) -> tuple[list, int]:
    """끝쪽 칸만 비어 있으면(기상청 예보 범위 밖) 직전 값으로 채운다. 중간이 빈 경우는 그대로 둔다.

    매시 0~44분에는 직전 발표본(HH:30)만 있어 다음 정시 기준 6번째 시간이 제공되지 않는다.
    반환: (채운 목록, 채운 칸 수)
    """
    out = list(slots)
    last = max((i for i, v in enumerate(out) if v is not None), default=None)
    if last is None:
        return out, 0
    n = 0
    for i in range(last + 1, len(out)):
        out[i] = out[last]
        n += 1
    return out, n


async def fetch_weather_grid(client: httpx.AsyncClient, nx: int, ny: int) -> Weather:
    hit = _cache.get((nx, ny))
    if hit and time.monotonic() - hit[0] < CACHE_TTL:
        return hit[1]

    now = datetime.now(KST)
    w = Weather(nx, ny)
    try:
        d, t = _ncst_base(now)
        for it in await _get(client, "getUltraSrtNcst", d, t, nx, ny):
            if it.get("category") == "RN1":
                w.current_mm = parse_rn1(it.get("obsrValue"))
    except KmaError as e:
        w.warnings.append(f"현재 강수 실황을 가져오지 못했습니다: {e}")
    try:
        d, t = _fcst_base(now)
        rows = [i for i in await _get(client, "getUltraSrtFcst", d, t, nx, ny) if i.get("category") == "RN1"]
        rows.sort(key=lambda i: (i["fcstDate"], i["fcstTime"]))
        w.forecast_mm, filled = fill_horizon(forecast_slots(rows, now))
        if filled:
            w.notes.append(f"예보 범위 밖 {filled}시간은 직전 예보값으로 대체")
        if any(v is None for v in w.forecast_mm):
            w.warnings.append("향후 6시간 예보 일부 또는 전체 누락")
    except KmaError as e:
        w.warnings.append(f"강수 예보를 가져오지 못했습니다: {e}")

    if not w.warnings:  # 실패 결과는 캐시하지 않는다
        _cache[(nx, ny)] = (time.monotonic(), w)
    return w
