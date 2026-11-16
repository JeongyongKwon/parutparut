"""FastAPI 추천 응답(v2) → GPT가 읽기 좋은 간결한 형태로 바꾼다.

판정(추천/제외)은 규칙 기반 API 응답이 기준이고, 여기서는 값을 줄이고 고지 문구만 붙인다.
GPT가 '안전합니다'라고 단정하지 않도록 고정 고지문을 항상 함께 돌려준다. 외부 패키지에 의존하지 않는다.
"""
from collections import Counter
from typing import Any

WARNING_TEXT = {
    "none": "현재 수원 호우특보 없음",
    "advisory": "수원 호우주의보 발효 중",
    "warning": "수원 호우경보 발효 중",
    "unknown": "호우특보 상태를 확인하지 못함",
}

DISCLAIMER = (
    "이 결과는 임시 판정 규칙과 예보를 반영한 참고 정보이며, 주차장의 안전을 보증하지 않습니다. "
    "excluded는 표시된 사유로 제외된 주차장이고, not_evaluated는 자료가 아직 없어 평가하지 못한 주차장입니다 "
    "(위험하다는 뜻이 아닙니다). 실제 호우 시에는 기상청 특보와 현장 안내를 우선하세요."
)

# 위험하다는 판정이 아니라, 자료가 없어 평가하지 못했거나 확인 불가로 제외한 경우
NOT_EVALUATED_CODES = {
    "db_unregistered", "flood_data_unavailable", "near_river_unavailable",
    "warning_unavailable", "weather_unavailable", "flood_map_unavailable",
}

# 같은 주차장의 다른 입구(별칭)는 이미 추천 목록에 한 곳이 있으므로 '제외된 주차장'으로 알리지 않는다.
# (알리면 GPT가 추천 1순위 주차장을 '제외됐다'고 말할 수 있다.) 건수는 excluded_counts에 그대로 남는다.
HIDDEN_FROM_EXCLUDED = {"same_parking_alias"}


def _recommendation(r: dict[str, Any]) -> dict[str, Any]:
    risk = r.get("risk") or {}
    return {
        "rank": r.get("rank"),
        "parking_id": r.get("parking_id"),
        "name": r.get("name"),
        "fee_per_hour_won": r.get("fee_per_hour"),
        "driving_time_min": r.get("driving_time_min"),
        "walking_distance_m": r.get("walking_distance_m"),
        "risk_grade": risk.get("grade") or risk.get("status"),
        "caution": (r.get("warning") or risk.get("message")) if (risk.get("grade") not in (None, "neutral")) else None,
        "lat": r.get("lat"),
        "lng": r.get("lng"),
        "route_is_estimate": r.get("route_source") == "estimate",
    }


def _excluded(e: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": e.get("name"),
        "reason": e.get("reason"),
        "reason_code": e.get("reason_code"),
        "lat": e.get("lat"),
        "lng": e.get("lng"),
    }


def shape_response(resp: dict[str, Any]) -> dict[str, Any]:
    meta = resp.get("meta") or {}
    level = meta.get("warning_level") or "unknown"
    all_ex = resp.get("excluded", [])
    excluded = [e for e in all_ex
                if e.get("reason_code") not in NOT_EVALUATED_CODES and e.get("reason_code") not in HIDDEN_FROM_EXCLUDED]
    not_eval = [e for e in all_ex if e.get("reason_code") in NOT_EVALUATED_CODES]
    return {
        "status": resp.get("status"),
        "count": resp.get("count"),
        "requested_count": resp.get("requested_count"),
        "recommendations": [_recommendation(r) for r in resp.get("recommendations", [])],
        "excluded": [_excluded(e) for e in excluded],
        "not_evaluated": {"count": len(not_eval), "names": [e.get("name") for e in not_eval],
                          "reasons": dict(Counter(e.get("reason_code") for e in not_eval)),
                          "note": "침수·특보·기상 자료가 없어 평가하지 못했거나 확인 불가로 제외한 주차장(위험 판정 아님)"},
        "excluded_counts": resp.get("excluded_counts", {}),
        "rain_warning": {"level": level, "text": WARNING_TEXT.get(level, WARNING_TEXT["unknown"])},
        "notes": list(meta.get("assumptions", [])) + list(meta.get("warnings", [])),
        "disclaimer": DISCLAIMER,
    }
