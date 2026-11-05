# 주차 추천 backend

## 먼저 읽는 입력·출력 요약

**`score_candidates()`는 동기 Python 함수입니다. 외부 API를 호출하지 않고, SQLite에서 요금·침수심을 읽어 최대 5곳을 반환합니다.**

| 입력 | 자료형·단위 |
|---|---|
| `candidates` | `list[dict]`: `kakao_id` 문자열, `driving_time_min` 분, `walking_distance_m` m |
| `current`, `destination` | 각각 `{"lon": float, "lat": float}` WGS84. 서로 다른 위치 |
| `weather_by_grid` | `{(nx, ny): weather 또는 None}`. 현재 강수량과 향후 6시간 예보 mm |
| `limits` | 선택 dict: `fee_per_hour` 원, `driving_time_min` 분, `walking_distance_m` m의 **상한**. 생략/None이면 제한 없음 |
| `db` | 선택 SQLite 파일 경로. 생략하면 `config.DB` |

| 출력 dict | 의미 |
|---|---|
| `recommendations` | 점수순 최대 5개. `parking_id`, `kakao_id`, `kakao_ids`, `name`, 가격·경로값, `score`, `risk`, `warning` |
| `status`, `count`, `requested_count`, `shortfall` | 5개면 `ok`, 미만이면 `insufficient`; 실제 개수, 목표 5, 부족 개수 |
| `needs_more_candidates` | 함수에서는 적격 후보 3개 미만. API에서는 추가 탐색 가능 여부도 반영 |
| `excluded`, `excluded_counts` | 제외 목록과 사유별 개수 |
| `neutral_count`, `eligible_count` | 중복 제거 후 중립 수, 최종 필터 통과 수 |

**위험 후보는 `risk.grade="dangerous"`, `warning="위험"`과 침수심·시나리오·결정 시간을 함께 반환합니다.** 기상 누락은 중립이 아니며 `weather_unavailable`로 표시하고 추천점수 계산은 계속합니다.

바로 실행: `backend`에서 `python -B cli.py example`. 수정할 입력: `data/demo_request.json`. 위험 후보 예제: `data/demo_few_neutral.json`.

## 범위와 파일 역할

SQLite 단일 테이블, CSV 입력, 위험평가, 추천점수, API 연결 경로를 구현합니다. 외부 API 호출은 팀원의 `api/`가 담당하며 BE에는 기상청 키가 필요 없습니다. 실제 경기 자료 수집, 검증된 홍수 모델, 운영 배포는 이번 범위 밖입니다.

| 위치 | 역할 |
|---|---|
| `config.py` | `DB_demo`, `DB_real`, `DB=DB_demo` 파일 경로 선택 |
| `schema.sql` | 단일 parking 테이블 정의. 실행 중인 DB 내용과 별개 |
| `database.py` | `find_parking`, `get_parking_details`, `import_csv`, `init_db`; 연결은 함수 안에서 열고 닫음 |
| `evaluate_risk.py` | `evaluate_risk(parking, weather)` 위험평가, 시나리오·시간별 근거 |
| `score_candidates.py` | 전체 공개 함수 파일. database/evaluate_risk/validation/config도 함께 필요 |
| `validation.py` | 입력 검증, `parse_request` JSON → Python 계약 변환 |
| `cli.py` | DB 생성·CSV 입력·JSON 예제 실행 |
| `generate_demo.py` | 현재 CSV를 읽어 예제 JSON 4종만 생성. CSV/DB는 변경하지 않음 |
| `migrate_db.py` | 구형 단일 kakao_id DB의 별칭 배열 이관. 백업 포함 |
| `data/demo_parking.csv`, `data/DB_demo.db` | 데모의 기준 CSV와 실행 SQLite DB, 21곳 |
| `data/parking_template.csv` | 사용자 입력용 고정 컬럼 템플릿 |
| `data/demo_*.json` | 정상·위험·상한·동점 입력 예제 |
| `data/reviewed_places.json` | 이전 조사 기록. 더 이상 생성기의 입력 원본이 아님 |
| `data/DATA_SOURCES.md` | 자료 설명 및 최신 CSV 기준 안내 |
| `api/app/repo/sqlite.py` | 새 DB 읽기 전용 목록·상세·별칭 조회 |
| `api/app/schemas.py` | HTTP 입력·출력 모델 |
| `api/app/clients/be_backend.py` | 동기 BE 함수의 비동기 어댑터, 배열 → dict 변환 |
| `api/app/pipeline/be_pipeline.py` | 새 BE 연결 모드의 10/5/3 후보 탐색 |
| `api/app/pipeline/route.py` | 경로 조회·실패 항목 추정·캐시 |
| `api/app/clients/kma.py` | 격자 기상, 예보 6시간 슬롯 정렬 |
| `api/app/clients/kakao_local.py`, `kakao_route.py` | 팀원 카카오 검색·길찾기 클라이언트 |
| `api/app/api/` | 목록·상세·추천 엔드포인트와 의존성 |
| `api/app/core/` | 설정·좌표 변환·기존 임시 규칙 |
| `api/app/pipeline/orchestrator.py`, `prefilter.py`, `risk.py`, `score.py` | 기존 모드 및 분기. 임시 로직 제거는 팀원 담당 |
| `api/scripts/`, `api/data/parkings_source.json` | 팀원의 외부 연동/구형 샘플 도구. 오프라인 검증 명령이 아님 |
| `api/data/demo_parking_filled.csv` | 팀원 전달본. 이번 제거 사항 반영; 편집 기준은 data/demo_parking.csv |
| `tests/test_backend.py`, `tests/fixtures/` | 순수 모의 30곳으로 핵심 회귀 테스트. DB_demo와 별개 |
| `tests/test_api_integration.py` | .env·외부 통신을 차단한 API 연결 테스트 |
| `TEAM_HANDOFF.md` | 팀원에게 보낼 변경사항과 남은 연결 작업 |
| `backups/`, `.test_tmp/` | Git 제외 백업·임시 검증 데이터 |

## 함수 호출과 흐름

backend를 Python 모듈 검색 경로에 두고 호출합니다. 현재 파일은 패키지 상대 import 구조가 아닙니다.

```python
from score_candidates import score_candidates
result = score_candidates(
    [{"kakao_id": "834448147", "driving_time_min": 10, "walking_distance_m": 200}],
    {(60, 121): {"current_mm_h": 60, "forecast_mm_h": [0, 0, 0, 0, 0, 0],
                 "source": "모의 입력", "degraded": False}},
    current={"lon": 127.03, "lat": 37.26},
    destination={"lon": 127.015, "lat": 37.277},
    limits={"fee_per_hour": 3000},
)
```

Python은 튜플 키 dict, JSON은 `[{"nx":60,"ny":121,"weather":{...}}]` 배열입니다. JSON은 `validation.parse_request`, API는 `be_backend._score_sync`에서 한 번 변환합니다. 배열/딕셔너리 추측 재시도는 없습니다. `BE_WEATHER_FORMAT` 기존 설정은 새 어댑터에서 사용하지 않습니다.

```mermaid
flowchart TD
 A[FastAPI 입력] --> B[be_pipeline.run_be: 목적지 PK6 검색]
 B --> C[database.find_parking: parking.kakao_ids 연결]
 C --> D[가격 사전 필터 / 신규 시설 최대 10곳]
 D --> E[route.fetch_many: 카카오 또는 추정]
 E --> F[kma.fetch_weather_grid: 격자 기상]
 F --> G[score_candidates: 누적 후보와 상한 검사]
 G --> H[evaluate_risk: DB 침수심 + 기상]
 H --> I[중복 통합 / 중립 5곳이면 위험 제외]
 I --> J[점수순 최대 5곳]
 J --> K{적격 3곳 이상?}
 K -->|예| L[응답: risk/warning/추정 출처]
 K -->|아니오| M[현재 반경 미처리 후보 우선 / 소진 시 200m 확대]
 M --> D
```

600m 시작, 200m 확대, 최대 2000m입니다. 도보 상한은 경로 필터이며 검색 반경을 축소하지 않습니다. 페이지 결과의 미처리 후보는 보관합니다. 묶음이 10곳 미만이면 반경을 확대해 채운 뒤 평가하며, 최대 반경에서는 확보분만 평가합니다. 10곳은 요청 전체 제한이 아닙니다.

검색/반경 중복은 카카오 ID로 제거합니다. API는 동일 시설에서 먼저 발견한 가까운 별칭을 대표로 처리하고 다른 별칭은 제외 집계합니다. 직접 점수 함수에 여러 별칭 경로를 넘기면 완전한 경로 쌍 중 점수가 높은 한 쌍을 선택합니다. 운전·도보 값을 서로 다른 입구에서 섞지 않습니다.

누적 적격 3곳이면 종료하고 최대 5곳 반환합니다. 따라서 3~4개도 정상적인 탐색 종료입니다. 2km 전체 점수 상위 5곳을 보장하지 않습니다. 재호출은 기존 후보와 신규 후보를 합쳐 전달해야 합니다.

API 최종 응답의 `needs_more_candidates`는 탐색이 종료되어 false이며 `termination_reason`은 `minimum_candidates_reached`, `max_radius_exhausted`, `search_limit`, `search_failed` 중 하나입니다. 검색 한도는 경고도 남깁니다. 직접 점수 함수의 true는 추가 후보가 필요하다는 뜻이며 주변 검색 가능 여부는 알지 못합니다.

제외 건수는 **고유 카카오 ID당 최종 사유 하나**입니다. 시설 개수가 아닙니다. API 사전 제외와 마지막 BE 평가 결과를 합쳐 중복 집계하지 않습니다. `reason_code`로 기계 처리가 가능합니다. `same_parking_alias`는 이미 대표가 선택된 시설의 별칭입니다.

## 점수·위험·기상

```
S = 100/63.9 * (44.7/(1+fee_per_hour/3000)
               +11.6/(1+walking_distance_m/400)
               +7.6/(1+driving_time_min/20))
```

fee_per_hour는 원 단위 첫 60분 예상 요금입니다. 점수 내림차순, 가격·도보거리·운전시간·내부 ID 오름차순입니다. 조건은 가중치가 아니며 홍수점수는 가감하지 않습니다.

| 시나리오 년 | 시간당 mm | 미래 누적 mm |
|---|---|---|
| 30 | [60,75) | [240,260) |
| 50 | [75,90) | [260,280) |
| 80 | [90,105) | [280,310) |
| 100 | [105,120) | [310,340) |
| 500 | 120 이상 | 340 이상 |

기준 미만은 중립입니다. 최대 범위 초과도 500년을 사용합니다. 현재는 따로 평가하고 미래 6칸만 순차 누산합니다. 시간당·누적 중 더 높은 시나리오를 사용한 뒤 시간별 침수심 중 최대를 선택합니다. 침수심이 시나리오에 따라 항상 증가한다고 가정하지 않습니다. 이 기준은 프로젝트 임시 규칙이며 검증된 공식 홍수 모델이 아닙니다.

0m 중립, 0 초과 0.5m 미만 위험, 0.5m 이상 매우 위험입니다. 매우 위험은 항상 제외하고, 필터와 중복 제거 후 중립 5곳 이상이면 위험을 모두 제외합니다. 그 미만이면 위험도 점수 경쟁에 참여합니다.

현재 또는 예보 6칸 중 하나라도 None이면 위험평가 전체를 생략합니다. `missing_kind=partial/all`, `weather_metadata.degraded=true`를 남기고 경고와 함께 추천합니다. 중립 수에 포함하지 않습니다. 선택된 DB 침수심 누락은 별도 `flood_data_unavailable`로 제외합니다.

예보는 조회 시각 다음 정시부터 6칸으로 날짜·시간을 맞춥니다. 중간 누락도 해당 위치에 None입니다. `recent_cum_mm`, `window_h`는 계산하지 않습니다. 범위 문자열은 상한, 미만/이상은 표시 숫자를 사용합니다(사용자 승인 정책). 요청 내 같은 격자는 재사용합니다.

경로 실패 항목만 추정합니다. 도보=직선거리×1.3, 운전=직선거리×1.4÷25km/h+2분입니다. `route_source`, `driving_source`, `walking_source`로 출처를 반환합니다. 임시 계수이므로 실제 통행 가능성·정확한 시간을 보장하지 않습니다. `USE_MOCK_ROUTES=true`면 처음부터 추정이고 기본 설정은 변경하지 않았습니다.

## DB와 실제 입력

테이블은 parking 하나이며 내부 parking_id로 시설을 식별합니다. kakao_ids는 검색 별칭, kma_nx/ny는 기상 격자입니다. 경기 원자료 격자와 동일한 식별자가 아닙니다.

| 컬럼 | SQLite 자료형 / NULL | 의미 |
|---|---|---|
| parking_id | INTEGER PK / 불가 | 내부 고정 ID |
| kakao_ids | TEXT JSON 배열 / 불가 | 확인된 문자열 별칭. 미확인은 [] |
| name | TEXT / 불가 | 이름, 데모는 [DEMO] 표시 |
| address | TEXT / 허용 | 주소 |
| latitude, longitude | REAL / 함께 NULL 허용 | WGS84 위도·경도 |
| fee_per_hour, capacity | INTEGER / 허용 | 첫 60분 요금 원, 수용 대수 |
| roof_type | TEXT / 불가 | ground/underground/mixed/unknown; 정확한 허용값은 schema.sql 참고 |
| kma_nx, kma_ny | INTEGER / 함께 NULL 허용 | 기상 격자 |
| flood_depth_30y_m/50y_m/80y_m/100y_m/500y_m | REAL / 허용 | 시나리오별 침수심 m. 0과 NULL은 다름 |

실제/데모 구분은 파일로 하며 컬럼은 없습니다. DB_demo의 ID·좌표는 팀원 제공 매칭 결과이며 침수심·수용량 등은 데모입니다. 연무대 2번은 제거했고 1,3~22를 유지합니다. 장안동의 실제 동일 시설 여부는 팀원이 원 응답으로 확인해야 합니다.

CSV 템플릿의 헤더 순서를 유지합니다. 예: kakao_ids 셀은 `["확인한ID1","확인한ID2"]`, fee_per_hour는 `3000`, 침수심은 `0.3`, 미확인은 빈칸입니다. 좌표와 격자는 각 쌍을 함께 입력합니다. 입력은 전체 검증 후 parking_id 기준 upsert이며 다른 행을 삭제하지 않습니다. CSV에서 행을 지웠다고 기존 DB 행이 자동 삭제되지는 않습니다.

실제 DB로 전환하려면 config.py의 `DB = DB_real`로 바꾸고 템플릿을 채운 뒤 import-csv를 실행합니다. 이번 작업은 DB_real을 수정하지 않았습니다. 자료 출처·버전·강우 지속시간 관리와 실제 경기 자료 수집은 별도 TODO입니다. SQL 파일 공유만으로 DB 데이터가 동기화되지는 않습니다.

## Windows VS Code 실행

Python 3.13 기준입니다. 기본 함수·DB·예제는 표준 라이브러리만 필요합니다. API 테스트는 FastAPI/Pydantic/HTTPX가 설치된 기존 Python 환경이 필요합니다. 이번에는 설치하지 않았습니다.

PowerShell에서 **backend 폴더**로 이동한 뒤:

```powershell
$python = 'C:\Users\Owner\AppData\Local\Programs\Python\Python313\python.exe'
& $python -B generate_demo.py
& $python -B cli.py seed-demo
& $python -B cli.py example
& $python -B cli.py example --input data/demo_few_neutral.json
& $python -B -m unittest discover -s tests -p test_backend.py -v
```

정상 예제는 최대 5개와 score/risk를 출력합니다. 위험 예제는 위험 안내가 포함된 3곳을 반환합니다. JSON의 current/destination/candidates/weather_by_grid/limits를 직접 수정하면 됩니다.

API 검증도 backend에서, **기존 의존성 설치 환경**을 지정합니다. 이번 컴퓨터에서는 기존 flood_api 가상환경의 Python 실행 파일만 재사용했고 해당 폴더는 수정하지 않았습니다.

```powershell
$apiPython = '..\flood_api\.venv\Scripts\python.exe'
& $apiPython -B tests/test_api_integration.py -v
```

실제 자료 입력(사용자가 실행할 명령):

```powershell
& $python -B cli.py init-real
# config.py에서 DB = DB_real 선택 후 사용자 CSV 입력
& $python -B cli.py import-csv data/parking_template.csv
```

`seed-demo`는 데모 CSV를 upsert하고 반복해도 중복되지 않습니다. `generate_demo`는 예제만 재생성합니다. 어느 명령도 전체 DB를 삭제 초기화하지 않습니다. 종료해도 SQLite 파일은 유지됩니다. 구형 `api/scripts/build_sample_db.py`는 별도 구형 샘플용이므로 새 DB 재생성에 사용하지 마세요.

## 검증과 팀원 TODO

2026-11-06: 핵심 테스트 26개, 모의 API 통합 테스트 8개 통과. DB 21행/별칭/CSV 대조, 10곳 묶음과 잔여 후보 보충, 3곳 종료, 중립 4/5 정책, 위험 경고, 예보 누락 시간, 실제 경로 일부 실패 대체, 빈 결과와 제외 집계를 검증했습니다.

API 테스트는 설정 모듈을 테스트 값으로 대체하여 .env를 읽지 않습니다. 제한 환경의 로컬 소켓 생성 문제를 피하려고 테스트 전용 이벤트 루프와 인라인 to_thread를 사용합니다. 따라서 실제 서버·스레드 실행·실제 카카오/기상청 연결은 검증하지 않았습니다. 외부 호출도 하지 않았습니다.

의도적으로 남긴 작업: 기존 get_repo/샘플 DB 의존성과 BACKEND_PATH 미설정 시 임시 추천 분기. 목록·상세의 DB_PATH와 추천의 BE_DB_PATH/config.DB를 팀원이 같은 DB로 연결해야 합니다. 새 repo는 새 스키마용이므로 구형 sample.db와 호환되지 않습니다. 운영 설정은 변경하지 않았습니다. 상세 내용은 TEAM_HANDOFF.md를 전달하세요.

## Git

코드·SQL·CSV·예제·테스트·README·데모 DB만 검토 후 공유합니다. .env, 키, 비밀번호, 가상환경, 캐시, 실제 DB, 백업은 제외합니다. `backups/`와 DB_real은 .gitignore 대상입니다. 이미 추적된 비밀 파일은 ignore만으로 제거되지 않으므로 팀 저장소에서 별도 확인하세요. 원격 업로드는 수행하지 않습니다.

팀 저장소 루트에서 `git diff -- backend`, `git status --short -- backend`로 검토 후 필요한 파일만 stage/commit 하세요. API 스크립트는 실제 키를 요구할 수 있어 오프라인 테스트 대신 실행하지 마세요.
