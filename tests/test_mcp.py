"""CamilleLand MCP Server 离线单元测试（httpx.MockTransport，不依赖真机与运行中的服务）。"""

import asyncio
import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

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
        self.assertEqual(len(names), 25, f"工具数量应为 25，实际 {len(names)}: {names}")
        self.assertEqual(len(set(names)), 25)
        expected = {
            "get_health", "list_devices", "env_check", "frida_server_status", "control_frida_server",
            "wireless_adb", "list_packages", "manage_permissions", "inject_gadget", "gadget_job_status",
            "start_session", "get_session", "list_sessions", "stop_session", "mark_agreed",
            "set_session_modules", "rules_config", "get_screen", "tap_screen", "press_key",
            "query_events", "get_event_detail", "add_custom_hook", "export_report", "summarize_compliance_issues",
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

    def _mock_session_and_events(self, sid: str, events: list, markers: list | None = None):
        markers = markers if markers is not None else [{"kind": "agree", "label": "同意隐私政策", "ts_ms": 99999, "extra": "drop"}]
        self.backend.on("GET", f"/api/sessions/{sid}", lambda req, body, params: {
            "state": {
                "session_id": sid, "status": "running", "package": "com.demo.app",
                "agreed": True, "t0_ts_ms": 5000, "stats": {"total": len(events)},
            },
            "session": {"package": "com.demo.app", "status": "running"},
            "markers": markers,
        })

        def page_events(req, body, params):
            after = int(params.get("after_id", 0))
            limit = int(params.get("limit", 2000))
            page = [e for e in events if int(e.get("id", 0)) > after][:limit]
            return {"events": page, "markers": markers}

        self.backend.on("GET", f"/api/sessions/{sid}/events", page_events)

    def test_09_summarize_pagination_aggregation_and_sorting(self):
        events = []
        # 构造 2500 条分页数据（每页 2000，第二页 500 < 2000 终止）
        # 中危组 200 条（merged_hits=400），高危组 100 条（merged_hits=100），另 2200 条非风险噪声 + 1 条补足 2501
        for i in range(1, 101):
            events.append({
                "id": i, "ts_ms": 1000 + i, "module": "system", "action": "getAndroidId",
                "messages": "获取安卓ID", "arg": f"aid-{i}", "count": 1, "agreed": False,
                "subject": "APP本身", "is_third_party": False, "verdict_level": "high",
                "rules": [{"rule_id": "R1", "name": "同意前收集个人信息", "level": "high"}],
                "screenshot": "ev1.png", "stacks": "at a.b.c\nat d.e.f",
            })
        for i in range(101, 301):
            events.append({
                "id": i, "ts_ms": 2000 + i, "module": "location", "action": "getLastKnownLocation",
                "messages": "获取位置", "arg": "lng=113", "count": 2, "agreed": True,
                "subject": "高德SDK", "is_third_party": True, "verdict_level": "medium",
                "rules": [{"rule_id": "R2", "name": "第三方SDK私自收集", "level": "medium"}],
                "screenshot": "", "stacks": "",
            })
        for i in range(301, 2502):
            events.append({
                "id": i, "ts_ms": 3000 + i, "module": "network", "action": "getNetworkType",
                "messages": "查网络", "arg": "wifi", "count": 1, "agreed": True,
                "subject": "APP本身", "is_third_party": False, "verdict_level": "none",
                "rules": [], "screenshot": "", "stacks": "",
            })
        self.assertEqual(len(events), 2501)
        self._mock_session_and_events("spage", events)

        out = tool_json(run_tool(self.srv, "summarize_compliance_issues", {"session_id": "spage"}))
        self.assertEqual(out["total_events_scanned"], 2501)
        self.assertEqual(out["risk_events_total"], 300)
        self.assertEqual(out["matched_events_in_filter"], 300)
        self.assertEqual(out["issues_returned"], 2)
        self.assertFalse(out["has_more_issues"])
        self.assertEqual(out["package"], "com.demo.app")
        self.assertEqual(out["t0_ts_ms"], 5000)
        self.assertEqual(out["markers"], [{"kind": "agree", "label": "同意隐私政策", "ts_ms": 99999}])

        # 分页参数 after_id 递进验证
        ev_calls = [c for c in self.backend.calls if c[1] == "/api/sessions/spage/events"]
        self.assertEqual(len(ev_calls), 2, f"应请求 2 页事件，实际 {len(ev_calls)}")
        self.assertEqual([int(c[2]["after_id"]) for c in ev_calls], [0, 2000])
        self.assertTrue(all(int(c[2]["limit"]) == 2000 for c in ev_calls))

        # 高危在前，中危在后
        self.assertEqual(out["issues"][0]["level"], "high")
        self.assertEqual(out["issues"][1]["level"], "medium")
        i0, i1 = out["issues"]
        self.assertEqual(i0["rule_ids"], ["R1"])
        self.assertEqual(i0["title"], "同意前收集个人信息 - 获取安卓ID")
        self.assertEqual(i0["event_count"], 100)
        self.assertEqual(i0["merged_hits"], 100)
        self.assertEqual(i0["pre_consent_count"], 100)
        self.assertEqual(i0["post_consent_count"], 0)
        self.assertEqual(i0["evidence_screenshots"], ["ev1.png"])
        self.assertEqual(i0["evidence_urls"], ["http://127.0.0.1:18765/api/evidence/ev1.png"])
        self.assertTrue(i0["recommendation"])
        self.assertIn("整改建议", i0["recommendation"])

        self.assertEqual(i1["merged_hits"], 400)
        self.assertEqual(i1["sdk_related"], True)
        self.assertEqual(i1["top_subjects"], [{"subject": "高德SDK", "count": 200}])
        self.assertEqual(out["top_sdks"][0]["subject"], "高德SDK")
        self.assertIn("summary_text", out)
        self.assertTrue(len(out["summary_text"]) > 30)

    def test_10_summarize_filters_truncation_and_samples(self):
        long_arg = "A" * 300
        long_stack = "\n".join(f"frame.line{idx}(File.java:{idx})" for idx in range(20))
        events = [
            {"id": 1, "ts_ms": 10, "module": "phone", "action": "getImei", "arg": long_arg,
             "stacks": long_stack, "count": 5, "agreed": False, "subject": "SDK甲", "is_third_party": True,
             "verdict_level": "high", "screenshot": f"s{idx}.png", "rules": [{"rule_id": "R1", "name": "同意前收集个人信息"}]}
            for idx in range(1, 6)
        ]
        for idx, e in enumerate(events):
            e = dict(e)
            e["screenshot"] = f"shot{idx}.png"
            events[idx] = e
        # 补 2 条 low（module=app）、1 条 medium（module=system，同意前）、3 条无风险
        events += [
            {"id": 10, "ts_ms": 20, "module": "app", "action": "getInstalledPackages", "arg": "a", "count": 1,
             "agreed": True, "subject": "APP本身", "is_third_party": False, "verdict_level": "low", "rules": []},
            {"id": 11, "ts_ms": 21, "module": "app", "action": "getInstalledApplications", "arg": "b", "count": 1,
             "agreed": True, "subject": "APP本身", "is_third_party": False, "verdict_level": "low",
             "rules": [{"rule_id": "R4", "name": "高频/超范围读取", "level": "low"}]},
            {"id": 12, "ts_ms": 22, "module": "system", "action": "getDeviceId", "arg": "c", "count": 3,
             "agreed": False, "subject": "SDK乙", "is_third_party": True, "verdict_level": "medium",
             "rules": [{"rule_id": "R2", "name": "第三方SDK私自收集", "level": "medium"}]},
            {"id": 20, "ts_ms": 30, "module": "network", "action": "ping", "arg": "x", "count": 1,
             "agreed": True, "subject": "APP本身", "is_third_party": False, "verdict_level": "none", "rules": []},
            {"id": 21, "ts_ms": 31, "module": "network", "action": "dns", "arg": "y", "count": 1,
             "agreed": False, "subject": "APP本身", "is_third_party": False, "verdict_level": "none", "rules": []},
        ]
        # 把前 5 条改成 5 个不同 action 以形成多个分组测截断
        for idx in range(5):
            events[idx]["action"] = f"getImei_{idx}"
        self._mock_session_and_events("sfilt", events)

        # 1) max_issues=2 截断 + 无风险排除 + sample_args 150 字截断 + 截图最多 3 个
        out = tool_json(run_tool(self.srv, "summarize_compliance_issues", {
            "session_id": "sfilt", "only_risk": True, "max_issues": 2,
        }))
        self.assertEqual(out["total_events_scanned"], 10)
        self.assertEqual(out["risk_events_total"], 8)
        self.assertEqual(out["matched_events_in_filter"], 8)
        self.assertEqual(out["issues_returned"], 2)
        self.assertTrue(out["has_more_issues"])
        self.assertEqual(out["severity_counts"], {"high": 5, "medium": 1, "low": 2, "none": 0})
        top_issue = out["issues"][0]
        self.assertEqual(top_issue["level"], "high")
        self.assertEqual(top_issue["event_count"], 1)
        self.assertEqual(top_issue["merged_hits"], 5)
        self.assertEqual(top_issue["sample_args"], ["A" * 150])
        self.assertEqual(len(top_issue["sample_stack"].splitlines()), 8)

        # 2) 模块过滤 + 同意前过滤（agreed=False -> 仅同意前）+ include_sample_stack=False
        out_mod = tool_json(run_tool(self.srv, "summarize_compliance_issues", {
            "session_id": "sfilt", "only_risk": False, "module": "system", "agreed": False, "include_sample_stack": False,
        }))
        self.assertEqual(out_mod["matched_events_in_filter"], 1)
        self.assertEqual(out_mod["issues"][0]["module"], "system")
        self.assertEqual(out_mod["issues"][0]["sample_stack"], "")

        # agreed=True 只统计同意后
        out_post = tool_json(run_tool(self.srv, "summarize_compliance_issues", {
            "session_id": "sfilt", "only_risk": False, "agreed": True, "max_issues": 100,
        }))
        self.assertEqual(out_post["matched_events_in_filter"], 3)
        self.assertFalse(out_post["has_more_issues"])
        self.assertEqual(out_post["severity_counts"]["none"], 1)

    def test_11_summarize_empty_session(self):
        self._mock_session_and_events("sempty", [])
        out = tool_json(run_tool(self.srv, "summarize_compliance_issues", {"session_id": "sempty"}))
        self.assertEqual(out["issues"], [])
        self.assertEqual(out["issues_returned"], 0)
        self.assertFalse(out["has_more_issues"])
        self.assertEqual(out["total_events_scanned"], 0)
        self.assertEqual(out["severity_counts"], {"high": 0, "medium": 0, "low": 0, "none": 0})
        self.assertIn("未采集到任何事件", out["summary_text"])

    def test_12_prompts_listed_and_rendered(self):
        expected_prompts = {
            "compliance_first_launch_audit",
            "permission_dialog_compliance_audit",
            "sdk_tracking_audit",
            "non_root_injection_guide",
        }
        listed = asyncio.run(self.srv.list_prompts())
        names = {p.name for p in listed}
        self.assertTrue(expected_prompts.issubset(names), f"缺少 prompt: {expected_prompts - names}")

        def render(name: str, args: dict | None = None) -> str:
            res = asyncio.run(self.srv.get_prompt(name, args))
            chunks = []
            for msg in res.messages:
                content = msg.get("content") if isinstance(msg, dict) else getattr(msg, "content", None)
                text = content.get("text") if isinstance(content, dict) else getattr(content, "text", None)
                if text:
                    chunks.append(text)
            return "\n".join(chunks)

        t1 = render("compliance_first_launch_audit", {"package": "com.audit.first", "serial": "dev-01"})
        self.assertIn("com.audit.first", t1)
        self.assertIn("dev-01", t1)
        for kw in ("mark_agreed", "inject_gadget", "gadget_job_status", "manage_permissions", "tap_screen", "summarize_compliance_issues", "add_custom_hook", "export_report", "409"):
            self.assertIn(kw, t1)

        t2 = render("permission_dialog_compliance_audit", {"package": "com.audit.perm"})
        self.assertIn("com.audit.perm", t2)
        for kw in ("manage_permissions", "permission", "query_events", "tap_screen", "summarize_compliance_issues"):
            self.assertIn(kw, t2)

        t3 = render("sdk_tracking_audit", {"package": "com.audit.sdk"})
        self.assertIn("com.audit.sdk", t3)
        for kw in ("rules_config", "thresholds", "get_event_detail", "summarize_compliance_issues", "top_sdks"):
            self.assertIn(kw, t3)

        t4 = render("non_root_injection_guide")
        for kw in ("inject_gadget", "jailed", "control_frida_server", "INTERNET", "409", "manage_permissions", "600"):
            self.assertIn(kw, t4)


    def test_13_gadget_port_perm_state_and_r5_reasons(self):
        # inject_gadget 透传 gadget_port
        posted = {}
        self.backend.on("POST", "/api/gadget/inject", lambda req, body, params: posted.update(body) or {"job_id": "jport"})
        out = tool_json(run_tool(self.srv, "inject_gadget", {"package": "com.demo.app", "gadget_port": 34567}))
        self.assertEqual(out["job_id"], "jport")
        self.assertEqual(posted["gadget_port"], 34567)

        # start_session 透传 gadget_port 与 rules_config R5
        created = {}
        self.backend.on("POST", "/api/sessions", lambda req, body, params: created.update(body) or {"session_id": "sg1", "state": {"status": "running"}})
        self.backend.on("GET", "/api/sessions/sg1", lambda req, body, params: {"state": {"status": "running"}})
        tool_json(run_tool(self.srv, "start_session", {"package": "com.demo.app", "launch_mode": "gadget", "gadget_port": 34567}))
        self.assertEqual(created["options"]["gadget_port"], 34567)

        # query_events 的 _compact_event 非空时带 perm_state
        self.backend.on("GET", "/api/sessions/sg1/events", lambda req, body, params: {
            "events": [{"id": 1, "module": "location", "action": "getLastKnownLocation", "verdict_level": "medium",
                        "perm_state": "denied", "rules": [{"rule_id": "R5", "level": "medium"}]}], "markers": []
        })
        q = tool_json(run_tool(self.srv, "query_events", {"session_id": "sg1"}))
        self.assertEqual(q["events"][0]["perm_state"], "denied")

        # summarize_compliance_issues 透出 R5 reason 与 perm_states
        self._mock_session_and_events("sg1", [
            {"id": 1, "ts_ms": 100, "module": "location", "action": "getLastKnownLocation", "messages": "读取位置",
             "verdict_level": "medium", "agreed": True, "count": 1, "subject": "APP本身", "perm_state": "denied",
             "rules": [{"rule_id": "R5", "name": "权限未授予/申请中读取", "level": "medium", "reason": "location 权限 denied"}]},
        ])
        s = tool_json(run_tool(self.srv, "summarize_compliance_issues", {"session_id": "sg1", "only_risk": True}))
        self.assertEqual(s["issues"][0]["rule_ids"][0], "R5")
        self.assertIn("denied", "".join(s["issues"][0]["rule_reasons"]))
        self.assertEqual(s["issues"][0]["perm_states"], ["denied"])

        # rules_config 描述含 R5
        tools = asyncio.run(self.srv.list_tools())
        rc = [t for t in tools if t.name == "rules_config"][0]
        self.assertIn("R5", rc.description)


if __name__ == "__main__":
    unittest.main(verbosity=2)
