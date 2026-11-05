"""전달된 전체 후보 집합의 중립 수를 확인한 뒤 상위 5개를 반환한다."""
from collections import Counter
from database import find_parking
from evaluate_risk import evaluate_risk
from validation import location, number, validate_weather


def calculate_score(fee_per_hour, walking_distance_m, driving_time_min):
    """원/60분, 도보 m, 운전 분 → 추천점수. 홍수 등급은 가감하지 않는다."""
    for name, value in locals().copy().items():
        number(value, name)
    return 100 / 63.9 * (44.7 / (1 + fee_per_hour / 3000) + 11.6 / (1 + walking_distance_m / 400) + 7.6 / (1 + driving_time_min / 20))


def ranking_key(row):
    return (-row["score"], row["fee_per_hour"], row["walking_distance_m"], row["driving_time_min"], row["parking_id"])


def score_candidates(candidates, weather_by_grid, *, current, destination, limits=None, db=None):
    """후보 경로(분/m), 격자 기상, 현재/목적지 WGS84, 선택 상한 → 추천/제외 dict.

    요금은 DB 원 값을 쓴다. 동일 ID의 경로가 다르면 전체 요청 ValueError.
    """
    location(current)
    location(destination)
    limits = {} if limits is None else limits
    allowed = {"fee_per_hour", "driving_time_min", "walking_distance_m"}
    if not isinstance(limits, dict) or set(limits) - allowed:
        raise ValueError("지원하지 않는 상한 필드")
    for key, value in limits.items():
        number(value, key, optional=True)
    if not isinstance(weather_by_grid, dict):
        raise ValueError("weather_by_grid는 (nx,ny) 키 dict")
    for grid, weather in weather_by_grid.items():
        if not isinstance(grid, tuple) or len(grid) != 2 or any(type(v) is not int or v <= 0 for v in grid):
            raise ValueError("격자 키는 양수 정수 (nx,ny)")
        validate_weather(weather)
    unique = {}
    duplicates = 0
    for candidate in candidates:
        if not isinstance(candidate, dict) or not isinstance(candidate.get("kakao_id"), str) or not candidate["kakao_id"].strip():
            raise ValueError("후보 kakao_id 문자열 필요")
        normalized = {key: candidate.get(key) for key in ("kakao_id", "driving_time_min", "walking_distance_m")}
        for key in ("driving_time_min", "walking_distance_m"):
            number(normalized[key], key, optional=True)
        place_id = normalized["kakao_id"]
        if place_id in unique:
            if normalized != unique[place_id]:
                raise ValueError(f"동일 kakao_id의 경로값 충돌: {place_id}")
            duplicates += 1
        unique[place_id] = normalized
    parking_by_id = find_parking(unique, db)
    counts, excluded, eligible = Counter(), [], []

    def reject(place_id, reason, risk=None):
        counts[reason] += 1
        excluded.append(dict(kakao_id=place_id, reason=reason, risk=risk))

    for place_id, candidate in unique.items():
        parking = parking_by_id.get(place_id)
        if parking is None:
            reject(place_id, "db_unregistered")
            continue
        values = dict(fee_per_hour=parking["fee_per_hour"], driving_time_min=candidate["driving_time_min"], walking_distance_m=candidate["walking_distance_m"])
        missing = next((key for key, value in values.items() if value is None), None)
        if missing:
            reject(place_id, missing + "_missing")
            continue
        violated = next((key for key, value in values.items() if limits.get(key) is not None and value > limits[key]), None)
        if violated:
            reject(place_id, violated + "_limit")
            continue
        risk = evaluate_risk(parking, weather_by_grid.get((parking["kma_nx"], parking["kma_ny"])))
        if risk["status"] == "flood_data_unavailable" or risk["grade"] == "very_dangerous":
            reject(place_id, "flood_data_unavailable" if risk["status"] == "flood_data_unavailable" else "very_dangerous", risk)
            continue
        eligible.append(dict(parking_id=parking["parking_id"], kakao_id=place_id, kakao_ids=parking['kakao_ids'], name=parking["name"],
                             **values, risk=risk, warning=risk["message"] if risk["grade"] != "neutral" else None))
    # 한 시설의 서로 다른 입구 경로는 섞지 않는다. 통과한 실제 입력 경로 쌍 중
    # 점수가 높은 한 쌍만 선택한다. 완전 동률은 카카오 ID 문자열 순이다.
    grouped = {}
    for row in eligible:
        row['score'] = calculate_score(row['fee_per_hour'], row['walking_distance_m'], row['driving_time_min'])
        grouped.setdefault(row['parking_id'], []).append(row)
    eligible = []
    for variants in grouped.values():
        variants.sort(key=lambda row: (*ranking_key(row), row['kakao_id']))
        eligible.append(variants[0])
        for duplicate in variants[1:]:
            reject(duplicate['kakao_id'], 'same_parking_alias')
    # 모든 적격 후보를 보고 중립 수를 결정한다. 상위 5개를 먼저 고르면 정책이 달라진다.
    neutral_count = sum(row["risk"]["grade"] == "neutral" for row in eligible)
    ranked = []
    for row in eligible:
        if neutral_count >= 5 and row["risk"]["grade"] == "dangerous":
            reject(row["kakao_id"], "dangerous_neutral_threshold", row["risk"])
            continue
        row["score"] = calculate_score(row["fee_per_hour"], row["walking_distance_m"], row["driving_time_min"])
        ranked.append(row)
    ranked.sort(key=ranking_key)
    selected = ranked[:5]
    return dict(status="ok" if len(selected) == 5 else "insufficient", recommendations=selected,
                needs_more_candidates=len(selected)<3, count=len(selected), requested_count=5, shortfall=5-len(selected), neutral_count=neutral_count,
                eligible_count=len(ranked), excluded_counts=dict(counts), excluded=excluded,
                duplicate_count=duplicates, not_selected_count=max(0, len(ranked)-5),
                shortfall_reasons=[] if len(selected) == 5 else sorted(counts) + ["eligible_candidates_insufficient"],
                current=dict(current), destination=dict(destination),
                selection_scope="전달된 전체 후보 집합 기준; 주변 전체 검색 여부는 FastAPI가 관리")
