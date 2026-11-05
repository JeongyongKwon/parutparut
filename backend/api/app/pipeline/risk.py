"""4단계: 위험 평가 + 위험 필터.

⚠️ evaluate_risk 의 본문은 BE 분이 채울 부분이다. 지금은 임시 구현(TEMP)이다.
   입력·출력 형식(시그니처)만 유지하면 이 파일만 교체하면 된다.
"""
from dataclasses import dataclass

from app.core.pipeline_config import UNKNOWN_RISK_POLICY
from app.schemas import FloodRecord, Parking


@dataclass
class RiskResult:
    level: str  # "low" | "mid" | "high" | "unknown"
    score: float | None = None
    reason: str | None = None


def evaluate_risk(
    lot: Parking, flood: list[FloodRecord], weather: dict | None
) -> RiskResult:
    """TEMP: BE 분 함수로 교체될 임시 구현.

    weather 는 기상청 연동 전까지 {"simulate_rain": bool} 형태의 자리표시자다.
    - 호우 시뮬레이션이 꺼져 있으면 모두 'unknown'(미확인)으로 통과시킨다.
    - 켜져 있으면 침수 기록 중 위험등급 high 이거나 침수심 0.5m 이상이 있으면 'high'.
    """
    rain = bool(weather and weather.get("simulate_rain"))
    if not rain:
        return RiskResult("unknown", reason="위험 평가 미적용")
    risky = [f for f in flood if f.risk_grade == "high" or (f.depth_m or 0) >= 0.5]
    if risky:
        return RiskResult("high", reason="침수 위험 기록이 있습니다 (임시 규칙)")
    if flood:
        return RiskResult("low")
    return RiskResult("unknown", reason="침수 기록 없음")


def risk_filter(
    lots: list[Parking],
    flood_by_id: dict[int, list[FloodRecord]],
    weather: dict | None,
) -> tuple[list[tuple[Parking, RiskResult]], list[tuple[Parking, str]]]:
    """(통과 [(주차장, 결과)], 제외 [(주차장, 사유)])"""
    safe: list[tuple[Parking, RiskResult]] = []
    excluded: list[tuple[Parking, str]] = []
    for lot in lots:
        res = evaluate_risk(lot, flood_by_id.get(lot.parking_id, []), weather)
        if res.level == "high":
            excluded.append((lot, f"침수 위험 후보: {res.reason or '위험도 높음'}"))
        elif res.level == "unknown" and UNKNOWN_RISK_POLICY == "exclude":
            excluded.append((lot, "위험정보를 확인할 수 없어 제외했습니다."))
        else:
            safe.append((lot, res))
    return safe, excluded
