"""프로젝트 임시 강우 기준. 공식 확률강우량/검증된 안전 모델이 아니다."""
from validation import number, validate_weather

YEARS = (30, 50, 80, 100, 500)
HOURLY_THRESHOLDS = (60, 75, 90, 105, 120)
CUMULATIVE_THRESHOLDS = (240, 260, 280, 310, 340)
WEATHER_MESSAGE = "기상 자료 확보에 실패했습니다. 홍수 위험도 확인은 생략합니다"


def select_scenario(rainfall, cumulative=False):
    """mm 값에서 하한 이상인 가장 높은 재현기간을 선택한다. 기준 미만은 None."""
    number(rainfall, "rainfall")
    thresholds = CUMULATIVE_THRESHOLDS if cumulative else HOURLY_THRESHOLDS
    return next((year for lower, year in reversed(list(zip(thresholds, YEARS))) if rainfall >= lower), None)


def evaluate_risk(parking, weather):
    """주차장 침수심(m), 현재/6시간 기상(mm) → 등급·최대 침수심·시간별 판정 dict.

    기상 결측은 평가 생략, 필요한 DB 침수심 결측은 별도 평가 불가다.
    """
    validate_weather(weather)  # 결측과 잘못된 숫자가 섞여도 입력 오류를 숨기지 않는다.
    metadata = {key: (weather or {}).get(key) for key in ("degraded", "source")}
    result = dict(status="evaluated", grade=None, depth_m=None, scenario_years=None,
                  decisive_hour=None, reason=None, message=None, timeline=[], weather_metadata=metadata)
    forecast = (weather or {}).get("forecast_mm_h")
    if weather is None or weather.get("current_mm_h") is None or forecast is None or any(value is None for value in forecast):
        values = [(weather or {}).get("current_mm_h"), *(forecast or [None]*6)]
        result["weather_metadata"]["degraded"] = True
        result["missing_kind"] = "all" if all(v is None for v in values) else "partial"
        result.update(status="weather_unavailable", reason="weather_missing", message=WEATHER_MESSAGE)
        return result
    cumulative = 0
    for hour, hourly in enumerate([weather["current_mm_h"], *forecast]):
        # 현재 강수량은 미래 6개 구간의 누적에 포함하지 않는다.
        if hour:
            cumulative += hourly
            number(cumulative, "forecast cumulative")
        hourly_year = select_scenario(hourly)
        cumulative_year = select_scenario(cumulative, cumulative=True) if hour else None
        selected = max(hourly_year or 0, cumulative_year or 0) or None
        depth = parking.get(f"flood_depth_{selected}y_m") if selected else None
        if selected:
            number(depth, "flood_depth_m", optional=True)
        result["timeline"].append(dict(hour=hour, hourly_mm=hourly, cumulative_mm=cumulative if hour else None,
            hourly_scenario=hourly_year, cumulative_scenario=cumulative_year, scenario_years=selected,
            depth_m=depth, reason="below_threshold" if selected is None else "flood_depth_missing" if depth is None else "scenario_depth"))
    if any(row["reason"] == "flood_depth_missing" for row in result["timeline"]):
        result.update(status="flood_data_unavailable", reason="selected_depth_missing", message="선택된 시나리오의 침수심 자료가 없습니다")
        return result
    # 침수심의 단조성을 가정하지 않는다. 동률이면 실제 시나리오 근거, 이른 시각을 우선한다.
    decisive = max(result["timeline"], key=lambda row: (row["depth_m"] or 0, row["scenario_years"] is not None, -row["hour"]))
    depth = decisive["depth_m"]
    grade = "neutral" if depth is None or depth == 0 else "very_dangerous" if depth >= .5 else "dangerous"
    result.update(grade=grade, depth_m=depth, scenario_years=decisive["scenario_years"],
                  decisive_hour=decisive["hour"], reason=decisive["reason"],
                  message={"neutral": "중립", "dangerous": "위험", "very_dangerous": "매우 위험"}[grade])
    return result
