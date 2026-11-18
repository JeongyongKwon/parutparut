"""파이프라인 상수. 값만 바꾸면 동작이 바뀌도록 한곳에 모은다."""

INITIAL_RADIUS_M = 600   # 첫 탐색 반경
RADIUS_STEP_M = 200      # 후보가 부족할 때 늘리는 단위
MAX_RADIUS_M = 2000      # 탐색 상한

# 카카오 장소 검색은 결과가 최대 45개까지만 나온다.
KAKAO_RESULT_CAP = 45
