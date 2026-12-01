# 파릇파릇 백엔드 (ParkCast)

파릇파릇은 현재 위치와 목적지를 받아 주변 주차장을 검색하고, 이용 조건과 침수 관련 규칙을 통과한 시설을 **최대 5곳** 추천합니다. FastAPI가 지도·경로·기상 조회를 담당하고, SQLite에 저장된 주차장 정보와 침수지도 판정값으로 제외 여부와 순위를 계산합니다.

기본 데이터는 `data/DB_real.db`에 저장된 **수원 주차장 164곳**입니다. 강수량에 따른 시나리오 선택에는 프로젝트의 임시 기준을 사용합니다.

- [실행 및 배포](#실행-및-배포)
- [API 입출력](#api-입출력)
- [추천 및 침수 판정](#추천-및-침수-판정)
- [주차장 DB](#주차장-db)
- [오프라인 실행 및 데이터 관리](#오프라인-실행-및-데이터-관리)

## 실행 및 배포

Python 3.11 이상을 사용합니다. DB에는 `STRICT` 테이블과 JSON 배열 검사가 있으므로, 배포에 사용할 Python의 `sqlite3`에서 두 기능을 사용할 수 있어야 합니다. 검증 환경은 Python 3.13과 SQLite 3.50입니다.

### 로컬 실행

저장소 루트에서 다음 명령을 실행하고, 서버를 시작하기 전에 `backend/api/.env`에 환경변수를 입력합니다.

```powershell
cd backend/api
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
if (-not (Test-Path -LiteralPath .env)) { Copy-Item .env.example .env }
.venv\Scripts\python -m uvicorn app.main:app --reload
```

기존 `.env`가 있으면 해당 파일의 설정을 사용합니다. API는 `backend/data/DB_real.db`를 기본으로 읽습니다.

### 환경변수

`.env`는 **FastAPI 프로세스의 작업 디렉터리**에서 읽습니다. 아래 실행 명령은 작업 디렉터리를 `backend/api`로 지정하는 것을 전제로 합니다. DB와 백엔드의 상대 경로도 `backend/api`를 기준으로 해석됩니다.

| 환경변수 | 기본값 | 적용 범위 |
| --- | --- | --- |
| `KAKAO_REST_API_KEY` | 빈 값 | 장소 검색과 키워드 좌표 변환에 사용합니다. 실경로 조회를 켜면 자동차·도보 경로 요청에도 사용합니다. |
| `KMA_SERVICE_KEY` | 빈 값 | 공공데이터포털의 기상청 초단기실황·초단기예보 및 기상특보 조회에 사용합니다. |
| `CORS_ORIGINS` | `["http://localhost:3000"]` | 브라우저에서 접속할 프론트엔드의 오리진을 JSON 배열로 지정합니다. |
| `HTTP_TIMEOUT_SEC` | `3.0` | FastAPI가 공유하는 외부 HTTP 클라이언트의 타임아웃입니다. 단위는 초입니다. |
| `WARNING_AREA_NAME` | `수원` | 특보 현황에서 확인할 지역명입니다. 현재 파이프라인은 설정된 한 지역의 특보 상태를 평가 대상 격자에 적용하므로, DB의 대상 지역과 맞춰야 합니다. |
| `USE_MOCK_KAKAO` | `false` | `true`이면 고정된 시연용 장소 목록을 사용합니다. 검색 결과는 여전히 DB의 카카오 ID와 대조합니다. |
| `USE_MOCK_ROUTES` | `true` | `true`이면 위치 기반 경로 추정값을 사용합니다. `false`이면 외부 경로 조회를 시도하고 실패한 항목을 추정값으로 채웁니다. |
| `USE_MOCK_KMA` | `false` | `true`이면 실황·예보와 특보 조회를 건너뜁니다. 평시 요청에서는 기상이 결측으로 처리됩니다. |
| `USE_MOCK_WARNING` | `false` | `true`이면 특보 조회의 응답을 `none`으로 고정합니다. 기상 연동이 켜져 있고 기상청 키가 설정된 경우에 적용됩니다. |
| `BACKEND_PATH` | 상위 `backend` | 추천 계산 모듈의 위치입니다. `BE_DB_PATH`가 비어 있으면 이 경로 아래 `data/DB_real.db`를 사용합니다. |
| `BE_DB_PATH` | `BACKEND_PATH/data/DB_real.db` | 상세·목록 조회와 추천이 함께 사용하는 SQLite 파일을 지정합니다. |

### 서버 배포

Linux 서버에서도 저장소의 `backend` 디렉터리 구조를 유지합니다. 앱과 추천 계산 모듈을 함께 배포하고, API 프로세스에 DB 파일 읽기 권한을 부여합니다.

```bash
cd backend/api
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

1. 서버 환경변수 또는 `backend/api/.env`에 API 키와 프론트엔드 오리진을 설정합니다. API 키는 서버에만 보관합니다.
2. 외부 서비스를 사용하는 환경에서는 `USE_MOCK_KAKAO`, `USE_MOCK_KMA`, `USE_MOCK_WARNING`을 `false`로 설정합니다. 자동차·도보 경로를 실제로 조회하려면 `USE_MOCK_ROUTES=false`를 설정합니다.
3. 공개 환경에서는 HTTPS와 접근 제어를 프록시나 API 게이트웨이에 설정합니다. FastAPI 라우트 자체에는 인증이 구성되어 있지 않으며, CORS는 브라우저 오리진을 제어합니다.
4. 배포마다 `GET /health`, `GET /api/parkings/1`, 실제 목적지의 `POST /api/recommend` 순서로 확인합니다. `/health`는 프로세스와 일부 설정만 확인하므로, DB 연결은 주차장 상세에서, 외부 연동은 추천 응답의 `meta.warnings`와 경로 출처에서 확인합니다.

이 저장소의 Vercel 배포 진입점은 `backend/index.py`입니다. `backend`를 배포 루트로 사용하는 구성에서는 `backend/requirements.txt`와 실제 DB 파일을 함께 포함합니다.

API와 MCP 접속 경로는 [API README](api/README.md)를 참고하세요. MCP는 같은 앱의 `/mcp`에서 Streamable HTTP를 지원합니다.

## API 입출력

| 메서드 및 경로 | 입력 | 반환 |
| --- | --- | --- |
| `GET /health` | 없음 | `status`, 카카오 키 설정 여부, 장소·경로 모의 모드 여부 |
| `GET /docs` | 없음 | 인터랙티브 API 명세 |
| `GET /api/parkings` | `limit` 기본 20, 범위 1~100. `offset` 기본 0, 최소 0. 또는 `ids=1,9,50`. | `parking_id` 오름차순 목록입니다. `ids`를 지정하면 최대 100개 ID를 받고, 요청 순서대로 존재하는 시설만 중복 없이 반환합니다. |
| `GET /api/parkings/{parking_id}` | 내부 주차장 ID | 주차장 1곳의 기본 정보, 시설 유형과 지도 포함값. 존재하지 않는 ID는 `404`. |
| `POST /api/recommend` | 출발지, 목적지, 선택 조건, 시연 모드 | 추천 목록, 검색·제외 후보, 판정 근거, 기상·경로 경고 |
| `/mcp` | Streamable HTTP | 추천 및 주차장 상세 조회 도구 |

목록·상세 API는 아래 DB 필드와 `kakao_ids`의 첫 번째 원소인 `kakao_id`를 반환합니다. 배열이 비어 있으면 `kakao_id`는 `null`입니다. 상세 좌표 이름은 `latitude`와 `longitude`이고, 추천 항목은 선택한 카카오 입구의 `lat`와 `lng`를 사용합니다.

### 추천 요청

```json
{
  "origin": { "lat": 37.2660, "lng": 127.0007 },
  "destination": { "lat": 37.2819, "lng": 127.0143 },
  "preferences": {
    "max_fee_per_hour": 5000,
    "max_drive_min": 20,
    "max_walk_m": 1200
  },
  "simulate_rain": false
}
```

| 필드 | 제약과 의미 |
| --- | --- |
| `origin` | 필수. WGS84 위도 `lat`는 −90~90, 경도 `lng`는 −180~180 범위입니다. |
| `destination` | 목적지 좌표입니다. 두 목적지 필드가 제공되면 좌표를 사용합니다. |
| `destination_query` | 좌표를 생략할 때 사용하는 비어 있지 않은 장소명 또는 주소입니다. 카카오 키워드 검색의 첫 결과를 사용합니다. |
| `preferences.max_fee_per_hour` | 선택. 정수 0 이상, 원/시간. `0`은 시간당 요금이 0원인 후보만 허용합니다. |
| `preferences.max_drive_min` | 선택. 정수 1 이상, 분. 현재 위치에서 주차장 입구까지의 운전시간 상한입니다. |
| `preferences.max_walk_m` | 선택. 정수 50 이상, m. 주차장 입구에서 목적지까지의 도보거리 상한입니다. |
| `simulate_rain` | 선택, 기본 `false`. `true`이면 모든 평가 격자의 실황과 향후 3시간 강수량을 각각 105 mm/h로 설정하고, 호우경보(`warning`)가 발효된 것으로 가정합니다. 실제 호우경보 때와 같은 규칙(특보 시 하천 인접·지하·주차타워 제외, 100년 빈도 지도 제외)을 적용합니다. 실제 기상이 아닌 시연용 입력이며, 응답의 `meta.warnings`에 시연 가정임이 표시됩니다. |

`preferences`나 각 상한을 생략하거나, 개별 상한에 `null`을 보내면 해당 항목에 상한을 적용하지 않습니다. 상한과 같은 값은 허용합니다.

위 JSON을 UTF-8로 `recommend_request.json`에 저장한 뒤 다음 명령으로 동작을 확인합니다.

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/api/parkings/1
curl -fsS -H 'Content-Type: application/json' --data-binary @recommend_request.json \
  http://127.0.0.1:8000/api/recommend
```

### ChatGPT 앱(MCP) 입력 검사

`/mcp`의 `recommend_parking` 도구는 추천 API를 부르기 전에 입력을 먼저 검사합니다. 이 검사는 MCP 경로에서만 적용되고, `POST /api/recommend`를 직접 호출할 때는 위의 입력 제약만 적용됩니다.

| 조건 | 처리 |
| --- | --- |
| 목적지가 수원 범위(위도 37.19~37.34, 경도 126.91~127.11) 밖 | API를 호출하지 않고 "현재 수원 지역 주차장만 지원합니다." 안내를 반환합니다. |
| 목적지 좌표가 한국 범위 밖이거나 `0,0`처럼 비정상 | API를 호출하지 않고 "목적지 위치가 올바르지 않습니다." 안내를 반환합니다. |
| 요금 상한 0원 미만, 운전시간 상한 1분 미만, 도보 상한 50m 미만 | 422 오류 대신 입력 조건을 안내하는 문장을 반환합니다. |
| 추천 가능한 주차장이 0곳 | ChatGPT가 다른 주차장을 지어내지 않도록, 조건을 바꿔 다시 검색하라는 안내를 함께 반환합니다. |
| 출발지 좌표가 비정상 | 목적지를 출발지로 대신 사용합니다. 수원 밖 출발지는 정상 입력입니다. |

### 추천 응답

다음은 위 요청과 알려진 두 후보를 사용한 **모의 연동의 응답 발췌**입니다. 호우주의보가 적용되어 팔달주차타워가 제외된 경우입니다.

```json
{
  "schema_version": "2.0",
  "status": "insufficient",
  "count": 1,
  "requested_count": 5,
  "shortfall": 4,
  "termination_reason": "max_radius_exhausted",
  "recommendations": [
    {
      "rank": 1,
      "parking_id": 1,
      "kakao_id": "20589054",
      "name": "화성행궁 주차장",
      "fee_per_hour": 2400,
      "driving_time_min": 10.3,
      "walking_distance_m": 426.0,
      "score": 55.50433239051946,
      "route_source": "estimate"
    }
  ],
  "excluded": [
    {
      "parking_id": 50,
      "stage": "risk",
      "reason_code": "river_adjacent_warning",
      "reason_codes": ["river_adjacent_warning", "parking_tower_warning"]
    }
  ],
  "meta": {
    "radius_used_m": 2000,
    "warning_level": "advisory",
    "degraded": true
  }
}
```

| 응답 필드 | 해석 |
| --- | --- |
| `schema_version` | 추천 응답 형식 버전. 현재 `"2.0"`. |
| `recommendations` | 점수순으로 최대 5곳. 시설 ID, 선택된 입구 ID와 좌표, 요금, 운전시간, 도보거리, 점수, 경로 출처, 판정 상세 `risk`를 포함합니다. |
| `top3` · `scored` · `filtered` | `top3`는 추천 결과의 상위 최대 3곳 요약입니다. `scored`는 최종 추천 최대 5곳의 요약입니다. `filtered`는 호환용 빈 배열입니다. |
| `status` · `count` · `requested_count` · `shortfall` | 추천 5곳이면 `ok`, 그보다 적으면 `insufficient`입니다. `count`는 반환 수, `requested_count`는 목표인 5, `shortfall`은 두 수의 차이입니다. |
| `searched` · `excluded` | `searched`는 탐색한 고유 카카오 장소 ID 목록과 DB 등록 여부입니다. `excluded`는 실제 제외 사유가 있는 항목으로, 단계 `stage`, 표시 문구 `reason`, 대표 사유 `reason_code`, 복수 사유 `reason_codes`를 제공합니다. |
| `excluded_counts` · `shortfall_reasons` | 제외 항목을 대표 사유별로 집계합니다. 집계 단위는 카카오 장소 ID입니다. 추천이 5곳 미만이면 제외 사유, 탐색 종료 사유, `eligible_candidates_insufficient`를 `shortfall_reasons`에 포함합니다. |
| `termination_reason` · `needs_more_candidates` | 종료 사유는 `minimum_candidates_reached`, `max_radius_exhausted`, `search_limit`, `search_failed` 중 하나입니다. HTTP 응답 시 탐색이 끝났으므로 `needs_more_candidates`는 `false`입니다. |
| `meta` | 마지막 탐색 반경 `radius_used_m`, 종료 사유 `reason`, 기상 결측·주변 검색 실패·경로 추정 등을 표시하는 `degraded`, `warnings`, 특보 상태 `warning_level`, 판정 가정 `assumptions`를 담습니다. |

입력이 유효한 추천 요청은 후보가 부족해도 `200`과 `insufficient`를 반환합니다. 목적지 키워드에 검색 결과가 없으면 `404`, 목적지 좌표 변환 중 카카오 조회가 실패하면 `502`입니다. 목적지가 빠졌거나 입력 형식·범위가 잘못되면 `422`입니다. 좌표가 이미 정해진 후의 **주변 주차장 검색 실패**는 종료 사유와 `meta.warnings`에 기록될 수 있습니다.

## 추천 및 침수 판정

```mermaid
flowchart TD
    A["목적지 확정과 호우특보 조회"] --> B["카카오 검색 · DB 대조 · 요금 필터"]
    B --> C{"시설 10곳 확보 또는 검색 종료?"}
    C -->|"아니오"| D["반경 200m 확대"]
    D --> B
    C -->|"예"| E["후보가 있으면 경로·기상 조회와 누적 평가"]
    E --> F{"적격 3곳 이상 또는 추가 후보 없음?"}
    F -->|"예"| G["시설별 최대 5곳 반환"]
    F -->|"아니오"| C
```

### 후보 검색과 점수

1. 목적지 좌표를 확정한 뒤 호우특보 상태를 확인합니다. 카카오 주차장 카테고리 `PK6`를 목적지 반경 **600m**에서 검색합니다. 카카오 장소 ID를 DB의 `kakao_ids`에 대조하고, 미등록·요금 결측·요금 상한 초과 후보를 경로 조회 전에 제외합니다.
2. 후보를 시설 기준 최대 10곳씩 모아 검색된 입구별 운전시간과 도보거리를 조회합니다. 배치가 부족하면 반경을 **200m**씩 최대 **2,000m**까지 확대합니다. 이미 확보한 미평가 후보가 있으면 먼저 사용합니다. 누적 적격 시설이 **3곳 이상**이면 탐색을 마치고, 그중 최대 **5곳**을 반환합니다. 특정 반경의 검색 응답이 45건 이상이면 검색 한도에 도달했을 가능성을 경고합니다.
3. 실제 경로 조회가 꺼져 있거나 해당 항목의 조회가 실패하면 직선거리를 바탕으로 추정합니다. 도보는 직선거리 × 1.3이고, 운전은 직선거리 × 1.4를 25 km/h로 환산한 뒤 2분을 더합니다. `driving_source`와 `walking_source`는 각각 `kakao` 또는 `estimate`를 반환합니다. 둘 중 하나라도 추정값이면 `route_source`는 `estimate`입니다.
4. 경로 조회 뒤 후보 격자별 기상을 확보합니다. 누적 후보에 운전시간·도보거리 상한과 침수 관련 제외 조건을 적용한 뒤, 통과한 입구마다 아래 점수를 계산합니다. 같은 시설에서 적격 입구가 여러 개면 점수가 가장 높은 입구를 사용합니다. 전체 순위는 점수 내림차순이며 동점이면 요금, 도보거리, 운전시간, 내부 ID 오름차순을 적용합니다. 같은 시설에서 완전히 동점인 입구는 카카오 ID 문자열 오름차순으로 정합니다.

```text
P = 시간당 요금(원), W = 도보거리(m), D = 운전시간(분)

score = (100 / 63.9) × (
    44.7 / (1 + P / 3000)
  + 11.6 / (1 + W / 400)
  +  7.6 / (1 + D / 20)
)
```

점수는 최대 100이며, 시간당 요금, 도보거리, 운전시간이 낮을수록 높습니다. 각 항목의 상대 가중치는 약 70%, 18%, 12%입니다. 침수 위험은 점수를 계산하기 전 제외 규칙에 적용합니다.

### 기상 입력과 침수지도 선택

주차장 대표점의 기상청 격자로 초단기실황·초단기예보의 강수 항목 `RN1`을 조회합니다. **현재 1시간 강수량과 다음 정시부터 3개 시간대**를 사용합니다. 시각 해석은 한국 표준시 기준입니다. `강수없음`은 0, `1mm 미만`은 0.5, 닫힌 범위는 두 끝값의 평균입니다. 그 외 단측 범위와 해석할 수 없는 값은 결측입니다.

각 시점에서 시간당 강수량과 미래 예보 누적량을 각각 기준에 대조하고, 두 결과 중 높은 빈도를 택합니다. 누적량은 첫 예보 시각부터 해당 시점까지 더하며 현재 실황은 합계에서 제외합니다. 표의 하한은 포함하고 상한은 제외합니다.

| 시나리오 재현 빈도 | 시간당 강수량 mm/h | 미래 누적 강수량 mm | 도시 / 지방하천 / 국가하천 적용 지도 |
| --- | ---: | ---: | --- |
| 기준 미만 | 60 미만 | 240 미만 | 적용 없음 |
| 30년 | 60 이상 75 미만 | 240 이상 260 미만 | 30 / — / — |
| 50년 | 75 이상 90 미만 | 260 이상 280 미만 | 50 / 50 / — |
| 80년 | 90 이상 105 미만 | 280 이상 310 미만 | 80 / 80 / — |
| 100년 | 105 이상 120 미만 | 310 이상 340 미만 | 100 / 100 / 100 |
| 200년 | 120 이상 135 미만 | 340 이상 370 미만 | 100 / 200 / 200 |
| 500년 | 135 이상 | 370 이상 | 500 / 500 / 500 |

지도 종류별로 선택한 시나리오 이하의 가장 높은 제공 빈도를 사용합니다. 전체 시점에서 실제 적용된 지도들을 모두 검사하며, **그중 하나라도 포함값이 1이면 제외**합니다. 적용할 빈도가 없는 지도 종류는 `not_applicable`입니다. 예를 들어 200년 시나리오의 도시 침수 판정에는 제공된 100년 빈도 도시침수지도를 사용합니다.

### 제외 순서와 판정 근거

요금과 경로 필터를 통과한 후보에 아래 순서로 침수 관련 조건을 적용합니다.

| 순서 | 조건 | 제외 사유 코드 |
| --- | --- | --- |
| 1 | 지역 특보가 `advisory`(호우주의보) 또는 `warning`(호우경보)이고, 하천 인접·지하·주차타워 중 해당 사항이 있음 | `river_adjacent_warning`, `underground_warning`, `parking_tower_warning` |
| 2 | 하천 인접 여부가 확인되지 않음 | `near_river_unavailable` |
| 3 | 하천 인접이며 특보 상태가 결측 또는 `unknown` | `warning_unavailable` |
| 4 | 현재 실황 또는 미래 3개 시간대 중 필수 강수량이 결측 | `weather_unavailable` |
| 5 | 적용 지도 중 대표점이 침수 구역에 포함되거나 필요한 포함값이 결측 | `urban_flood_map`, `local_river_flood_map`, `national_river_flood_map`, `flood_map_unavailable` |

특보 필터는 강수량 누락과 관계없이 우선 적용합니다. 하천 인접과 시설 유형에 모두 해당하면 `river_adjacent_warning`을 대표 사유로 쓰고, 시설 유형 사유도 `reason_codes`에 남깁니다. 지도 평가는 도시·지방하천·국가하천 순서로 사유를 기록합니다. 기타 후보 제외 코드는 `db_unregistered`, `fee_per_hour_missing`, `fee_per_hour_limit`, `driving_time_min_missing`, `driving_time_min_limit`, `walking_distance_m_missing`, `walking_distance_m_limit`, `same_parking_alias`입니다.

| `risk` 필드 | 읽는 법 |
| --- | --- |
| `status` · `grade` · `excluded` | `evaluated / neutral / false`는 현재 규칙을 통과했음을 뜻합니다. 제외된 후보의 위험 평가에는 `excluded / excluded / true`가 담깁니다. 요금·경로 등에서 먼저 제외되면 `risk`가 `null`일 수 있습니다. |
| `reason` · `reason_code` · `reason_codes` · `message` | 통과 시 `reason`은 `below_threshold` 또는 `no_exclusion`입니다. 제외 시 대표 코드와 복수 코드, 판정 설명을 제공합니다. |
| `scenario_years` · `maps` | 전체 시점의 최고 시나리오와 지도별 요약입니다. 지도 상태는 `checked`, `missing`, `not_applicable`이고 `included`는 `0`, `1` 또는 `null`입니다. |
| `timeline` · `map_evaluations` | 시간대별 강수량, 누적량, 적용 시나리오와 실제 검사한 모든 지도 종류·빈도·포함값입니다. `timeline.hour=0`은 실황, 1~3은 미래 예보 시간대입니다. |
| `warning_level` · `warning_metadata` | 특보 상태와 제공된 지역·출처·발효 시각 등입니다. `none`은 특보 없음, `unknown`은 확인되지 않은 상태입니다. |
| `weather_metadata` · `missing_kind` · `skipped` | 기상 출처, 결측 유형 `all` 또는 `partial`, 우선 제외로 생략된 `weather`·`maps` 검사를 보여줍니다. |
| `window_h` · `temporary_thresholds` | 미래 판정 창 `3`시간과 프로젝트의 임시 임계값 사용 여부입니다. |

기상 원문 `raw_values`는 서버 내부 진단용으로 유지합니다. HTTP 응답에서는 `timeline`과 `meta.warnings`를 확인합니다. 경고는 평가한 여러 격자에서 모으므로, 일부 추천 항목의 기상값이 정상이어도 다른 격자의 누락 경고가 함께 반환될 수 있습니다.

## 주차장 DB

SQLite의 `parking` 테이블은 **시설 한 곳당 한 행, 25개 컬럼**으로 구성됩니다. 같은 시설의 여러 카카오 장소 ID는 `kakao_ids` 배열에 저장합니다. `real_parking.csv`는 사람이 데이터를 열람할 수 있도록 둔 참고 파일입니다. CLI로 CSV를 가져올 때는 UTF-8과 고정된 헤더 순서를 사용합니다. 결측을 허용하는 컬럼은 CSV에서 빈칸이나 `NULL`로, HTTP JSON에서는 `null`로 나타냅니다. [SQLite 스키마](schema.sql) · [참고 CSV](data/real_parking.csv) · [실제 DB](data/DB_real.db)

### 식별·위치·운영 컬럼

| 컬럼 | SQLite 타입 | 값과 해석 |
| --- | --- | --- |
| `parking_id` | `INTEGER PRIMARY KEY` | 양의 내부 시설 ID. 현재 DB는 1~164를 사용합니다. |
| `kakao_ids` | `TEXT NOT NULL` | 카카오 장소 ID를 문자열로 담은 JSON 배열. 기본값 `[]`는 확인된 ID가 없음을 뜻합니다. CSV 가져오기에서 행 안과 시설 간의 중복 ID를 검사합니다. |
| `name` | `TEXT NOT NULL` | DB에 등록한 시설명. 빈 이름은 허용하지 않습니다. |
| `address` | `TEXT` | 등록 주소. `NULL`은 미확인입니다. |
| `latitude` | `REAL` | DB 대표점의 WGS84 위도, 도 단위. 범위 −90~90. |
| `longitude` | `REAL` | DB 대표점의 WGS84 경도, 도 단위. 범위 −180~180. |
| `fee_per_hour` | `INTEGER` | 0 이상의 시간당 기준 요금, 원 단위. `0`은 기록된 조건에서 무료, `NULL`은 기준 요금 미확인입니다. |
| `capacity` | `INTEGER` | 등록·공개된 총 주차면 수. `NULL`은 미확인입니다. 조회 시각에 관계없이 같은 값을 반환합니다. |
| `kma_nx` | `INTEGER` | 대표점에 대응하는 기상청 격자 X, 양의 정수. |
| `kma_ny` | `INTEGER` | 대표점에 대응하는 기상청 격자 Y, 양의 정수. |
| `near_river` | `INTEGER` | `1`은 하천 인접으로 검토된 시설, `0`은 인접으로 표시하지 않은 시설, `NULL`은 판단 자료가 없는 시설입니다. |
| `facility_type` | `TEXT NOT NULL` | 주차공간의 구조 분류. 확인 전 기본값은 `unknown`입니다. |

좌표와 기상 격자는 각각 두 값을 함께 저장하거나 둘 다 `NULL`로 둡니다. 요금은 추가 요율을 시간당 금액으로 환산한 값입니다. 최초 무료시간·기본요금 등은 대조표에서 확인할 수 있습니다. 개방 시간이 지정된 무료 시설의 `0`은 해당 개방 시간 기준이며, 추천은 그 시간대의 운영 여부를 확인하는 절차 없이 저장된 요금으로 계산합니다. [조사 및 요금 근거](data/FINAL_DB_REVIEW.md)

| `facility_type` 값 | DB에서의 의미 |
| --- | --- |
| `underground` | 지하 주차공간이 확인된 시설. |
| `parking_tower` | 주차타워 또는 주차 전용 독립 다층 건물. 현재 DB에 13곳이 등록돼 있습니다. 목록·상세 API에서는 호환용 값 `parking_building`으로 반환합니다. |
| `parking_building` | 일반 지상건물에 부설된 주차공간. |
| `outdoor_open` | 지붕 없는 야외 주차공간. |
| `outdoor_covered` | 지붕 있는 야외 주차공간. |
| `unknown` | 시설 구조 미확인. |

복합 시설의 단일 분류에는 지하를 우선 적용합니다. 지하가 확인되지 않은 경우 확인되지 않은 구역이 있으면 `unknown`을 사용하며, 구역을 확인할 수 있으면 지붕 없는 야외, 지붕 있는 야외, 주차타워, 일반 지상건물 순으로 적용합니다.

### 지도 포함값 13개

지도 컬럼의 접미사 `30y`, `50y` 등은 자료의 재현 빈도입니다. 각 값은 `INTEGER`이며, 처리 기준은 세 지도 종류에 공통입니다.

| 컬럼 | 지도 | 재현 빈도 |
| --- | --- | ---: |
| `urban_flood_30y` | 도시침수 | 30년 |
| `urban_flood_50y` | 도시침수 | 50년 |
| `urban_flood_80y` | 도시침수 | 80년 |
| `urban_flood_100y` | 도시침수 | 100년 |
| `urban_flood_500y` | 도시침수 | 500년 |
| `local_river_flood_50y` | 지방하천 홍수위험 | 50년 |
| `local_river_flood_80y` | 지방하천 홍수위험 | 80년 |
| `local_river_flood_100y` | 지방하천 홍수위험 | 100년 |
| `local_river_flood_200y` | 지방하천 홍수위험 | 200년 |
| `local_river_flood_500y` | 지방하천 홍수위험 | 500년 |
| `national_river_flood_100y` | 국가하천 홍수위험 | 100년 |
| `national_river_flood_200y` | 국가하천 홍수위험 | 200년 |
| `national_river_flood_500y` | 국가하천 홍수위험 | 500년 |

- **`1`**은 주차장 대표점이 해당 빈도의 침수 도형 내부 또는 경계에 포함됨을 뜻합니다.
- **`0`**은 적용한 범위 가정에서 대표점이 도형에 포함되지 않았거나, 해당 구의 국가하천 지도를 0으로 처리한 프로젝트 가정을 뜻합니다. 장안구·팔달구·영통구의 국가하천 100·200·500년 값에는 이 가정이 적용됐습니다.
- **`NULL`**은 대표점·지도 자료 미확보 등으로 값을 확인할 수 없음을 뜻합니다. 추천 시 해당 판정값이 필요한 경우 `flood_map_unavailable`로 제외합니다.

침수 관련 DB 값은 **지도상 대표점 포함 여부**입니다. 분석에 사용한 원본 지도 압축파일은 `backend/지도/`에 있습니다.

### 등록 데이터 현황

| 구 | 등록 주차장 |
| --- | ---: |
| 팔달구 | 59 |
| 권선구 | 26 |
| 영통구 | 41 |
| 장안구 | 38 |
| 합계 | 164 |

시간당 요금은 164곳 모두 기록했고 총 주차면 수는 121곳에 기록했습니다. 하천 인접은 19곳이 `1`입니다. 내부 ID를 재부여하기 전의 ID, 카카오 장소 링크, 조사 출처, 운영 조건과 제외 이력은 [후보 대조표](data/FINAL_DB_REVIEW.md)에서 확인할 수 있습니다.

## 오프라인 실행 및 데이터 관리

코어 계산은 `backend`에서 외부 API 키 없이 실행할 수 있습니다.

```bash
python cli.py example --input my_request.json
```

입력 JSON의 좌표 키는 `lon`·`lat`이며, 후보 경로와 격자별 기상을 직접 제공합니다. 다음 예제는 `DB_real.db`의 화성행궁 주차장 하나를 평가합니다.

```json
{
  "current": { "lon": 127.0007, "lat": 37.2660 },
  "destination": { "lon": 127.0143, "lat": 37.2819 },
  "limits": {
    "fee_per_hour": 5000,
    "driving_time_min": 20,
    "walking_distance_m": 1200
  },
  "candidates": [
    { "kakao_id": "20589054", "driving_time_min": 10.3, "walking_distance_m": 426 }
  ],
  "weather_by_grid": [
    {
      "nx": 61,
      "ny": 121,
      "weather": { "current_mm_h": 0, "forecast_mm_h": [0, 0, 0], "warning_level": "none" }
    }
  ]
}
```

입력 파일은 UTF-8로 저장합니다. `weather_by_grid`의 격자는 중복 없이 입력합니다. 예보 배열은 3칸 또는 호환용 6칸을 받으며, 6칸이면 처음 3칸을 사용합니다. 요금은 DB에서 읽습니다. 코어 함수 `score_candidates`는 전달된 후보의 순위, 탈락 사유, 적격 시설 수와 `needs_more_candidates`를 반환합니다. 검색 반경 확대는 이 값을 사용하는 FastAPI의 역할입니다. 예제의 결과는 `count=1`, `requested_count=5`, `status="insufficient"`입니다.

| 명령 | 실행 시 효과 |
| --- | --- |
| `python cli.py init-real` | `data/DB_real.db`가 없으면 생성합니다. 신규 DB에 테이블을 준비하는 명령입니다. |
| `python cli.py import-csv my_parking.csv` | CSV 행을 `DB_real.db`에 `parking_id` 기준으로 추가하거나 갱신합니다. |

서버의 `BE_DB_PATH`는 HTTP 요청이 읽는 파일을 바꿉니다. CLI는 `config.py`의 `DB_real` 경로를 사용합니다.

### 테스트

테스트는 `backend` 기준으로 실행합니다. 실제 시설 조회에는 `DB_real.db`를 읽기 전용으로 사용하고, 조건을 바꿔 가며 평가하는 단위 테스트는 메모리의 후보 데이터를 사용합니다. API 통합 테스트는 카카오·기상청 응답을 모의 처리합니다.

```bash
python -m pip install -r api/requirements.txt
python -m unittest discover -s tests -v
```

| 주요 경로 | 역할 |
| --- | --- |
| `api/app/pipeline/be_pipeline.py` | 검색 반경과 배치 관리, 외부 조회, API 응답 구성 |
| `score_candidates.py` | 후보 제한, DB 매칭, 동일 시설 입구 통합, 점수 정렬 |
| `evaluate_risk.py` · `risk_rules.py` | 호우특보 필터, 강수 임계값, 침수지도 사용과 판정 근거 |
| `database.py` · `schema.sql` | SQLite 연결과 조회, CSV 검증·적재, 저장 제약 |
