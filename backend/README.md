# SQLite 주차 추천 backend

외부 API 호출 없이 FastAPI에서 받은 후보·경로·격자 기상과 SQLite 주차장 정보를 연결해 위험 필터 및 추천점수를 계산한다. Python 표준 라이브러리만 사용한다. **시작 파일은 이 README와 `config.py`다.**


## 다중 카카오 ID 업데이트

단일 테이블의 kakao_id를 kakao_ids TEXT JSON 배열로 변경했다. Python 상세조회는 kakao_ids를 list[str]로 반환한다. 외부 후보 입력은 그대로 kakao_id 문자열 하나씩 받는다. 추천 결과의 kakao_id는 선택된 경로의 ID이고 kakao_ids는 시설의 전체 별칭이다.

같은 ID에 서로 다른 경로를 중복 입력하면 기존처럼 ValueError다. 서로 다른 ID가 같은 parking_id에 연결되면 각 경로의 상한을 먼저 검사하고, 통과한 경로 쌍 중 점수 높은 한 쌍을 선택한다. 운전/도보 최소값을 서로 다른 경로에서 섞지 않는다. 완전 동률은 카카오 ID 문자열 순이다. 다른 별칭은 same_parking_alias로 집계하고 중립 수/추천 수에는 한 시설만 센다.

CSV에서 배열은 JSON을 CSV 규칙으로 인용한다. 예: `"[""101"", ""202""]"` (구조 설명용 가짜 ID). 실제 확인한 ID만 등록한다.

기존 DB는 `py -3 migrate_db.py`로 이관한다. 기존 DB 백업을 backups/에 먼저 만들고 기존 행과 내부 ID를 유지한다. 이미 새 스키마면 아무것도 하지 않는다. 이번 작업에서 DB_demo와 DB_real의 스키마를 이관했고, DB_demo는 지정된 22곳으로 교체했다. 기존 모의 23~30행만 확인 후 제거했고 백업에 원본이 남아 있다. DB_real의 데이터는 지우지 않았다.

**실제 카카오 ID 연결은 미완료**다. 22곳 모두 모의 ID를 유지하며 실제 PK6와 연결되지 않는다. 좌표는 11곳, 격자는 사용자 제공 13곳만 채워졌다. 미확인값은 NULL이다. 자세한 출처/미확인 항목은 [data/DATA_SOURCES.md](data/DATA_SOURCES.md), 편집 원본은 data/reviewed_places.json이다.

추가 파일: migrate_db.py(백업/이관), reviewed_places.json(장소 원본), DATA_SOURCES.md(출처/미확인 내역). tests/fixtures/의 30개 순수 모의 CSV와 4개 JSON은 기존 필터 회귀 테스트용이며 DB_demo에 입력하지 않는다. 다중 ID 검증과 실제 장소 기반 22개 DB/예제 검증까지 총 26개 테스트를 실행했다.

## 1. 범위와 역할

| 담당 | 역할 |
|---|---|
| FastAPI 담당 | HTTP 요청/응답, 현재/목적지 처리, 필요 시 좌표 변환, PK6 검색·반경 확대, 자동차/도보 경로, 기상청 호출, 후보 추가 확보 |
| 이 backend | SQLite 저장/조회/CSV 입력, 외부 입력 검증, `evaluate_risk`, `score_candidates`, 상세정보 조회 |

포함하지 않음: FastAPI, 웹/지도, 카카오·기상청·경기 API, 경기 격자 변환, Docker/PostGIS, 혼잡도, 피드백, 재추천 기능, 결과 이력, 과거 침수흔적, 요금 계산 엔진. 기존 `parking_backend/`, `flood_api/`는 변경하지 않았다. 이번 자료 보강에서는 공개 웹 자료만 조회했다. 인증 API 호출/설치/커밋/push는 하지 않았다.

강우 구간은 **사용자가 정한 프로젝트용 임시 기준**이며 공식 경기 확률강우량 표 또는 검증된 안전 모델이 아니다. 기상 NULL이면 홍수평가를 생략하고 추천을 계속하는 정책을 구현했으며, 이는 중립/안전 판정이 아니다.

## 2. 전체 폴더 구조

아래는 전달 파일과 로컬 실제 DB다. 캐시와 일회용 테스트 파일은 제외했다.

```text
backend/
├── .gitignore
├── README.md
├── config.py
├── schema.sql
├── database.py
├── validation.py
├── evaluate_risk.py
├── score_candidates.py
├── cli.py
├── generate_demo.py
├── migrate_db.py
├── data/
│   ├── DB_demo.db
│   ├── DB_real.db              # 로컬 생성, Git 제외
│   ├── demo_parking.csv
│   ├── reviewed_places.json
│   ├── DATA_SOURCES.md
│   ├── parking_template.csv
│   ├── demo_request.json
│   ├── demo_few_neutral.json
│   ├── demo_limits.json
│   └── demo_ties.json
└── tests/
    ├── test_backend.py
    └── fixtures/
        ├── synthetic_parking.csv
        ├── demo_request.json
        ├── demo_few_neutral.json
        ├── demo_limits.json
        └── demo_ties.json
```

| 파일 | 역할·주요 함수 |
|---|---|
| `.gitignore` | 실제 DB/자료/비밀값/캐시/SQLite 임시 파일 제외, 데모 DB는 포함 |
| `README.md` | 실행·DB·내부 계약·검증 문서 |
| `config.py` | ROOT 및 DB_demo/DB_real/DB 경로 선택 |
| `schema.sql` | 단일 parking STRICT 테이블, 제약 정의 |
| `database.py` | init_db, import_csv, find_parking, get_parking_details, connect |
| `validation.py` | number/location/validate_weather 검증, parse_request JSON 변환 경계 |
| `evaluate_risk.py` | select_scenario, evaluate_risk; 시간당/누적 판정과 시간별 근거 |
| `score_candidates.py` | score_candidates, calculate_score, ranking_key; 전 후보 필터/정렬 |
| `cli.py` | main, run_example; DB 생성/CSV 반영/전체 예제 실행 |
| `generate_demo.py` | generate; reviewed_places.json을 읽어 데모 CSV 및 JSON 4종 재생성 |
| `data/DB_demo.db` | 실제 카카오/경기 자료가 아닌 실제 장소 기반 데모 22개, 바로 실행 가능 |
| `data/DB_real.db` | 스키마만 있는 빈 실제용 DB, 로컬 전용 |
| `data/demo_parking.csv` | 데모 DB의 재현 가능한 원본 |
| `data/parking_template.csv` | 실제 수동 입력용 빈 헤더 |
| `data/demo_request.json` | 전체 22개, 강우 누산/위험 제외/기상 누락 사례 |
| `data/demo_few_neutral.json` | 중립 2개일 때 위험 후보 포함 |
| `data/demo_limits.json` | 세 상한으로 후보 제외 |
| `data/demo_ties.json` | 무료 주차장 3곳의 동일 경로/점수에서 정수 ID 정렬 |
| `tests/test_backend.py` | 순수 함수 및 실제 SQLite 통합 테스트 |

## 3. DB 선택과 컬럼

`config.py`에서 한 줄만 변경한다.

```python
DB_demo = ROOT / "data" / "DB_demo.db"
DB_real = ROOT / "data" / "DB_real.db"
DB = DB_demo  # 실제 사용 시 DB = DB_real
```

`DB`는 연결 객체가 아니라 파일 경로다. 조회/입력 함수는 호출 시 `config.DB`를 읽고, 테스트에서는 `db=별도경로`로 주입한다. 실행 위치와 무관하게 소스 기준 절대 경로를 사용한다. 파일이 없으면 연결 오류, 파일에 행이 없으면 후보 부족이며 데모로 대체하지 않는다. `init-real`, `seed-demo`는 이름에 맞는 DB를 명시적으로 사용한다. `example`, `import-csv`와 일반 조회는 선택 DB를 사용한다.

SQLite 3.37 이상 STRICT 테이블 한 개를 사용한다. Python 3.11 이상을 권장한다. 별도 연결 테이블이나 배열 ID 인덱스는 없다. JSON 배열 모양은 DB CHECK, 배열 원소와 행 간 중복은 Python 입력/조회에서 검증한다. 위경도는 함께 NULL 또는 함께 유효한 값이다.

| 컬럼 | 자료형 | NULL | 의미/제약 |
|---|---|---|---|
| parking_id | INTEGER PRIMARY KEY | 불가 | 양수 내부 고정 ID; CSV에서는 명시 입력 |
| kakao_ids | TEXT (JSON 배열) | 불가 | 문자열 ID 목록. 미확인은 []; CSV 입력/조회 시 행 안과 행 사이 중복 검증 |
| name | TEXT | 불가 | 공백만 있는 이름 불가 |
| address | TEXT | 허용 | 확인된 주소 |
| latitude | REAL | 허용 | WGS84 위도 -90~90 |
| longitude | REAL | 허용 | WGS84 경도 -180~180 |
| fee_per_hour | INTEGER | 허용 | 일반 차량 60분 예상 요금 원, 0 이상. NULL은 추천 제외 |
| capacity | INTEGER | 허용 | 전체 주차 대수, 0 이상. 실시간 잔여 대수 아님 |
| roof_type | TEXT | 불가 | ground/underground/mixed/unknown, 기본 unknown |
| kma_nx | INTEGER | 허용 | 기상청 격자 양수 x |
| kma_ny | INTEGER | 허용 | 기상청 격자 양수 y; nx와 함께 NULL 또는 함께 값 |
| flood_depth_30y_m | REAL | 허용 | 30년 빈도 예상 침수심 m |
| flood_depth_50y_m | REAL | 허용 | 50년 빈도 예상 침수심 m |
| flood_depth_80y_m | REAL | 허용 | 80년 빈도 예상 침수심 m |
| flood_depth_100y_m | REAL | 허용 | 100년 빈도 예상 침수심 m |
| flood_depth_500y_m | REAL | 허용 | 500년 빈도 예상 침수심 m |

침수심은 0 이상 유한값(스키마 상한 1e308 미만)이다. 0m와 NULL은 다르다. 건물 지하층 유무로 주차장 유형을 추정하지 않으며 roof_type은 추천/위험판정에 사용하지 않는다. 실제/데모 구분 컬럼은 없고 DB 파일로 분리한다. **현재 스키마는 자료 출처·버전·강우 지속시간을 저장하지 않는다. 실제 자료 확정 시 관리 방식 추가가 필요하다.**

SQL은 테이블 구조이고 SQLite 파일은 실제 저장 데이터다. DB_real은 Git에 없으므로 Git 동기화로 팀원 간 실제 데이터가 동기화되지 않는다. init_db는 `CREATE TABLE IF NOT EXISTS`만 수행하며 기존 스키마를 자동 변환하지 않는다.

## 4. 입력 계약과 호출 예제

최종 HTTP 스키마가 아닌 **내부 Python 계약**이다. 아래 예제는 backend 폴더에서 Python 파일 또는 셸로 실행한다. FastAPI 측은 이 폴더를 모듈 검색 경로에 놓고 import한다. 외부 프로젝트에 통합할 때 패키지 경로 조정은 담당자가 수행한다.

```python
from score_candidates import score_candidates
from database import get_parking_details

result = score_candidates(
    current={"lon": 127.03, "lat": 37.26},
    destination={"lon": 127.015, "lat": 37.277},
    candidates=[{
        "kakao_id": "demo-kakao-001",
        "driving_time_min": 10,
        "walking_distance_m": 100,
    }],
    weather_by_grid={(60, 121): {
        "current_mm_h": 75,
        "forecast_mm_h": [60, 60, 60, 60, 60, 60],
        "recent_cum_mm": None,
        "window_h": None,
        "degraded": False,
        "source": "DEMO synthetic",
    }},
    limits={"fee_per_hour": 3000, "driving_time_min": 20, "walking_distance_m": 800},
)
details = get_parking_details([row["parking_id"] for row in result["recommendations"]])
```

- 현재/목적지는 서로 다른 dict로 유지한다. 이 backend는 경로를 재조회하거나 좌표로 경로값을 추정하지 않는다.
- 후보의 kakao_id는 문자열. driving_time_min은 현재→주차장 분, walking_distance_m은 주차장→목적지 m다. 다른 후보 필드는 계산에 사용하지 않는다. 가격은 항상 DB를 읽는다.
- limits 생략/None/빈 dict 또는 개별 상한 None이면 해당 제한 없음. 세 키는 위 이름만 지원한다. 음수, bool, 문자열, NaN, 무한대는 ValueError다. 상한과 같은 값은 통과한다.
- 같은 kakao_id와 같은 두 경로값은 한 번 처리하고 duplicate_count를 증가시킨다. 동일 ID에 경로값이 다르면 **요청 전체 ValueError**다. 누락과 0도 서로 다른 값이다.
- weather_by_grid는 양수 정수 `(nx,ny)` 튜플 키 dict다. 격자 자료를 그대로 재사용하고 API를 호출하지 않는다.
- JSON은 튜플 키를 가질 수 없으므로 예제의 `weather_by_grid`는 `[{"nx":60,"ny":121,"weather":{...}}]` 목록이다. `validation.parse_request(payload)`가 내부 계약으로 변환한다. 중복 격자는 오류다.
- forecast_mm_h는 현재 이후 겹치지 않는 1시간 구간 6개를 시간순으로 받는다. mm/h를 1시간 동안의 mm로 누산한다. 예보 대상 시각 정합성은 FastAPI 담당자가 보장해야 한다.
- recent_cum_mm/window_h는 받고도 계산하지 않는다. NULL이어도 무시한다. degraded는 제공 시 bool, source는 JSON에 담을 수 있는 출처값을 사용한다. 둘은 결과 weather_metadata에 보존하며 보정 근거로 쓰지 않는다.
- 잘못된 숫자/예보 개수/좌표/상한/중복 충돌은 ValueError다. 필수 경로 None은 후보 제외다. DB 오류는 예외로 전달하고 후보 부족으로 숨기지 않는다.

`evaluate_risk(parking, weather)`를 단독 호출할 수도 있다. parking은 다섯 침수심 컬럼을 가진 dict, weather는 위 기상 dict 또는 None이다. `get_parking_details(parking_ids, db=None)`는 정수 ID 입력 순서를 유지하고 중복과 미등록을 생략한다.

## 5. 계산 흐름과 위험 규칙

```mermaid
flowchart TD
    A[FastAPI: 후보와 경로, 격자 기상] --> B[validation.py: parse_request]
    B --> C[score_candidates.py: score_candidates]
    C --> D[database.py: find_parking]
    D --> E[(선택 DB의 parking)]
    D --> F[필수 요금/경로 및 세 상한 검사]
    F --> G[evaluate_risk.py: evaluate_risk]
    G --> H[현재 시간당 + 미래 시간당/순차 누적 시나리오]
    H --> I[최대 침수심과 등급]
    G -->|기상 NULL| J[weather_unavailable: 홍수평가 생략]
    I --> K[매우 위험/침수심 자료 없음 제외]
    K --> L[전체 적격 후보의 중립 수 계산]
    J --> L
    L --> M[중립 3개 이상이면 위험 제외]
    M --> N[calculate_score / ranking_key]
    N --> O[최대 5개와 제외 사유 반환]
```

| 시나리오 | 시간당 mm | 향후 누적 mm |
|---|---|---|
| 기준 미만 | 60 미만 | 240 미만 |
| 30년 | [60,75) | [240,260) |
| 50년 | [75,90) | [260,280) |
| 80년 | [90,105) | [280,310) |
| 100년 | [105,120) | [310,340) |
| 500년 | [120,135), 135 이상도 동일 | [340,370), 370 이상도 동일 |

현재 시간(시간 인덱스 0)은 current_mm_h만으로 판정한다. 미래 시간 1~6에는 `forecast[0:t]` 누적을 계산한다. 현재 강수량이나 과거 누적량을 더하지 않는다. 각 미래 시간에는 시간당 시나리오와 누적 시나리오 중 재현기간이 높은 것을 선택하고 **그 시나리오의 침수심 하나**를 조회한다. 두 침수심 중 큰 값을 먼저 고르는 방식이 아니다.

현재 및 미래 6개의 침수심 중 최대값으로 최종 판정한다. 시나리오 깊이가 단조 증가한다고 가정하지 않고 보간/보정하지 않는다. 동률이면 실제 시나리오 근거가 있는 시각, 그 다음 이른 시각을 판정 근거로 사용한다.

| 침수심/상태 | grade/status | 처리 |
|---|---|---|
| 확인된 0m | neutral/evaluated | 중립 |
| 0m 초과~0.5m 미만 | dangerous/evaluated | 중립 수에 따라 포함 |
| 0.5m 이상 | very_dangerous/evaluated | 제외 |
| 모든 시각 기준 미만 | neutral/evaluated | 임시 규칙의 중립, depth_m=None, reason=below_threshold |
| 필요한 기상 NULL | grade=None/weather_unavailable | 홍수 필터 생략하고 추천 계속; 중립으로 세지 않음 |
| 선택된 시나리오 침수심 NULL | grade=None/flood_data_unavailable | 제외 |

격자 기상 부재, current_mm_h NULL, forecast_mm_h NULL, 예보 칸 중 하나라도 NULL이면 평가 전체를 생략하고 다음 문구를 반환한다.

> 기상 자료 확보에 실패했습니다. 홍수 위험도 확인은 생략합니다

기상 누락은 0으로 대체하지 않는다. 기상 값에 NULL과 음수 같은 오류가 함께 들어오면 입력 오류가 우선한다. 선택되지 않은 시나리오의 침수심 NULL은 평가를 막지 않는다. 기준 미만의 depth_m=None은 reason으로 데이터 누락과 구분한다.

`evaluate_risk` 결과는 status, grade, depth_m, scenario_years, decisive_hour, reason, message, timeline, weather_metadata다. timeline에는 각 hour, hourly_mm, cumulative_mm, 시간당/누적/최종 시나리오, depth_m, reason이 들어간다. 현재 cumulative_mm은 None이다. 숫자 홍수점수는 만들지 않는다.

## 6. 중립 수·추천점수·반환 계약

중립 수는 **DB 등록, 필수 요금/경로, 사용자 상한, 위험평가를 통과한 현재 입력 후보 전체**에서 센다. 중립 3개 이상이면 위험을 모두 제외하고 5개 미만이어도 채우지 않는다. 3개 미만이면 위험도 점수 경쟁에 포함하고 warning에 위험을 표시한다. 기상 누락 후보는 점수 경쟁에는 포함하지만 중립 수에는 포함하지 않는다. 최대 10개 대기열이나 5개 확보 시 조기 종료는 없다.

```text
S = 100 / 63.9 × (
    44.7 / (1 + fee_per_hour / 3000)
  + 11.6 / (1 + walking_distance_m / 400)
  +  7.6 / (1 + driving_time_min / 20)
)
```

원/60분, m, 분을 사용한다. 0은 유효값이다. 가중치는 조건 입력으로 바뀌지 않으며 위험등급을 점수에 가감하지 않는다. 정렬은 점수 내림차순 → 요금/도보/운전 오름차순 → 정수 parking_id 오름차순이다. 정렬 전 반올림하지 않는다.

최종 결과:

| 필드 | 의미 |
|---|---|
| status | 5개 확보면 ok, 미만이면 insufficient |
| recommendations | 최대 5개; parking_id/kakao_id/name/score, 요금·경로, risk 전체, warning |
| count / requested_count / shortfall | 반환 수 / 5 / 부족 수 |
| neutral_count | 위험 후보 제외 정책에 사용한 전체 중립 수 |
| eligible_count | 최종 위험 필터까지 통과한 전체 수 |
| excluded_counts / excluded | 사유별 건수 / ID별 첫 제외 사유와 해당 위험판정 |
| duplicate_count | 같은 ID/경로로 반복된 입력 횟수 |
| not_selected_count | 통과했지만 상위 5개 밖인 수 |
| shortfall_reasons | 부족 시 제외 코드 및 eligible_candidates_insufficient |
| current / destination | 별도 입력 좌표 유지 |
| selection_scope | 전달된 집합 기준이라는 설명 |

제외 코드: db_unregistered, fee_per_hour_missing, driving_time_min_missing, walking_distance_m_missing, 각 필드명_limit, very_dangerous, flood_data_unavailable, dangerous_neutral_threshold. 여러 사유가 있으면 DB 등록→요금/운전/도보 결측→같은 순서의 상한→위험 순으로 첫 사유만 기록한다.

이 반환은 내부 함수 계약이다. 최종 HTTP 응답은 담당자와 협의한다. **FastAPI가 후보를 추가하면 전체 집합으로 다시 호출해야 한다.** 먼저 발견한 5개만으로 주변 전체 중립 수를 판단하거나 2km 전체 점수 최적을 보장하지 않는다.

## 7. Windows VS Code 실행

Python 3.11 이상 및 SQLite 3.37 이상이 필요하다. 별도 패키지 설치/API 키/환경파일/Docker가 필요 없다. VS Code에서 저장소를 열고 PowerShell을 사용한다.

**팀 저장소 루트에서**:

```powershell
Set-Location .\backend
py -3 --version
py -3 -c "import sqlite3; print(sqlite3.sqlite_version)"
py -3 cli.py example
py -3 -m unittest discover -s tests -v
```

이 컴퓨터는 py가 설치 경로를 찾지 못했다. 이 경우 확인한 로컬 Python으로 실행할 수 있다.

```powershell
$python = "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
$env:PYTHONIOENCODING = 'utf-8'
& $python cli.py example
& $python -m unittest discover -s tests -v
```

이하 명령의 실행 폴더는 모두 **backend/**다. 제공된 DB_demo.db를 바로 사용할 수 있으며 재생성/갱신이 필요할 때만 다음을 실행한다.

```powershell
py -3 generate_demo.py
py -3 cli.py seed-demo
py -3 cli.py init-real
```

generate_demo는 데모 원본 CSV/JSON을 고정 값으로 재작성한다. seed-demo는 내부 ID 1~22을 upsert하며 같은 ID의 수정된 데모 값은 원본으로 복원된다. 별도 추가한 ID는 삭제하지 않는다. init-real은 기존 실제 행을 유지한다. 스키마 변경 마이그레이션이나 전체 초기화 기능은 없다.

```powershell
py -3 cli.py example --input .\data\demo_few_neutral.json
py -3 cli.py example --input .\data\demo_limits.json
py -3 cli.py example --input .\data\demo_ties.json
```

실행 시 JSON의 status/count/neutral_count/excluded_counts 및 recommendations의 risk/warning을 확인한다. 실제 SQLite 데모에서 확인한 결과는 다음과 같다.

| 예제 | 반환 수 | 전체 중립 수 | 반환 ID 순서 |
|---|---|---|---|
| demo_request | 5 | 3 | 6, 11, 1, 17, 18 |
| demo_few_neutral | 4 | 2 | 6, 1, 2, 14 |
| demo_limits | 3 | 2 | 6, 7, 11 |
| demo_ties | 3 | 3 | 3, 4, 5 |

데모의 이름/주소/첫60분 요금과 격자 13곳은 사용자 제공, 좌표 11곳은 공개 자료 기반이다. 카카오 ID는 모의값이고 나머지 좌표/격자는 NULL이다. 침수심/기상/경로는 모의값이다. 확인 범위와 출처는 data/DATA_SOURCES.md 참조. 실행 후 DB는 파일에 남으며 별도 종료 서비스는 없다.

## 8. 실제 자료 CSV 입력

먼저 `config.py`의 `DB = DB_real`로 변경하고 실제용 빈 스키마를 생성한다. 파일에 이미 데이터가 있으면 유지된다.

```powershell
py -3 cli.py init-real
New-Item -ItemType Directory -Path .\data\private -Force
if (-not (Test-Path .\data\private\parking.csv)) {
    Copy-Item .\data\parking_template.csv .\data\private\parking.csv
}
code .\data\private\parking.csv
py -3 cli.py import-csv .\data\private\parking.csv
```

CSV는 UTF-8, 헤더 순서 고정이다. 내부 ID는 `1` 같은 양수 정수, kakao_ids는 실제 확인한 문자열 목록의 JSON (예: ["확인한ID1", "확인한ID2"]), 이름/주소는 확인된 값, longitude/latitude는 WGS84 실제 위치, 요금은 `3000` 같은 원 단위 정수, capacity는 전체 대수다. roof_type은 근거 없으면 unknown, 기상청 nx/ny는 둘 다 확인된 양수 정수 또는 둘 다 빈칸으로 둔다. 침수심 예 `0.3`은 m이며, 미확인은 빈칸이다. 예시 숫자를 확인되지 않은 실제 자료로 채우지 않는다.

같은 parking_id는 나머지 모든 필드를 갱신한다. **빈칸은 기존 값 유지가 아닌 NULL 갱신**이다. 단 kakao_ids 빈칸은 빈 배열 []로 갱신한다. 입력 CSV에 없는 기존 행은 삭제하지 않는다. 내부 ID 중복, 좌표/음수/NaN 등 오류는 검증에서 실패한다. 서로 다른 내부 ID의 kakao_ids에 같은 ID가 있으면 ValueError로 전체 입력을 rollback한다. kakao_ids 빈 배열은 저장 가능하지만 외부 후보와 연결되지 않는다. 가짜 데모 ID는 실제 검색과 연결되지 않는다.

침수심이 알려지지 않은 상태를 0으로 넣으면 안 된다. 실제 API 수집/격자 변환은 구현하지 않았다. 실제 DB가 빈 상태에서 예제를 실행하면 전부 db_unregistered로 반환되고 데모로 대체되지 않는다.

## 9. Git 공유

포함: 코드/SQL/README/테스트, 데모 CSV/JSON 및 생성 스크립트, **data/DB_demo.db**, 빈 CSV 템플릿.

제외: **data/DB_real.db**, 그 밖의 운영 DB, data/private/, backups/, .env, 가상환경, 캐시, SQLite journal/WAL/SHM, 일회용 .test_tmp/. `.gitignore`는 *.db를 제외하지만 !data/DB_demo.db 예외로 데모를 포함한다. API 키가 필요 없으므로 .env.example도 만들지 않았다.

Git으로 내려받은 팀원은 `cli.py init-real`로 빈 실제용 DB를 만든다. DB_real을 따로 전달하려면 팀의 실제 자료 공유 정책을 따른다. `.gitignore`는 이미 추적된 파일을 자동 해제하지 않는다.

**팀 저장소 루트에서 검토 후**:

```powershell
git status --short
git add -- backend
git diff --cached --stat
git diff --cached --name-only
# DB_demo.db 포함, DB_real.db 및 private 자료 제외를 확인한 뒤 원하는 시점에 커밋
```

자동 커밋/push는 하지 않았다. 실제 DB를 지우거나 기존 팀 파일을 덮어쓰는 절차는 제공하지 않는다.

## 10. 검증 및 TODO

2026-11-05, 로컬 Python 3.13.16 / SQLite 3.50.4에서 `python -m unittest discover -s tests -v`를 실행해 **26개 테스트 모두 통과**했다. SQLite 통합 테스트도 실제 임시 SQLite 파일에서 실행했으며 skip은 없다. 제공된 DB_demo 22행, DB_real 0행을 확인했고 두 파일 모두 `PRAGMA integrity_check` 결과가 ok였다. 모든 Python 파일의 구문 검사도 통과했다.

검증 범위: 시간당/누적 경계값과 상·하한, 현재 강수량 누적 제외, 순차 누산, 높은 누적 시나리오, 비단조 침수심 최대 선택, 0/.5m 등급, 기상 NULL 메시지와 추천 계속, 중립 수에서 누락 제외, 과거 누적 무시, 필수 침수심 NULL, 중립 2/3개 분기, 매우 위험 제외, 상한 생략/동일/초과, 점수/동점/5개, ID 중복/충돌/미등록, 경로·요금 누락, 스키마/UNIQUE/트랜잭션 rollback/재입력, 빈 실제 DB, JSON 예제 4종 재현성.

첫 실행에서 테스트의 SQLite 연결이 닫히지 않아 Windows 임시 파일 정리에 실패한 3건이 있었다. 테스트 연결을 명시적으로 닫도록 수정 후 전체 재실행하여 통과했다. 운영 조회/입력 함수는 명시적으로 연결을 닫는다.

미실행: 실제 외부 API/실제 지도 정확도 검증, FastAPI HTTP 통합, 실제 장소 자료 검증. 이번 범위에 외부 API 구현은 없으며 성공을 주장하지 않는다.

남은 작업:

- 경기 실제 API 명세/자료별 강우 지속시간/좌표 변환 및 데이터 입력: 현재 미구현, database.import_csv 앞의 전처리 경계를 추후 추가.
- 실제 자료 출처/버전 관리: schema.sql의 단일 테이블 확장 또는 별도 관리 방식 협의.
- 임시 강우 기준 검증: evaluate_risk.py의 HOURLY_THRESHOLDS/CUMULATIVE_THRESHOLDS, 공식 안전 기준으로 표시 금지.
- FastAPI 요청/응답·예보 시각 정합성·후보 탐색 종료 정책: validation.parse_request 및 score_candidates 계약과 연결.
- 실제 스키마 변경 시 기존 파일의 마이그레이션: init_db는 기존 컬럼 자동 변경을 하지 않음.
