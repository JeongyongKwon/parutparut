# 팀원 전달 메시지

연결 작업 반영했습니다. backend/api 위치는 그대로입니다.

1. DB_demo.db와 기준 CSV는 연무대(2번)를 제거한 21곳입니다. 나머지 내부 ID는 유지했고 선경도서관의 두 카카오 ID는 parking_id=5로 연결합니다. kakao_ids는 문자열 JSON 배열입니다.
2. backend/score_candidates.py 전체 파일을 전달합니다. 동기 함수이며 시그니처는 `score_candidates(candidates, weather_by_grid, *, current, destination, limits=None, db=None)`입니다. database.py/evaluate_risk.py/validation.py/config.py도 필요합니다. DB는 함수에서 열고 닫으며 db 경로를 생략하면 config.DB를 씁니다.
3. Python weather_by_grid는 {(nx, ny): weather} 딕셔너리입니다. JSON 배열 [{nx, ny, weather}]은 API 어댑터에서 한 번 변환합니다. 기존 BE_WEATHER_FORMAT 설정은 더 이상 형태 선택에 사용하지 않습니다.
4. 예보는 조회 시각 다음 정시부터 향후 6칸이며 누락된 시간의 위치에 None을 넣습니다. 현재 또는 예보 일부 누락이면 weather_unavailable로 위험평가를 생략하고 점수는 계산합니다. missing_kind=partial/all을 구분합니다. BE에는 기상청 키가 필요 없습니다.
5. 새 BE 모드는 600m 시작, 200m 확대, 최대 2km입니다. 가격 조건을 통과한 신규 시설 최대 10곳씩 평가하고 누적 적격 3곳이면 종료합니다. 중립 5곳 이상이면 위험 후보를 전부 제외합니다. 부족하면 현재 반경의 미처리 후보부터 쓰고 소진 후 확대합니다.
6. 최대 5개를 반환하므로 화면에는 3개 먼저 보여주면 됩니다. 3~4개도 정상 탐색 종료지만 status는 insufficient입니다. 추가 탐색 여부는 needs_more_candidates를 확인하세요. 함수는 3개 미만일 때 true, API 최종 결과는 탐색 종료 시 false이며 termination_reason을 제공합니다. 재호출은 누적 후보 전체로 해야 합니다.
7. 위험 후보도 최종 추천에 들어갈 수 있고 risk.grade=dangerous, warning, 침수심·시나리오·결정 시간을 함께 제공합니다. 기상 누락은 중립이 아닙니다.
8. 경로 실패는 기존 직선거리 기반 추정을 유지합니다. 실제/추정 혼합을 구분하도록 route_source와 driving_source/walking_source를 추천 항목에 추가했습니다. USE_MOCK_ROUTES=true면 처음부터 추정이므로 실제 경로 테스트 때 설정을 확인해 주세요. 설정값은 이번에 변경하지 않았습니다.
9. 목록·상세 조회 repo는 새 parking 단일 테이블에 맞췄습니다. kakao_ids와 시나리오별 침수심을 반환합니다. 기존 kakao_id는 호환용 대표 ID, flood_records는 저장 컬럼에서 만든 도시침수 시나리오 목록입니다. 별도 flood_record 테이블은 읽지 않습니다.
10. 제외 집계는 고유 카카오 ID당 최종 사유 하나로 통일했습니다. API 사전 필터와 마지막 BE 평가 결과를 합산하고, reason_code도 제공합니다. 빈 결과도 count=0/requested_count=5/shortfall=5/insufficient로 반환합니다.

아래 연결 작업은 요청대로 남겼으니 팀원 쪽에서 처리 부탁드립니다.

- 추천 엔드포인트가 BE 모드여도 get_repo를 먼저 호출하므로 기존 샘플 DB 존재 여부에 의존합니다.
- BACKEND_PATH가 비면 기존 임시 추천 로직으로 실행되는 분기가 남아 있습니다.
- 목록·상세의 DB_PATH와 추천의 BE_DB_PATH 또는 config.DB를 같은 DB로 맞춰야 합니다. 새 repo는 구형 sample.db 스키마와 호환되지 않습니다.
- 운영 환경의 경로·키·mock 설정은 변경하지 않았습니다.
- 장안동은 거리 기반 매칭이므로 원 카카오 장소명·주소·좌표로 동일 시설인지 확인 부탁드립니다.

API 기본 설정은 .env를 읽으므로 이번 테스트는 설정 모듈과 공급처를 모의로 대체했습니다. 실제 API·HTTP 서버·스레드 동작 검증은 별도입니다. 상세 실행 방법과 입력 예제는 backend/README.md 첫머리부터 확인해 주세요.
