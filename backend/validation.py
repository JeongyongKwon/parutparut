"""외부 dict 입력 경계. HTTP와 무관하며 잘못된 값은 ValueError로 알린다."""
from math import isfinite


def number(value, name, optional=False):
    if value is None and optional:
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value) or value < 0:
        raise ValueError(f"{name}: 유한한 0 이상 숫자가 필요합니다")


def location(value):
    if not isinstance(value, dict):
        raise ValueError("위치는 lon/lat dict여야 합니다")
    for key, bound in (("lon", 180), ("lat", 90)):
        coordinate = value.get(key)
        if isinstance(coordinate, bool) or not isinstance(coordinate, (int, float)) or not isfinite(coordinate) or abs(coordinate) > bound:
            raise ValueError(f"WGS84 {key} 범위 오류")


def validate_weather(weather):
    """현재 mm/h 및 미래 1시간 구간 3개를 검증한다. 기존 6개 입력도 허용한다."""
    if weather is None:
        return
    if not isinstance(weather, dict):
        raise ValueError("기상은 dict 또는 None")
    number(weather.get("current_mm_h"), "current_mm_h", optional=True)
    forecast = weather.get("forecast_mm_h")
    if forecast is not None:
        if not isinstance(forecast, (list, tuple)) or len(forecast) not in (3, 6):
            raise ValueError("forecast_mm_h는 3개 또는 기존 6개 시간순 값이거나 None이어야 합니다")
        for value in forecast:
            number(value, "forecast_mm_h", optional=True)
    if "degraded" in weather and not isinstance(weather["degraded"], bool):
        raise ValueError("degraded는 bool")


def parse_request(payload):
    """JSON 예제의 weather_by_grid 목록을 내부 (nx,ny) 키 dict로 변환한다."""
    if not isinstance(payload, dict):
        raise ValueError("요청은 dict")
    weather = {}
    for entry in payload.get("weather_by_grid", []):
        key = (entry.get("nx"), entry.get("ny"))
        if any(type(value) is not int or value <= 0 for value in key) or key in weather:
            raise ValueError("격자 양수 정수 필요 또는 격자 중복")
        validate_weather(entry.get("weather"))
        weather[key] = entry.get("weather")
    return dict(current=payload["current"], destination=payload["destination"],
                candidates=payload["candidates"], limits=payload.get("limits"), weather_by_grid=weather)
