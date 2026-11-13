# 팀원 전달: backend v2 (2026-11-12)

> 최신 테스트 목록은 [README.md](README.md)의 DB_demo 요약을 확인하세요. 목록·상세와 추천은 기본으로 같은 DB_demo를 조회합니다. 아래 34행 기록은 이전 이력입니다.

새 DB·위험 필터·예제·API 모델을 반영했습니다. 정확한 계약과 실행법은 README 첫머리를 확인해 주세요.

- DB_demo는 팔달구 기존21곳+권선구 공개목록13곳=34곳입니다. 기존 ID/별칭 보존, 신규 ID23~35. 권선구 대표 좌표·격자는 확보했고 지도 포함값을 반영했습니다. kakao_ids=[] 및 요금 NULL은 남아 있어 실제 검색 연결에는 추가 조사가 필요합니다. 목표 추가21곳보다8곳 부족합니다.
- near_river(0/1/NULL), facility_type, urban_flood_{30,50,80,100,500}y, local_river_flood_{50,80,100,200,500}y, national_river_flood_{100,200,500}y를 추가했습니다. roof_type은 제거했고 기존 데모 침수심 5컬럼은 제거했습니다. 예: urban_flood_30y=1은 포함,0은 확인된 비포함,NULL은 미확인입니다. 지도 포함값은 제공 원자료 공간판정(팔달구 국가하천은 사용자 지정 0)이며 near_river는 수동 확인6곳 외에는 NULL로 변경했습니다. v2_field_evidence.json에 근거를 기록했습니다.
- 전체 score_candidates.py와 database/evaluate_risk/validation/config/risk_rules를 함께 사용해 주세요. 동기 함수 시그니처는 기존과 같습니다. db 인자는 파일 경로이며 생략하면 config.DB, 연결은 함수가 관리합니다.
- Python weather_by_grid는 {(nx,ny): weather}, JSON은 배열입니다. 현재+6칸 입력 중 현재/미래첫3칸만 사용하고 현재는 미래누적에 더하지 않습니다. 4~6칸 누락은 제외 사유가 아닙니다.
- 시간당 하한60/75/90/105/120/135, 미래3시간누적 하한240/260/280/310/340/370을 각각30/50/80/100/200/500년에 대응합니다. 사용자 승인 임시 기준입니다.
- 200년 강우는 도시100년+하천200년 지도입니다. 선택된 지도 중 하나라도 포함이면 제외하며 위험 후보 재포함은 없습니다. 필요한 기상/지도 누락도 제외합니다.
- weather에 warning_level(none/advisory/warning/unknown), warning_metadata(적용구역/발효/유효시각)를 전달해 주세요. 해당 주차장에 유효한 특보인지 API가 확인해야 합니다. 하천변+주의보/경보는 우선 제외, 하천변+특보누락도 제외입니다. 실제 특보 수집은 팀원 TODO이며 기본 unknown입니다. BE에는 API키가 필요 없습니다.
- 닫힌 강수범위는 평균입니다. `1mm 미만`은 계산용 대표값 0.5를 사용하고 `raw_values`에 원문을 보존합니다. 그 밖의 단측범위와 누락·해석 불가능한 값은 None입니다.
- excluded는 parking_id(null 가능), kakao_id, reason_code, reason_codes, risk를 반환합니다. 우선 제외 이후 미평가 단계는 risk.skipped입니다. 집계는 카카오 ID당 대표사유 하나로 중복하지 않습니다.
- 새 사유: urban_flood_map/local_river_flood_map/national_river_flood_map/river_adjacent_warning/near_river_unavailable/warning_unavailable/weather_unavailable/flood_map_unavailable.
- 신규10곳 묶음, 누적적격3곳 종료, 최대5곳 반환 및 화면3곳 표시 방식은 유지합니다. 경로추정과 출처 표시도 유지합니다. 목록/상세는 새 컬럼을 반환합니다.

남긴 작업: get_repo 샘플DB 의존성, BACKEND_PATH 미설정 시 임시 분기, 기존 임시 로직 제거, 운영DB 경로·mock 설정, 실제 특보 조회. 목록·상세 DB_PATH와 추천 BE_DB_PATH/config.DB를 같은 새DB로 연결해야 합니다. 이번에 실제 설정은 수정하지 않았습니다.

migrate_v2.py는 기본 DB_demo만 백업 후 추가컬럼 이관합니다. DB_real은 변경하지 않았습니다. 사용자가 제공한 23개 지도 세트로 34곳 전체의 지도 포함 필드 442개를 채웠습니다. spatial_input.map_membership은 좌표계 변환·경계포함·분석범위 밖 미확인을 지원하고 모의 도형으로 검증했습니다.

최신 검증(2026-11-13): 오프라인33개 통과, DB/두 CSV 일치·반복 입력·좌표/지도 근거 검증 완료. 실제 API/서버·특보 조회는 검증하지 않았습니다. .env와 실제키를 읽지 않았습니다.
# 2026-11-13 로컬 지도 반영 추가 안내

- 원본 지도 23개 시나리오로 좌표가 있는 주차장의 지도 포함 필드를 갱신합니다. 근거는 `data/map_manifest.json`, `data/v2_field_evidence.json`입니다.
- 팔달구 국가하천은 사용자 지정 비침수 가정으로 0입니다. 실제 지도 공간 판정과 구분해 기록합니다.
- 권선구 23~35번의 대표 좌표·격자와 지도 포함값을 모두 반영했습니다. 24번은 동일 주소 건물·대지 대표점입니다. 출처와 포함 지도 목록은 `data/FLOOD_MATCH_REPORT.md`에서 확인하세요. 지도 필드 NULL은 0개입니다.
- 원본 SEG_CODE와 잠정 침수심 구간은 근거 JSON에 있습니다. 기존 숫자형 침수심 컬럼과 상세 응답의 수심 요약은 제거했습니다. 빈도별 포함값을 사용하세요.
- `near_river`는 지도 수동 확인6곳(0: 1·3·4·5·6번, 1: 29번), 나머지28곳 NULL입니다. 지도 포함 여부에서 하천 인접을 추정하지 않았습니다. NULL은 추천에서 제외됩니다.
- 원본/압축 해제 자료 및 DB 백업은 Git 제외 대상입니다. DB_real은 수정하지 않습니다.


## 최신 전달 사항: 수심 컬럼 제거·시설 확인

- 카카오 ID 및 첫60분 요금은 팀원 입력 대상입니다. 최신 demo_parking.csv 헤더를 그대로 사용하세요.
- migrate_v3.py 또는 cli.py seed-demo로 수심 컬럼 제거 이관이 가능합니다. 기본 DB_demo만 수정하며 백업합니다. DB_real 자동 이관은 하지 않습니다.
- 상세 응답의 flood_records, flood_record_count, max_flood_depth_m 및 flood_depth_*_m은 제거했습니다. urban/local_river/national_river_flood_*y 필드가 새 계약입니다. 구형 임시 추천의 get_flood_records는 빈 목록만 반환하며 데모 수심을 만들지 않습니다.
- 시설 유형은 2026-11-13 재조사로 갱신했습니다. 지하:6·7·8·22·28·30·31·32번, 야외:3번, 나머지 unknown. 출처는 data/FACILITY_REVIEW.md를 참고하세요.
- 각 시간대에서 선택된 지도 모두를 OR 평가합니다. risk.map_evaluations가 검사 목록이고 risk.maps는 최고 빈도 요약입니다.
- 강수량 기준표는 사용자 확정대로 그대로 유지합니다. 기존 샘플DB 의존성/임시 추천 분기와 실제 특보 연결은 여전히 팀원 작업입니다.

최종 실행 확인: 현재 DB에서 v2 예제8개 실행, 생성기는 임시 폴더에서 현재 CSV로 실행(원본 보존), CSV 재입력 및 v3 이관 재실행 시 중복/컬럼 복원 없음. 좌표·격자·카카오 ID·요금·442개 지도 포함값은 이관 전 백업과 대조해 보존을 확인했습니다. 가격 상한3400원 정상 예제는 5개 반환, 기상 누락 예제는 0개 반환했습니다. 하천특보/침수 제외는 제어된 테스트 데이터로 별도 검증했습니다.

## 2026-11-13 capacity·시설 유형 최종 반영

- 34곳 전수 재조사: capacity 확인24/unknown10, 시설 유형 확인9/unknown25. 실측이 아닌 출처가 있는 공개자료입니다.
- capacity 미확인은 DB NULL / API null / CSV 빈칸이며 표시할 때 unknown입니다. importer는 문자열 unknown도 허용합니다.
- facility_type은 underground(지하), parking_building(지상건물), outdoor_open(야외), outdoor_covered(지붕이 있는 야외), unknown만 허용합니다. roof_type은 DB·CSV·API에서 제거했습니다.
- 지하 혼합시설은 지하, 야외+건물은 야외로 통합합니다. 출처 미확인/시설 식별 불확실은 unknown입니다. 전체 수용 대수와 특정 층의 대수를 혼동하지 않습니다.
- data/FACILITY_REVIEW.md와 facility_capacity_review.json에 전수 결과·출처·상충 자료를 기록했습니다.
- 현재 CSV와 DB를 함께 사용하세요. 기존 DB는 python migrate_v4.py 후 python cli.py seed-demo로 적용할 수 있습니다. 추천 로직 자체 버전은 v2입니다. v4는 DB 이관 파일명입니다.
- 기존 API 클라이언트가 roof_type을 읽는다면 facility_type으로 수정해야 합니다.
