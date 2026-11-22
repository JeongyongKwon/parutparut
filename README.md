# 파릇파릇 — 침수 위험을 반영한 수원시 주차장 추천

목적지 근처 주차장을 요금·운전시간·도보거리와 **침수 위험(침수지도·호우특보·강수 예보)** 을 함께 보고 추천합니다.
구성은 세 가지입니다. FastAPI 백엔드, ChatGPT Apps용 MCP 서버(같은 앱의 `/mcp`), Next.js 프론트입니다.

## 폴더 구조

```
backend/
  api/                  FastAPI 앱(app/), MCP 서버(mcp_server/)
  score_candidates.py   추천 점수 계산
  evaluate_risk.py      침수 위험 판정(제외 규칙)
  database.py           DB 조회·입력
  data/DB_real.db       주차장 DB (수원시 132곳)
  data/DB_demo.db       테스트·재생성용 DB (현재 DB_real.db와 내용 동일)
  index.py              Vercel 배포 진입점
  README.md             추천 규칙과 데이터 근거 (자세한 설명)
frontend/               Next.js
```

## 실행 방법 (로컬, Windows PowerShell)

백엔드 (`backend\api` 폴더에서):

```powershell
pip install -r requirements.txt
copy .env.example .env      # .env를 열어 키를 직접 입력한다 (Git에 올리지 않는다)
uvicorn app.main:app --reload
```

- 상태 확인: http://127.0.0.1:8000/health
- API 문서(Swagger): http://127.0.0.1:8000/docs
- MCP: http://127.0.0.1:8000/mcp (Streamable HTTP)

프론트 (`frontend` 폴더에서): `npm install` → `npm run dev` → http://localhost:3000

## 환경변수 (이름만. 값은 `.env` 또는 Vercel 환경변수에 직접 입력)

| 이름 | 용도 |
|---|---|
| `KAKAO_REST_API_KEY` | 카카오 로컬·길찾기 (서버 전용) |
| `KMA_SERVICE_KEY` | 기상청 예보·특보 (공공데이터포털 Decoding 키, 서버 전용) |
| `USE_MOCK_KAKAO`, `USE_MOCK_ROUTES`, `USE_MOCK_KMA`, `USE_MOCK_WARNING` | 외부 API 대신 가짜 응답 사용 |
| `WARNING_AREA_NAME` | 호우특보 조회 지역 (`수원`) |
| `CORS_ORIGINS` | 프론트 주소 목록 (JSON 형식) |
| `MCP_ALLOWED_HOSTS` | `/mcp`를 호출할 수 있는 배포 주소(호스트 이름만, 쉼표로 여러 개) |
| `BE_DB_PATH` | 다른 DB 파일을 쓸 때만 설정. 비우면 `backend/data/DB_real.db` |

키는 코드·채팅·Git에 쓰지 않습니다.

## API

### `POST /api/recommend`

요청 예:

```json
{
  "origin": {"lat": 37.2660, "lng": 127.0007},
  "destination": {"lat": 37.2819, "lng": 127.0143},
  "preferences": {"max_fee_per_hour": 5000, "max_drive_min": 20, "max_walk_m": 800},
  "simulate_rain": false
}
```

- `preferences`의 각 값은 선택이며 생략하면 제한이 없습니다.
- `simulate_rain: true`는 시연용으로 호우를 가정합니다(실제 기상이 아닙니다).

응답의 주요 항목은 이렇습니다.

| 항목 | 내용 |
|---|---|
| `recommendations` | 추천 최대 5곳(점수순) |
| `top3` | 첫 화면용으로 그중 상위 최대 3곳 |
| `excluded` | 제외된 곳과 사유(`reason_code`, 한국어 메시지) |
| `excluded_counts` | 사유별 제외 수 |
| `meta` | 경고·가정 |

전체 필드는 Swagger(`/docs`)와 [백엔드 README](backend/README.md)를 봅니다.

### `GET /api/parkings`, `GET /api/parkings/{parking_id}`

주차장 목록·상세(이름, 주소, 좌표, 시간당 요금, 수용 대수, 시설 형태, 하천 인접 여부, 침수지도 포함 값).

### `GET /health`

서버 상태. 키 값은 응답에 포함하지 않습니다.

## MCP 서버 (ChatGPT Apps)

같은 앱의 `/mcp`에서 도구 2개를 제공합니다. 요청마다 독립적으로 처리하는 방식(stateless)입니다.

| 도구 | 입력 | 설명 |
|---|---|---|
| `recommend_parking` | `destination_lat`, `destination_lng`(필수), `origin_lat`, `origin_lng`, `max_fee_per_hour`, `max_drive_min`, `max_walk_m`, `simulate_rain`, `destination_name` | 침수 위험을 반영한 추천. 추천, 제외와 사유, 평가하지 못한 주차장(`not_evaluated`), 호우특보 상태(`rain_warning`), 임시 가정(`notes`), `disclaimer`를 함께 돌려줍니다 |
| `get_parking` | `parking_id` | 주차장 1곳의 기본 정보 |

- `recommend_parking` 결과는 ChatGPT 안에서 위젯으로 표시됩니다(디자인 기준: Figma 와이어프레임 Widget-ready v3). HTML은 `backend/api/mcp_server/widget/parking.html` 한 파일이고, MCP 리소스 `ui://widget/parking-v2.html`(`text/html+skybridge`)로 제공됩니다.
  - 인라인: 추천(기본 3곳, 더보기 5곳), 제외, 평가하지 못함, 참고·가정, 고지문. 호우특보 배지는 상단.
  - 지도에서 비교: 전체화면으로 전환해 Leaflet + OpenStreetMap 지도와 목록을 함께 보여줍니다(이때만 `unpkg.com`, `tile.openstreetmap.org`를 불러옵니다).
  - 추천 항목을 누르면 위젯이 `get_parking`을 호출해 주소·시설 형태·수용 대수를 보여줍니다.
  - 제목의 목적지 이름은 `recommend_parking`의 `destination_name`(선택)을 씁니다.
  - HTML을 고치면 ChatGPT 캐시 때문에 `server.py`의 `WIDGET_URI` 버전을 올립니다. 파일을 브라우저에서 바로 열면 예시 데이터로 미리보기가 나옵니다.
- 로컬 시험은 Inspector(`npx @modelcontextprotocol/inspector`)에서 Streamable HTTP, `http://127.0.0.1:8000/mcp`로 연결합니다.
- ChatGPT에서 쓰려면 공개 HTTPS 주소가 필요합니다(배포 후). 배포한 주소의 호스트 이름을 `MCP_ALLOWED_HOSTS`에 넣어야 합니다.
- 응답에서 "안전하다"고 단정하지 않도록 서버 지침과 `disclaimer`에 명시되어 있습니다.
- 앱 안에서 따로 실행하는 방식(`python -m mcp_server.server`, 8001 포트)도 남아 있으며 `API_BASE_URL`이 필요합니다.

## 판정 흐름

1. **후보**: 카카오 검색 결과를 DB와 대조합니다. DB에 없는 곳은 `not_evaluated`로 따로 표시합니다(위험하다는 뜻이 아닙니다).
2. **사전 필터**: 요금, 운전시간, 도보거리 상한을 적용합니다.
3. **호우특보가 우선**합니다. 특보(주의보·경보) 단계이면 하천 인접(`near_river = 1`), 지하(`underground`), 주차타워(`parking_tower`)를 제외합니다.
4. **기상 예보**: 현재와 향후 3시간 강수량으로 임시 빈도를 고르고, 그 빈도의 침수지도(도시·지방하천·국가하천)에 포함된 곳을 제외합니다. 예보가 없으면 `weather_unavailable`로 제외합니다.
5. **점수**: 제외되지 않은 곳을 점수순으로 최대 5곳 추천합니다.

제외 사유 코드와 계산 방식의 자세한 내용은 [백엔드 README](backend/README.md)를 봅니다.

## 데이터와 한계 (꼭 읽을 것)

- 위험 판정 임계값(시간당·누적 강수량)과 점수 가중치는 **임시값**이며 전문가 확인 전입니다.
- 침수지도 포함 여부는 주차장 **대표점 기준**입니다. 시설 전체의 침수 여부를 보장하지 않습니다.
- 하천 인접 여부와 시설 형태는 DB의 검토값을 쓰며, 일부는 팀의 가정값입니다. 근거는 `backend/data/FINAL_DB_REVIEW.md`에 있습니다.
- 수용 대수는 일부(24곳)가 비어 있습니다.
- 경로(운전시간·도보거리)는 일부가 추정값입니다(`route_is_estimate`).
- 이 결과는 참고 정보이며 주차장의 안전을 보증하지 않습니다. 실제 호우 시에는 기상청 특보와 현장 안내를 우선합니다.

## 배포 (Vercel)

같은 저장소를 두 프로젝트로 가져옵니다. 둘 다 `main` 브랜치에서 배포합니다.

| 프로젝트 | Root Directory | 비고 |
|---|---|---|
| 프론트 | `frontend` | Next.js |
| 백엔드 | `backend` | `index.py`가 `backend/api`의 앱을 불러옵니다. DB와 추천 코드가 `backend` 안에 있어서 `backend/api`가 아니라 `backend`여야 합니다 |

환경변수는 위 표의 값을 Vercel 프로젝트 설정에 직접 입력합니다. `KMA_SERVICE_KEY`는 Sensitive로 저장하고, `MCP_ALLOWED_HOSTS`에는 배포된 백엔드 주소의 호스트 이름만 넣습니다.

## 팀

파릇파릇 팀: BE, FE·MCP, UI·UX.
