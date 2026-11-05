"""3단계: DB 정보만으로 거르는 사전 필터 (현재는 시간당 요금 상한)."""
from app.core.pipeline_config import MISSING_FEE_POLICY
from app.schemas import Parking, Preferences


def prefilter(
    lots: list[Parking], prefs: Preferences
) -> tuple[list[Parking], list[tuple[Parking, str]]]:
    """(통과 목록, [(제외된 주차장, 사유)]) 를 반환한다."""
    passed: list[Parking] = []
    dropped: list[tuple[Parking, str]] = []
    cap = prefs.max_fee_per_hour
    for lot in lots:
        if cap is not None:
            if lot.fee_per_hour is None:
                if MISSING_FEE_POLICY == "exclude":
                    dropped.append((lot, "요금 정보가 없어 상한 조건을 확인할 수 없습니다."))
                    continue
            elif lot.fee_per_hour > cap:
                dropped.append(
                    (lot, f"시간당 요금 {lot.fee_per_hour:,}원이 상한 {cap:,}원을 넘습니다.")
                )
                continue
        passed.append(lot)
    return passed, dropped
