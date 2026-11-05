from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import parkings, recommend
from app.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 외부 API 호출용 HTTP 클라이언트를 앱 시작 시 하나만 만들어 재사용한다.
    app.state.http = httpx.AsyncClient(timeout=settings.http_timeout_sec)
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
