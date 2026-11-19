# 파릇파릇 API

`backend/api`에서 실행합니다. 프로젝트 전체 설명은 [루트 README](../../README.md)를 봅니다.

```powershell
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

`.env`에 `KAKAO_REST_API_KEY`와 `KMA_SERVICE_KEY`를 입력합니다. 기본 DB는 상위 백엔드의 `data/DB_real.db`입니다. 다른 DB를 사용하려면 `BE_DB_PATH`를 설정합니다. 상대 경로는 `backend/api` 기준입니다. `USE_MOCK_ROUTES=false`로 설정하면 실제 경로 API를 호출합니다.

- `GET /health` 및 `GET /docs`
- `GET /api/parkings` 및 `GET /api/parkings/{parking_id}`
- `POST /api/recommend`
- MCP: `/mcp` (Streamable HTTP)

추천 응답의 `requested_count`는 목표 개수인 5, `recommendations`는 실제 추천 최대 5곳, `top3`는 첫 화면용으로 그중 상위 최대 3곳입니다.

추천 규칙과 데이터 근거는 [백엔드 README](../README.md)에 있습니다.
