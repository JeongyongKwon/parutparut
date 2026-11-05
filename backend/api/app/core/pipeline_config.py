"""파이프라인 상수. 값만 바꾸면 동작이 바뀌도록 한곳에 모은다."""

INITIAL_RADIUS_M = 600   # 첫 탐색 반경
RADIUS_STEP_M = 200      # 후보가 부족할 때 늘리는 단위
MAX_RADIUS_M = 2000      # 탐색 상한
TARGET_SAFE = 5          # 위험 필터까지 통과한 후보 목표 개수

# 카카오 장소 검색은 결과가 최대 45개까지만 나온다.
KAKAO_RESULT_CAP = 45

# 시간당 요금 정보가 DB에 비어 있는 주차장: "keep"(통과+경고) 또는 "exclude"(제외)
MISSING_FEE_POLICY = "keep"

# 위험 등급이 'unknown'(미확인)인 주차장: "keep_with_warning" 또는 "exclude"
UNKNOWN_RISK_POLICY = "keep_with_warning"
