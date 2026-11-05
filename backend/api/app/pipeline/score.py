"""6단계: 추천 점수 계산·정렬.

⚠️ score_candidates 의 본문은 BE 분이 채울 부분이다. 지금은 임시 구현(TEMP)이다.
   시그니처(입력 Candidate 목록, 출력 ScoredParking 목록)만 유지하면 이 파일만 교체하면 된다.
"""
from dataclasses import dataclass

from app.core import rules
from app.pipeline.risk import RiskResult
from app.pipeline.route import RouteResult
from app.schemas import Parking, Preferences, ScoredParking


@dataclass
class Candidate:
    lot: Parking
    risk: RiskResult
    route: RouteResult


def _penalty(value: float | None, ref: float) -> float:
    """기준값 대비 비율(0=최선, 1=기준값 이상). 값이 없으면 중간값 0.5."""
    if value is None:
        return 0.5
    return min(max(value / ref, 0.0), 1.0)


def score_candidates(cands: list[Candidate], prefs: Preferences) -> list[ScoredParking]:
    """TEMP: 가격·운전시간·도보거리를 '상한 대비 비율'로 감점해 가중합한다.

    기준값은 사용자가 정한 상한이고, 정하지 않았으면 rules.REF_* 를 쓴다.
    후보군 안의 상대 비교가 아니라서 후보가 1~2개여도 점수가 안정적이다.
    위험도는 아직 점수에 반영하지 않는다.
    """
    ref_fee = float(prefs.max_fee_per_hour or rules.REF_FEE)
    ref_drive = float(prefs.max_drive_min or rules.REF_DRIVE)
    ref_walk = float(prefs.max_walk_m or rules.REF_WALK)
    total_w = rules.W_FEE + rules.W_DRIVE + rules.W_WALK

    scored: list[ScoredParking] = []
    for c in cands:
        penalty = (
            rules.W_FEE * _penalty(c.lot.fee_per_hour, ref_fee)
            + rules.W_DRIVE * _penalty(c.route.drive_min, ref_drive)
            + rules.W_WALK * _penalty(float(c.route.walk_m), ref_walk)
        )
        scored.append(
            ScoredParking(
                parking_id=c.lot.parking_id,
                name=c.lot.name,
                score=round(1 - penalty / total_w, 3),
                fee_per_hour=c.lot.fee_per_hour,
                drive_min=c.route.drive_min,
                walk_m=c.route.walk_m,
                risk_level=c.risk.level,
                route_source=c.route.source,
            )
        )
    scored.sort(key=lambda x: (-x.score, x.walk_m or 0))
    return scored
