"""CamilleLand MCP Server 离线单元测试（httpx.MockTransport，不依赖真机与运行中的服务）。"""

import asyncio
import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from island.core.demo import make_demo_png
from island.mcp_server import IslandClient, build_server


from mcp.server.mcpserver.exceptions import ToolError as _ToolErr2

try:
    from mcp.server.fastmcp.exceptions import ToolError as _ToolErr
except ImportError:
    _ToolErr = _ToolErr2


def run_tool(srv, name: str, args: dict | None = None):
    try:
        res = asyncio.run(srv.call_tool(name, args or {}))
    except (_ToolErr, _ToolErr2) as exc:
        raise ToolFailure(str(exc)) from exc
    if getattr(res, "is_error", False):
        text = "".join(getattr(b, "text", "") for b in res.content)
        raise ToolFailure(f"tool {name} failed: {text}")
    return res


class ToolFailure(RuntimeError):
    pass


def tool_json(res) -> object:
    texts = [b.text for b in res.content if getattr(b, "type", "") == "text"]
    return json.loads("".join(texts))


class FakeBackend:
    def __init__(self):
        self.routes = {}
        self.calls = []

    def on(self, method: str, path: str, handler):
        self.routes[(method, path)] = handler
        return self

    def handler(self, request: httpx.Request) -> httpx.Response:
        body = None
        if request.content:
            body = json.loads(request.content.decode("utf-8"))
        self.calls.append((request.method, request.url.path, dict(request.url.params), body))
        key = (request.method, request.url.path)
        if key not in self.routes:
            return httpx.Response(404, json={"detail": f"mock 未注册路由 {key}"})
        out = self.routes[key](request, body, dict(request.url.params))
        if isinstance(out, httpx.Response):
            return out
        if isinstance(out, (bytes, bytearray)):
            return httpx.Response(200, content=bytes(out))
        return httpx.Response(200, json=out)


class TestMCPServer(unittest.TestCase):
    def setUp(self):
        self.backend = FakeBackend()
        self.client = IslandClient(base_url="http://127.0.0.1:18765", transport=httpx.MockTransport(self.backend.handler))
        self.srv = build_server(self.client)

    def tearDown(self):
        self.client.close()

    def test_01_tools_registered_with_valid_schemas(self):
        tools = asyncio.run(self.srv.list_tools())
        names = [t.name for t in tools]
        self.assertEqual(len(names), 24, f"工具数量应为 24，实际 {len(names)}: {names}")
        self.assertEqual(len(set(names)), 24)
        expected = {
            "get_health", "list_devices", "env_check", "frida_server_status", "control_frida_server",
            "wireless_adb", "list_packages", "manage_permissions", "inject_gadget", "gadget_job_status",
            "start_session", "get_session", "list_sessions", "stop_session", "mark_agreed",
            "set_session_modules", "rules_config", "get_screen", "tap_screen", "press_key",
            "query_events", "get_event_detail", "add_custom_hook", "export_report",
        }
        self.assertEqual(set(names), expected)
        for t in tools:
            self.assertTrue(t.description, f"{t.name} 缺少 description")
            schema = t.input_schema if hasattr(t, "input_schema") else t.inputSchema
            self.assertEqual(schema["type"], "object")

    def test_02_query_events_filters_and_compacts(self):
        long_stack = "\n".join(f" at com.example.Class{m}(File.java:{m})" for m in range(30))
        events = [
            {"id": 1, "ts_ms": 1000, "module": "system", "action": "getImei", "messages": "x" * 500,
             "arg": "861234567890123", "stacks": long_stack, "subject": "APP本身", "is_third_party": False,
             "verdict_level": "high", "rules": ["R1"], "agreed": 0, "count": 1, "screenshot": "a.png"},
            {"id": 2, "ts_ms": 1001, "module": "location", "action": "getLastKnownLocation", "messages": "loc",
             "arg": "lng=113", "stacks": long_stack, "subject": "高德SDK", "is_third_party": True,
             "verdict_level": "medium", "rules": ["R2"], "agreed": 0, "count": 2, "screenshot": ""},
            {"id": 3, "ts_ms": 1002, "module": "system", "action": "getAndroidId", "messages": "ok",
             "arg": "abc", "stacks": long_stack, "subject": "APP本身", "is_third_party": False,
             "verdict_level": "high", "rules": ["R1"], "agreed": 1, "count": 1, "screenshot": ""},
            {"id": 4, "ts_ms": 1003, "module": "system", "action": "getImei", "messages": "m",
             "arg": "v", "stacks": long_stack, "subject": "APP本身", "is_third_party": False,
             "verdict_level": "high", "rules": ["R1"], "agreed": 0, "count": 1, "screenshot": ""},
        ]
        self.backend.on("GET", "/api/sessions/s1/events", lambda req, body, params: {
            "events": events, "markers": [{"id": 1, "kind": "agree", "label": "T0", "ts_ms": 1002}]
        })

        data = tool_json(run_tool(self.srv, "query_events", {
            "session_id": "s1", "only_risk": True, "verdict_level": "high", "agreed": False, "limit": 10, "max_field_chars": 60,
        }))
        self.assertEqual(data["returned"], 2)
        self.assertEqual([e["id"] for e in data["events"]], [1, 4])
        self.assertNotIn("stacks", data["events"][0])
        self.assertEqual(len(data["events"][0]["stack_top"].splitlines()), 5)
        self.assertTrue(len(data["events"][0]["messages"]) < 80)
        self.assertEqual(data["level_counts"], {"high": 2})
        self.assertEqual(data["markers"][0]["kind"], "agree")

    def test_03_start_session_options_polling_and_validation(self):
        states = iter(["starting", "running"])
        posted = {}

        def create_session(req, body, params):
            posted.update(body)
            return {"session_id": "abc-123", "state": {"session_id": "abc-123", "status": "starting"}}

        def get_session(req, body, params):
            return {"state": {"session_id": "abc-123", "status": next(states), "error": ""}, "markers": []}

        self.backend.on("POST", "/api/sessions", create_session)
        self.backend.on("GET", "/api/sessions/abc-123", get_session)

        res = tool_json(run_tool(self.srv, "start_session", {
            "package": "com.example.app", "device_serial": "emulator-5554",
            "use_modules": ["system", "phone"], "clear_data": True, "wait_ready_seconds": 3,
        }))
        self.assertEqual(res["session_id"], "abc-123")
        self.assertEqual(res["state"]["status"], "running")
        self.assertEqual(posted["options"]["use_modules"], ["system", "phone"])
        self.assertTrue(posted["options"]["clear_data"])
        self.assertEqual(posted["options"]["device_serial"], "emulator-5554")

        with self.assertRaises(ToolFailure):
            run_tool(self.srv, "start_session", {"package": "com.x", "use_modules": ["bad_module"]})

    def test_04_add_custom_hook_auto_enables_module(self):
        calls = []

        def post_custom(req, body, params):
            calls.append(("custom", body))
            return {"ok": True, "hook": {**body, "id": 9}}

        def post_mod(req, body, params):
            calls.append(("module", body))
            return {"ok": True, "enabled_modules": ["system", "custom"]}

        self.backend.on("POST", "/api/sessions/s1/custom-hook", post_custom)
        self.backend.on("POST", "/api/sessions/s1/modules", post_mod)

        out = tool_json(run_tool(self.srv, "add_custom_hook", {
            "session_id": "s1", "class_name": "com.foo.Bar", "method_name": "getSecret", "args": ["int"],
        }))
        self.assertTrue(out["ok"])
        self.assertEqual(calls[0][1]["args"], ["int"])
        self.assertEqual(calls[1], ("module", {"module": "custom", "enable": True}))

    def test_05_get_screen_returns_image_and_saves_file(self):
        png = make_demo_png(1, agreed=False)
        self.backend.on("GET", "/api/screen/snapshot", lambda req, body, params: png)
        self.backend.on("GET", "/api/screen/size", lambda req, body, params: {"width": 1080, "height": 1920})

        with tempfile.TemporaryDirectory() as td:
            save_to = str(Path(td) / "shot.png")
            res = run_tool(self.srv, "get_screen", {"save_path": save_to, "grid": True})
            imgs = [b for b in res.content if b.type == "image"]
            self.assertEqual(len(imgs), 1)
            self.assertEqual(imgs[0].mime_type, "image/png")
            raw = base64.b64decode(imgs[0].data)
            self.assertEqual(raw[:4], b"\x89PNG")
            self.assertTrue(Path(save_to).is_file())
            info = tool_json(res)
            self.assertEqual(info["width"], 1080)

    def test_06_event_detail_and_export_report(self):
        png = make_demo_png(2)
        self.backend.on("GET", "/api/sessions/s9/events", lambda req, body, params: {
            "events": [{"id": 42, "stacks": "full stack trace", "screenshot": "ev_42.png", "verdict_level": "high"}],
            "markers": [],
        })
        self.backend.on("GET", "/api/evidence/ev_42.png", lambda req, body, params: png)
        self.backend.on("GET", "/api/sessions/s9/export/word", lambda req, body, params: b"FAKE_DOCX_BYTES")

        res = run_tool(self.srv, "get_event_detail", {"session_id": "s9", "event_id": 42})
        imgs = [b for b in res.content if b.type == "image"]
        self.assertEqual(len(imgs), 1)
        payload = tool_json(res)
        self.assertTrue(payload["screenshot_attached"])
        self.assertEqual(payload["event"]["stacks"], "full stack trace")

        with tempfile.TemporaryDirectory() as td:
            exp = tool_json(run_tool(self.srv, "export_report", {"session_id": "s9", "format": "word", "output_dir": td}))
            self.assertTrue(Path(exp["path"]).is_file())
            self.assertEqual(Path(exp["path"]).read_bytes(), b"FAKE_DOCX_BYTES")
            self.assertEqual(exp["size"], len(b"FAKE_DOCX_BYTES"))

    def test_07_gadget_wait_and_error_passthrough(self):
        counter = {"n": 0}

        def job_status(req, body, params):
            counter["n"] += 1
            status = "running" if counter["n"] < 2 else "done"
            return {"status": status, "session_id": "sess-g1", "logs": [f"log{i}" for i in range(40)], "result": {}}

        self.backend.on("GET", "/api/gadget/jobs/j1", job_status)
        out = tool_json(run_tool(self.srv, "gadget_job_status", {"job_id": "j1", "wait_seconds": 10}))
        self.assertEqual(out["status"], "done")
        self.assertEqual(out["session_id"], "sess-g1")
        self.assertEqual(len(out["logs"]), 20)
        self.assertEqual(out["logs_total"], 40)

        self.backend.on("POST", "/api/devices/frida-server", lambda req, body, params: httpx.Response(400, json={"detail": "非 Root 设备预检未通过"}))
        with self.assertRaises(ToolFailure) as ctx:
            run_tool(self.srv, "control_frida_server", {"serial": "dev1", "action": "start"})
        self.assertIn("非 Root 设备预检未通过", str(ctx.exception))

    def test_08_rules_config_and_permissions_and_modules(self):
        self.backend.on("GET", "/api/rules-config", lambda req, body, params: {"R1": {"enabled": True}})
        self.backend.on("PUT", "/api/rules-config", lambda req, body, params: {"ok": True, "got": body})
        self.assertEqual(tool_json(run_tool(self.srv, "rules_config")), {"R1": {"enabled": True}})
        upd = {"updates": {"R4": {"thresholds": {"default": 5}}}}
        updated = tool_json(run_tool(self.srv, "rules_config", upd))
        self.assertTrue(updated["ok"])
        self.assertEqual(updated["got"]["R4"]["thresholds"]["default"], 5)

        self.backend.on("POST", "/api/sessions/s2/modules", lambda req, body, params: {"ok": True, "enabled_modules": ["system", "custom"]})
        r = tool_json(run_tool(self.srv, "set_session_modules", {"session_id": "s2", "modules": {"system": True, "custom": True}}))
        self.assertTrue(r["ok"])
        self.assertEqual(r["enabled_modules"], ["system", "custom"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
