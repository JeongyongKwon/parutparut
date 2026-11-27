"""ChatGPT Apps 위젯 연결(MCP 리소스·도구 meta·structuredContent) 테스트. 외부 통신 없음."""
import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
from mcp.shared.memory import create_connected_server_and_client_session

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "api"))
from mcp_server import server  # noqa: E402

WIDGET_FILE = ROOT / "api" / "mcp_server" / "widget" / "parking.html"


def fake_api(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/api/recommend":
        return httpx.Response(200, json={"status": "ok", "count": 0, "recommendations": [], "excluded": [],
                                         "meta": {"warning_level": "none"}})
    return httpx.Response(200, json={"parking_id": 1, "name": "A", "facility_type": "underground"})


def fake_client():
    return httpx.AsyncClient(transport=httpx.MockTransport(fake_api), base_url="http://app")


def run(coro_fn):
    async def go():
        async with create_connected_server_and_client_session(server.mcp._mcp_server) as s:
            return await coro_fn(s)
    return asyncio.run(go())


class WidgetTests(unittest.TestCase):
    def test_widget_resource_serves_html_with_map_origin(self):
        # 지도는 MAP_ORIGIN의 /map-embed 페이지를 iframe으로 띄운다. 위젯에는 그 주소만 채우고 키는 넣지 않는다.
        async def f(s):
            res = (await s.list_resources()).resources
            r = next(r for r in res if str(r.uri) == server.WIDGET_URI)
            body = await s.read_resource(r.uri)
            return r.mimeType, body.contents[0].text, (r.meta or {}).get("openai/widgetCSP")
        mime, text, csp = run(f)
        self.assertEqual(mime, "text/html+skybridge")
        self.assertEqual(text, WIDGET_FILE.read_text(encoding="utf-8").replace("__MAP_ORIGIN__", server.MAP_ORIGIN))
        self.assertNotIn("__KAKAO_JS_KEY__", text)
        self.assertIn(server.MAP_ORIGIN, csp["frame_domains"])

    def test_server_info_has_app_icon(self):
        icons = server.mcp._mcp_server.create_initialization_options().icons
        self.assertEqual(icons[0].src, f"{server.MAP_ORIGIN}/icon.png")
        self.assertEqual(icons[0].mimeType, "image/png")

    def test_tools_are_linked_to_widget(self):
        async def f(s):
            return {t.name: t.meta or {} for t in (await s.list_tools()).tools}
        meta = run(f)
        self.assertEqual(meta["recommend_parking"]["openai/outputTemplate"], server.WIDGET_URI)
        self.assertTrue(meta["get_parking"]["openai/widgetAccessible"])

    def test_recommend_returns_structured_content_for_widget(self):
        async def f(s):
            return await s.call_tool("recommend_parking", {
                "destination_lat": 37.28, "destination_lng": 127.0,
                "destination_name": "화서시장", "simulate_rain": True})
        with patch.object(server, "_api_client", fake_client):
            out = run(f).structuredContent
        self.assertEqual(out["destination"], {"name": "화서시장", "lat": 37.28, "lng": 127.0})
        self.assertTrue(out["simulated_rain"])

    def test_get_parking_returns_structured_content(self):
        async def f(s):
            return await s.call_tool("get_parking", {"parking_id": 1})
        with patch.object(server, "_api_client", fake_client):
            out = run(f).structuredContent
        self.assertEqual(out["facility_type"], "underground")


if __name__ == "__main__":
    unittest.main()
