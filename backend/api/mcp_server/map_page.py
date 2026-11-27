"""카카오 지도 iframe 페이지. 위젯(ChatGPT 안)은 앱마다 주소가 달라 카카오에 등록할 수 없으므로,
이미 등록된 배포 주소의 /map-embed 를 위젯이 iframe으로 불러온다. 키는 서버가 환경변수에서 채운다."""
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse

from app.core.config import settings

router = APIRouter()


@router.get("/map-embed", include_in_schema=False)
def map_embed() -> HTMLResponse:
    html = (Path(__file__).parent / "widget" / "map.html").read_text(encoding="utf-8")
    return HTMLResponse(html.replace("__KAKAO_JS_KEY__", settings.kakao_js_key), headers={"Cache-Control": "no-store"})


# 앱 아이콘. MCP 서버 정보(icons)와 브라우저 탭(favicon)이 이 주소를 쓴다.
_STATIC = Path(__file__).parent / "static"


@router.get("/icon.png", include_in_schema=False)
def icon() -> FileResponse:
    return FileResponse(_STATIC / "icon.png", media_type="image/png", headers={"Cache-Control": "public, max-age=86400"})


@router.get("/favicon.ico", include_in_schema=False)
def favicon() -> FileResponse:
    return FileResponse(_STATIC / "favicon.png", media_type="image/png", headers={"Cache-Control": "public, max-age=86400"})
