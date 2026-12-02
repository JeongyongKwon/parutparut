from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import parkings, recommend
from app.core.config import settings
from mcp_server.server import mcp, set_asgi_app
from mcp_server.map_page import router as map_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 외부 API 호출용 HTTP 클라이언트를 앱 시작 시 하나만 만들어 재사용한다.
    app.state.http = httpx.AsyncClient(timeout=settings.http_timeout_sec)
    # 붙여 둔 MCP 앱의 세션 관리자도 같이 시작·종료해야 /mcp가 동작한다.
    async with mcp.session_manager.run():
        yield
    await app.state.http.aclose()


app = FastAPI(title="파릇파릇 API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(recommend.router)
app.include_router(parkings.router)
app.include_router(map_router)

# 침수지도 조회 API. 이 라우터를 못 불러와도 추천·MCP 서비스는 그대로 동작하도록 따로 등록한다.
try:
    from app.api import flood_overlays
    app.include_router(flood_overlays.router)
except Exception:
    import logging
    logging.getLogger(__name__).exception("flood_overlays router not registered")


@app.get("/health")
async def health():
    """서버 상태 확인. 키 값은 절대 응답에 넣지 않는다."""
    return {
        "status": "ok",
        "kakao_key_configured": bool(settings.kakao_rest_api_key),
        "mock": {
            "kakao": settings.use_mock_kakao,
            "routes": settings.use_mock_routes,
        },
    }

# MCP 서버(ChatGPT Apps용)를 같은 앱의 /mcp 경로에 붙인다. 다른 경로보다 파일 맨 끝에서 붙여야 /api, /health가 먼저 매칭된다.
set_asgi_app(app)
app.mount("/", mcp.streamable_http_app())
