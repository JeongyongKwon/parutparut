# MCP 서버 (초안)

FastAPI 추천 API를 ChatGPT Apps 등 MCP 클라이언트가 도구로 부를 수 있게 감싼 서버입니다. 판정 로직은 FastAPI가 하고, 여기서는 응답을 줄여서 전달합니다.

## 도구
- `recommend_parking`: 목적지 좌표(+ 선택 조건) → 추천 최대 5곳, 제외된 주차장과 사유, 호우특보 상태, 임시 가정, 고지문
- `get_parking`: 주차장 1곳 기본 정보

## 로컬 실행
1. FastAPI 서버를 먼저 켭니다 (`uvicorn app.main:app --reload`, 포트 8000).
2. 새 터미널(`backend\api` 폴더)에서:
   ```
   pip install -r requirements-mcp.txt   (mcp 2.x는 FastMCP 이름이 바뀌어 호환되지 않으므로 mcp<2로 고정)
   python -m mcp_server.server
   ```
3. MCP 서버 주소: `http://127.0.0.1:8001/mcp`
4. 동작 확인(권장): MCP Inspector — `npx @modelcontextprotocol/inspector` 에서 위 주소 연결 후 도구 호출

## 환경변수 (모두 선택, 키 값 없음)
- `API_BASE_URL` (기본 `http://127.0.0.1:8000`) — 배포 후 FastAPI 주소로 변경
- `MCP_HOST`, `MCP_PORT` (기본 127.0.0.1 / 8001)

## ChatGPT Apps 연결 시 필요한 것 (미검증)
- 공개 HTTPS 주소(배포 또는 터널). Apps 쪽 등록 절차와 요건은 OpenAI 문서 기준으로 확인이 필요합니다.
- 인증 방식 결정(현재 초안은 인증 없음 → 공개 배포 전 반드시 추가).

## 알려진 한계
- 실제 MCP 연결과 Apps 등록은 아직 시험하지 못했습니다(초안).
- `/api/recommend` 호출은 카카오 API를 사용하므로 테스트는 필요한 만큼만 하세요.
