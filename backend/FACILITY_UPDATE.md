# 변경 적용 안내

현재 backend 폴더에 상대 경로를 유지하여 덮어쓰는 변경 묶음입니다. 전체 저장소가 아닙니다. DB_demo.db는 34곳 재조사 결과가 반영된 파일입니다. 원본은 backend/backups/facility_review_20261113_192455에 보존했습니다.

추천 로직은 v2 그대로이며 migrate_v4는 스키마 이관 이름입니다. near_river·기상 처리·좌표·카카오 ID·요금·지도값을 보존했습니다.

2026-11-13 검증: 핵심 테스트22개 통과, API Parking 모델34행 검증, Python 문법 컴파일 통과, CSV/DB 및 근거 일치 확인. API 통합과 공간 변환 테스트 모듈은 각각 httpx·pyproj 미설치로 실행 불가했습니다. 실제 서버 연동은 미검증입니다.

roof_type은 응답에서 제거되므로 이를 읽는 외부 클라이언트는 facility_type으로 수정해야 합니다. capacity 미확인은 숫자 계약을 유지하여 null이며 화면 표기는 unknown입니다.
