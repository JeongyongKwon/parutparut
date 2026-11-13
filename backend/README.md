# 주차 추천 backend

## 최종 테스트용 DB_demo (2026-11-14)

- **80곳**을 반영했습니다. 팔달구 36, 권선구 14, 영통구 30곳입니다. 공개 요율 71곳, 임의 요금 9곳, 하천 인접 조사 불충분으로 0을 입력한 곳 75곳입니다.

- DB 입력 원본은 [demo_parking.csv](data/demo_parking.csv)입니다. 앱의 목록·상세와 추천은 기본적으로 같은 DB_demo를 읽습니다. `python cli.py seed-demo`는 CSV의 목록을 한 트랜잭션으로 동기화합니다. `import-csv`의 일반 입력은 기존대로 upsert입니다.
- 이름·주소·카카오 ID는 카카오맵의 주차 시설과 대조했습니다. 대표점은 장소 ID가 들어간 카카오 길찾기 링크의 WCONGNAMUL 좌표를 WGS84로 변환한 값이며, 기상청 격자는 그 좌표에서 계산합니다. 수용 대수와 시설 유형은 확인값 또는 `NULL`·`unknown`입니다.
- `fee_per_hour`에는 공개 유료 구간을 시간당으로 환산한 값과 테스트용 임의 요금이 섞여 있습니다. 최초 무료 시간과 기본요금은 시간당 값에서 분리했습니다. `near_river`에는 기존 확인값과 미확인 기본값 `0`이 섞여 있습니다. 미확인 기본값은 하천변 호우특보 필터를 작동시키지 않습니다.
- 도시침수·지방하천 및 권선구 국가하천 컬럼은 대표점을 33종의 SHP와 대조했습니다. 팔달구·영통구 국가하천 100·200·500년은 사용자 지정 가정 `0`입니다. 지도 포함 여부는 대표점 기준입니다.
- CSV 결측은 `NULL`로 표시합니다. 강수량 `1mm 미만`은 계산용 `0.5`를 미래 3시간에 그대로 더하고 `raw_values`에 원문을 남깁니다. 나머지 단측 범위와 해석 불가 값은 `None`입니다.
- 후보별 카카오 링크·요금 근거·별도 이용 조건·제외 사유는 [FINAL_DB_REVIEW.md](data/FINAL_DB_REVIEW.md), 필드별 근거는 [v2_field_evidence.json](data/v2_field_evidence.json)에 있습니다.

이하의 34행 자료·검증 기록은 이전 이력입니다.

입력: 카카오 후보 ID·경로, 현재/목적지 좌표, 격자별 기상·특보, 선택 상한.
반환: 가격·지도·특보 필터를 통과한 추천점수순 최대 5곳과 제외 사유입니다. `score_candidates.py`의 동기 함수를 호출합니다.

최신 변경: 데모 수심 5컬럼 및 상세 응답의 수심 요약을 제거했습니다. 강수량 기준은 그대로 유지합니다. 시설 유형 5곳, 하천 인접 여부 6곳을 확인했고 나머지 하천 인접 28곳은 NULL입니다. **NULL은 현재 정책상 추천 제외**입니다. [시설·하천 검토표](data/FACILITY_REVIEW.md)를 확인하세요.

## 로컬 지도 반영 안내 (2026-11-13)

반영 결과: 34행 유지. 권선구 13곳의 대표 좌표·기상청 격자를 채웠으며, 전체 34곳 × 13필드 = 442개 지도값을 채웠습니다(NULL 0개).
이 중 팔달구 국가하천 63개는 사용자 지정 비침수 가정입니다.
주차장별 좌표 출처와 포함 지도 목록은 [대조 결과](data/FLOOD_MATCH_REPORT.md)를 확인하세요.
이는 주차장 대표점 기준이며 시설 전체의 비침수를 보장하지 않습니다.
검증: 오프라인 테스트 33개 통과, SQLite integrity_check=ok, DB/CSV 일치 및 반복 입력 검증 완료.
원본 이미지와 SEG_CODE의 공식 대응 검증은 완료하지 않았습니다. 지도 포함 판정은 코드별 수심 대응과 독립적입니다.

`지도/`의 원본 ZIP은 보존하며 Git에서 제외합니다. 압축 해제본은 `data/private/flood_maps/extracted/`에 있습니다.
`import_flood_maps.py`는 이 SHP 세트를 읽어 대표 좌표(WGS84)를 지도 CRS로 변환한 뒤 포함 여부를 DB_demo에 반영합니다.
경계는 포함(1), 도형 밖은 사용자 확인에 따른 해당 구 전체 분석 범위 가정으로 0입니다.
팔달구 국가하천은 사용자가 지정한 비침수 가정으로 0이며 GIS 검증값과 근거를 구분합니다.
좌표가 없는 주차장은 판정할 수 없으므로 지도 필드를 NULL로 둡니다. 예전 임의 포함값을 실제 판정값으로 남기지 않습니다.

`data/map_manifest.json`은 파일 해시·좌표계·처리 방식·미판정 ID를,
`data/v2_field_evidence.json`은 주차장별 포함값·원본 SEG_CODE·침수심 구간과 신규 좌표·격자의 출처를 보존합니다.
N330~N334의 구간 대응은 사용자가 전달한 잠정 대응표이며 공식 코드표로 검증된 것은 아닙니다.
구간으로부터 0.25m 등 정확한 수심을 만들어내지 않습니다. 기존 `flood_depth_*_m` 5컬럼은 DB·CSV·신규 생성 스키마에서 제거했습니다. 원본 코드·구간 근거 JSON은 보존합니다.
현재 위험 필터는 `urban/local_river/national_river_flood_*y` 포함 필드를 사용합니다.
`near_river`와 시설 유형은 이번 GIS 포함 판정으로 확정하지 않습니다.

재실행(저장소 루트 PowerShell, 기존 GIS 라이브러리 환경 사용):

```powershell
& .\flood_api\.venv\Scripts\python.exe -X utf8 -B backend/import_flood_maps.py
```

실행 전 DB_demo를 `backups/`에 SQLite 백업하고, DB와 두 기존 CSV를 동기화합니다. DB_real은 변경하지 않습니다.
배포 환경에서 이 입력 도구를 사용하려면 pyshp, shapely 2.x, pyproj가 필요합니다. 일반 추천 함수에는 GIS 라이브러리가 필요하지 않습니다.

## 필수 요약: 무엇을 넣고 무엇을 받나요?

`score_candidates(candidates, weather_by_grid, *, current, destination, limits=None, db=None)`는 **동기 Python 함수**입니다. DB에서 요금·지도 포함값을 읽고 필터를 통과한 주차장을 추천점수순 최대 5곳 반환합니다. BE는 외부 API나 키를 사용하지 않습니다.

| 입력 | 형식/단위 |
|---|---|
| candidates | [{kakao_id: 문자열, driving_time_min: 분, walking_distance_m: m}] |
| current / destination | 각각 {lon: 경도, lat: 위도}, WGS84 |
| weather_by_grid | {(nx,ny): {current_mm_h, forecast_mm_h: 6칸, warning_level, warning_metadata, source, degraded}} |
| limits | fee_per_hour 원/시간, driving_time_min 분, walking_distance_m m. 각각 상한, 생략하면 제한 없음 |
| db | 선택 SQLite 경로. 생략하면 config.DB. 함수가 연결을 열고 닫음 |

| 출력 | 의미 |
|---|---|
| recommendations | 최대5곳, score 내림차순. parking_id/kakao_id/kakao_ids/name/가격/경로/risk/warning |
| excluded | parking_id(null 가능), kakao_id, reason_code, reason_codes, risk(판정 근거) |
| status/count/shortfall | 5개면 ok, 미만이면 insufficient / 반환수 / 5-반환수 |
| needs_more_candidates | 함수는 적격3곳 미만일 때 true. API 최종 응답은 탐색 종료 여부 반영 |
| excluded_counts | 카카오 ID별 대표 사유 1개로 집계. 복수 사유를 중복 가산하지 않음 |

**v2 변경:** 기존 침수심 등급·중립5곳 정책 제거. 지도 포함이면 깊이와 무관하게 제외. 하천변 호우특보는 우선 제외. 필요한 기상·지도·하천변 정보 누락도 제외합니다. 현재+미래6시간을 받지만 현재와 미래 첫3시간만 판정에 사용합니다. 통과는 안전 보장이 아니라 이번 규칙의 제외 조건에 해당하지 않는다는 뜻입니다.

backend 폴더에서 `python -B cli.py example --input data/test_3400.json`으로 바로 실행합니다. 실제 API를 부르지 않는 모의 입력 예제입니다.

## 현재 자료 상태 (2026-11-13)

- DB_demo: 기존 팔달구21곳 + 공개 목록의 권선구13곳 = **34곳**. 기존 ID 1,3~22와 별칭 보존, 신규23~35.
- 권선구 이름·주소는 공개 재게시 목록에서 확보했습니다: https://dokdokplace.kr/publicparking/gyeonggi-do/gwonseon-gu/
- 권선구 13곳의 위경도는 공개 위치 자료에서 확보했고 격자는 `api/app/core/geo.py:to_kma_grid`로 계산했습니다. 카카오 ID·일반차량 첫60분 요금은 여전히 []/NULL입니다. 카카오 검색 추천에는 아직 연결되지 않습니다. 약21곳 추가 목표보다8곳 부족합니다. 화물차고지의 일반차량 이용 가능성도 확인해야 합니다.
- 지도 포함값은 제공된 SHP와 대표점 대조 결과입니다. 팔달구 국가하천은 사용자 지정 0입니다. near_river는 지도 수동 검토 6곳(0: 1·3·4·5·6번, 1: 29번), 나머지28곳 NULL입니다. 시설 유형은 10·22·28·31·32번을 확인했고 나머지는 unknown입니다. 기존 팔달구 식별·좌표는 팀원 제공값을 보존했습니다.
- `data/v2_field_evidence.json`: 내부ID·필드별 모의/공개목록/미확인 근거. `data/demo_parking.csv`가 입력 원본입니다.
- 사용자가 `지도/`에 제공한 23개 SHP 세트로 공간분석했습니다. `data/map_manifest.json`에 파일·CRS·해시·처리 방식을 기록합니다. 원본과 압축 해제본은 Git 제외입니다.

## 유지하기로 확정한 강수량 기준과 지도 선택

사용자가 이대로 유지하기로 확정한 프로토타입 값입니다. 공식 확률강우량 표에서 산출한 값은 아닙니다. `risk_rules.py` 한 곳에서 변경합니다.

| 빈도 | 시간당 mm | 미래3시간 누적 mm | 도시 / 지방하천 / 국가하천 |
|---|---|---|---|
| 기준미만 | <60 | <240 | 적용 없음 |
|30|[60,75)|[240,260)|30 / 없음 / 없음|
|50|[75,90)|[260,280)|50 / 50 / 없음|
|80|[90,105)|[280,310)|80 / 80 / 없음|
|100|[105,120)|[310,340)|100 / 100 / 100|
|200|[120,135)|[340,370)|100 / 200 / 200|
|500|135 이상|370 이상|500 / 500 / 500|

현재 실황은 미래 누적에 더하지 않습니다. 각 시점에서 미래 순차 누적 기준과 시간당 기준 중 높은 빈도를 선택하고, 현재~미래3시간의 모든 선택 빈도에 대해 지도 OR 판정을 합니다. 최고 빈도만 검사하지 않습니다. 낮은 빈도에서 포함됐는데 높은 빈도 도형에서는 빠지는 경우도 제외됩니다. 4~6칸은 누락·호우여도 판정에 영향을 주지 않습니다(형식·숫자 검증은 유지). recent_cum_mm/window_h는 사용하지 않습니다.

지도별 해당 빈도 이하의 가장 높은 제공 빈도를 적용합니다. 원래 적용할 지도가 없음은 결측이 아닙니다. 200년 강우의 도시100년 판정이 도시200년 침수범위 전체를 검증했다는 뜻은 아닙니다.

## 우선순위·누락·특보 계약

1. near_river 미확인 → near_river_unavailable
2. 하천변 + advisory/warning → river_adjacent_warning, 강수량 누락이어도 우선 제외
3. 하천변 + 특보unknown/누락 → warning_unavailable
4. 현재/미래첫3칸 중 결측 → weather_unavailable
5. 선택 지도 포함값1 → 지도별 제외. 필요한 값NULL → flood_map_unavailable
6. 나머지는 이번 규칙 통과

특보는 weather 안의 warning_level(none/advisory/warning/unknown), warning_metadata(적용구역/발효/유효시각 등)로 받습니다. **API가 해당 주차장에 유효한 특보인지 판정해서 넘겨야 합니다.** 실제 특보 클라이언트는 미구현이며 기본 unknown입니다. 유효하지 않은 특보를 none으로 자동 바꾸지 않습니다. 비하천변은 특보unknown만으로 제외하지 않습니다.

risk에는 temporary_thresholds, window_h, scenario_years, maps(지도별 실제선택빈도/포함값/checked·missing·not_applicable), timeline, map_evaluations(실제로 검사한 지도 종류·빈도·포함값), skipped, warning_metadata가 들어갑니다. scenario_years/maps는 최고 빈도 요약이며 전체 판정 근거는 map_evaluations를 보세요. 우선 제외 시 후속 검사를 하지 않았음을 skipped에 남깁니다. 기상 누락은 missing_kind=all/partial입니다.

제외 사유: urban_flood_map, local_river_flood_map, national_river_flood_map, river_adjacent_warning, near_river_unavailable, warning_unavailable, weather_unavailable, flood_map_unavailable + 기존 가격·경로·DB미등록·별칭 코드. 지도 평가에서는 도시→지방→국가 순서로 사유를 기록하고 먼저 발견한 것이 대표입니다. 복수 사유는 reason_codes에 보존합니다.

API 기상 문자열은 닫힌 범위 평균(30~50mm→40), 숫자는 그대로, 강수없음은 0으로 처리합니다. `1mm 미만`은 계산용 대표값 0.5를 사용하고 다른 단측 범위는 None입니다. `raw_values`에 원문을 보존하며 예보는 다음 정시부터 6칸에 시간대로 배치합니다.

## DB 필드와 이관

SQLite parking 단일 테이블, 폐기한 수심 5컬럼을 제외한 기본 컬럼 유지. DB_real은 이번 작업에서 건드리지 않았습니다.

- parking_id INTEGER PK, kakao_ids TEXT JSON 문자열배열, name TEXT 필수
- address TEXT, latitude/longitude REAL(WGS84), fee_per_hour/capacity INTEGER, kma_nx/ny INTEGER는 NULL 가능. 좌표/격자는 각각 쌍으로 입력.
- roof_type 제거: 시설 유형은 facility_type 하나만 사용
- facility_type: underground/parking_building/outdoor_open/outdoor_covered/unknown
- near_river INTEGER 0/1/NULL
- urban_flood_{30,50,80,100,500}y
- local_river_flood_{50,80,100,200,500}y
- national_river_flood_{100,200,500}y
- 지도 필드는 INTEGER 0/1/NULL: 분석범위에서 확인한 비포함/포함/확인불가
- 폐기: flood_depth_{30,50,80,100,500}y_m. 목록·상세 응답에서도 이 필드와 flood_records/flood_record_count/max_flood_depth_m을 제거했습니다. 빈도별 포함 필드를 직접 사용하세요.
- facility_type: 지하/지상건물/야외/지붕이 있는 야외/unknown. 혼합은 지하 우선, 야외+건물은 야외. 시설 유형은 현재 v2 점수나 하드필터에 사용하지 않습니다.

`migrate_v4.py` (migrate_v3.py 호환 진입점)는 기존 DB를 백업하고 데모 수심 5컬럼과 roof_type을 제거하며 시설 유형을 5종으로 통합합니다. 남은 행·ID·값과 인덱스를 보존하고 반복 실행은 변경하지 않습니다. 기본 대상은 DB_demo이며 DB_real을 자동 변경하지 않습니다.

`migrate_v2.py`는 지정된 기존 DB를 backups/에 백업 후 부족한 컬럼만 추가합니다. 기본은 DB_demo입니다. 반복하면 변경하지 않습니다. init_db는 신규 스키마 생성, 일반 import_csv는 CSV 전체 검증 후 내부 ID로 upsert합니다. `cli.py seed-demo`는 이관 후 데모 CSV와 DB_demo의 행을 일치시킵니다. 실제DB 이관은 사용자가 별도 경로로 명시해야 합니다.

`spatial_input.map_membership`은 WGS84 대표점을 원자료 CRS로 변환하여 GeoJSON geometry를 검사합니다. 경계는 covers로 포함하며 coverage가 없거나 범위 밖이면 None입니다. 빈 침수도형목록(확인된 비침수)과 자료미확보 None을 구분합니다. coverage는 반드시 실제 분석범위여야 합니다. shapely/pyproj가 필요하며 자동 설치하지 않습니다. 이번엔 모의 도형으로만 검증했습니다.

## 연결 관계와 유지한 추천 흐름

```mermaid
flowchart TD
 A[API: PK6 반경 검색] --> B[database.find_parking: 별칭 연결]
 B --> C[가격 필터 / 시설10곳 묶음]
 C --> D[경로와 격자 기상·특보 주입]
 D --> E[score_candidates]
 E --> F[evaluate_risk: 하천변 우선 → 기상 → 지도OR]
 F --> G[통과 후보 점수순 최대5곳]
 G --> H{적격3곳?}
 H -->|아니오| I[잔여후보 우선 / 200m 확대]
 I --> C
 H -->|예| J[추천·제외사유 반환]
```

600m 시작, 200m 증가, 최대2km. 10곳은 신규 평가묶음 상한이며 총검사량 제한이 아닙니다. 같은 시설 별칭은 중복추천하지 않습니다. 직접 함수에 여러 경로를 전달하면 완전한 경로쌍 중 최고점 하나를 선택합니다. 3~4개는 insufficient지만 추가 탐색 불필요입니다. 전체2km의 최고5곳을 보장하지 않습니다. API는 누적후보로 재평가합니다.

점수는 100/63.9 × [44.7/(1+가격/3000)+11.6/(1+도보m/400)+7.6/(1+운전분/20)]. 동점은 가격/도보/운전/내부ID 오름차순. 홍수는 점수 가감이 아닌 필터입니다. 경로실패 시 도보 직선거리×1.3, 운전 직선거리×1.4÷25km/h+2분 추정 유지. 실제/추정 출처를 반환하며 추정값에도 상한을 적용합니다.

파일: risk_rules.py(기준·컬럼), evaluate_risk.py(필터), score_candidates.py(점수·제외), database.py/schema.sql(저장), migrate_v2.py(추가컬럼 이관), migrate_v3.py(데모 수심 제거), spatial_input.py(공간 입력), validation.py(JSON 경계), generate_demo.py(예제 생성), cli.py(실행). API의 schemas/repo/clients/kma/pipeline/be_pipeline이 새 계약을 연결합니다.

## 실행·예제·검증

PowerShell에서 backend 폴더로 이동한 다음:

```powershell
$python = 'C:\Users\Owner\AppData\Local\Programs\Python\Python313\python.exe'
& $python -B migrate_v2.py
& $python -B migrate_v3.py
& $python -B cli.py seed-demo
& $python -B generate_demo.py
& $python -B cli.py example --input data/test_3400.json
& $python -X utf8 -B cli.py example --input data/v2_200y.json | Out-File data/result_v2.json -Encoding utf8
& $python -B -m unittest discover -s tests -p test_backend.py -v
# 기존 API/GIS 의존성 설치 환경이 있을 때:
& ..\flood_api\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

v2_normal/30y/100y/200y/500y/warning/missing_weather/missing_warning.json은 현재CSV의 실제 확인된 카카오 ID를 사용합니다. JSON weather_by_grid 배열은 validation.parse_request/API 어댑터에서 {(nx,ny): weather} 딕셔너리로 한 번 변환합니다. 모든 예제는 가상 기상·경로이고 외부호출이 없습니다. 권선구는 ID 확인 전 실제 검색후보로 추가하지 않습니다. 특정 지도 누락 예제는 임시DB에서 해당 컬럼을 NULL로 설정하는 테스트로 검증합니다.

제공된 원자료의 대표점 공간판정을 실행했습니다. 실제 API와 현장 좌표 정확성은 미검증입니다. 테스트는 설정모듈을 모의로 대체해 .env를 읽지 않고 기존 설치된 가상환경만 사용합니다. 제한환경 테스트루프는 로컬 소켓과 실제 스레드 실행을 사용하지 않습니다.

## 팀원 TODO와 Git

목록·상세와 추천은 기본으로 DB_demo를 공유합니다. 기존 .env에 BACKEND_PATH가 명시적으로 비어 있다면 BACKEND_PATH=..로 설정하세요. 실제 특보 조회와 운영DB 연결은 별도 작업입니다.

코드/SQL/CSV/모의예제/테스트/데모DB/출처목록만 검토 후 공유합니다. .env·키·가상환경·캐시·DB_real·backups/·data/private/는 제외합니다. 원격 업로드/설치는 하지 않았습니다. 예전 result_*.json은 이전 정책 실행 기록일 수 있으므로 최신 결과는 재실행하세요.

이전 검증 기록(2026-11-12): 오프라인 단위·통합22개 모두 통과, v2 예제8개 실행, DB integrity_check=ok, 전체 Python 구문 검사 통과. 이전34개 중 구형 위험등급 정책 테스트는 v2 정책 테스트로 대체했습니다. 실제 GIS 원자료/특보/외부API 검증은 미실행입니다.

최신 검증(2026-11-13): 오프라인 33개 통과. 수심 제거 이관·재실행·인덱스/행 보존·시간대별 지도 OR·하천 미확인 제외·현재 DB/CSV 일치를 검증했습니다. 외부 API/실제 특보 연결과 현장 검증은 하지 않았습니다.

최종 실행 확인: 현재 DB에서 v2 예제8개 실행, 생성기는 임시 폴더에서 현재 CSV로 실행(원본 보존), CSV 재입력 및 v3 이관 재실행 시 중복/컬럼 복원 없음. 좌표·격자·카카오 ID·요금·442개 지도 포함값은 이관 전 백업과 대조해 보존을 확인했습니다. 가격 상한3400원 정상 예제는 5개 반환, 기상 누락 예제는 0개 반환했습니다. 하천특보/침수 제외는 제어된 테스트 데이터로 별도 검증했습니다.

## 2026-11-13 capacity·시설 유형 최종 반영

- 34곳 전수 재조사: capacity 확인24/unknown10, 시설 유형 확인9/unknown25. 실측이 아닌 출처가 있는 공개자료입니다.
- capacity 미확인은 DB NULL / API null / CSV 빈칸이며 표시할 때 unknown입니다. importer는 문자열 unknown도 허용합니다.
- facility_type은 underground(지하), parking_building(지상건물), outdoor_open(야외), outdoor_covered(지붕이 있는 야외), unknown만 허용합니다. roof_type은 DB·CSV·API에서 제거했습니다.
- 지하 혼합시설은 지하, 야외+건물은 야외로 통합합니다. 출처 미확인/시설 식별 불확실은 unknown입니다. 전체 수용 대수와 특정 층의 대수를 혼동하지 않습니다.
- data/FACILITY_REVIEW.md와 facility_capacity_review.json에 전수 결과·출처·상충 자료를 기록했습니다.
- 현재 CSV와 DB를 함께 사용하세요. 기존 DB는 python migrate_v4.py 후 python cli.py seed-demo로 적용할 수 있습니다. 추천 로직 자체 버전은 v2입니다. v4는 DB 이관 파일명입니다.
- 기존 API 클라이언트가 roof_type을 읽는다면 facility_type으로 수정해야 합니다.
