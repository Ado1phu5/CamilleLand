"""启动真实 uvicorn（端口 18765）并通过 requests/websockets 做端到端集成测试。"""

import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import requests
import websockets

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
BASE = "http://127.0.0.1:18765"
WS_BASE = "ws://127.0.0.1:18765"

PROXY_KEYS = ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "all_proxy")


def clean_env():
    env = dict(os.environ)
    for k in PROXY_KEYS:
        env.pop(k, None)
    env["NO_PROXY"] = "127.0.0.1,localhost"
    return env


async def check_ws_session(sid: str):
    got_types = set()
    event_sample = None
    async with websockets.connect(f"{WS_BASE}/ws/sessions/{sid}", proxy=None, open_timeout=5) as ws:
        deadline = time.time() + 8.0
        while time.time() < deadline:
            raw = await asyncio.wait_for(ws.recv(), timeout=6.0)
            msg = json.loads(raw)
            got_types.add(msg.get("type"))
            if msg.get("type") == "event":
                event_sample = msg.get("data")
            if "status" in got_types and "markers" in got_types and "event" in got_types:
                break
    assert "status" in got_types, f"WS 未收到 status: {got_types}"
    assert "markers" in got_types, f"WS 未收到 markers: {got_types}"
    assert "event" in got_types, f"WS 未收到 event: {got_types}"
    return got_types, event_sample


async def check_ws_screen():
    async with websockets.connect(f"{WS_BASE}/ws/screen", proxy=None, open_timeout=5) as ws:
        raw = await asyncio.wait_for(ws.recv(), timeout=7.0)
        assert isinstance(raw, (bytes, str)), type(raw)
        if isinstance(raw, str):
            data = json.loads(raw)
            assert data.get("type") == "screen_error"
            return "screen_error_text"
        assert raw[:4] == b"\x89PNG"
        return f"png_bytes({len(raw)})"


def main() -> int:
    backups = {}
    for name in ("sdk_rules.json", "rule_config.json"):
        p = ROOT / "data" / name
        backups[name] = p.read_bytes() if p.is_file() else None

    env = clean_env()
    for k in PROXY_KEYS:
        os.environ.pop(k, None)

    proc = subprocess.Popen(
        [PYTHON, "start_island.py", "--host", "127.0.0.1", "--port", "18765"],
        cwd=str(ROOT), env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    s = requests.Session()
    s.trust_env = False

    created_sids = []
    try:
        # 等待服务就绪
        deadline = time.time() + 20
        ok = False
        while time.time() < deadline:
            if proc.poll() is not None:
                raise RuntimeError(f"uvicorn 提前退出，返回码 {proc.returncode}")
            try:
                r = s.get(f"{BASE}/api/health", timeout=3)
                if r.status_code == 200:
                    ok = True
                    health = r.json()
                    break
            except Exception:
                pass
            time.sleep(0.4)
        assert ok, "服务启动超时"
        print("[PASS] /api/health ->", health)
        assert health["ok"] is True and str(health["frida_version"]).startswith("16.5")

        r = s.get(f"{BASE}/api/modules", timeout=5)
        assert r.status_code == 200 and len(r.json()) == 12
        print("[PASS] /api/modules ->", len(r.json()), "模块")

        r = s.get(f"{BASE}/api/devices", timeout=8)
        assert r.status_code == 200 and isinstance(r.json(), list)
        print("[PASS] /api/devices ->", r.json())

        # 规则配置读取与更新
        r = s.get(f"{BASE}/api/rules-config", timeout=5)
        assert r.status_code == 200
        cfg = r.json()
        r = s.put(f"{BASE}/api/rules-config", json=cfg, timeout=5)
        assert r.status_code == 200 and r.json().get("ok") is True
        print("[PASS] /api/rules-config GET/PUT")

        # SDK 规则读取与更新
        r = s.get(f"{BASE}/api/sdk-rules", timeout=5)
        assert r.status_code == 200
        orig_rules = r.json()["rules"]
        mod_rules = list(orig_rules) + [{"package_name": "com.camille.unittest.sdk", "sdk_name": "测试专用SDK"}]
        r = s.put(f"{BASE}/api/sdk-rules", json={"rules": mod_rules}, timeout=5)
        assert r.status_code == 200 and r.json()["count"] == len(mod_rules)
        print("[PASS] /api/sdk-rules PUT -> count", r.json()["count"])

        # 自定义 hook CRUD
        r = s.post(f"{BASE}/api/custom-hooks", json={
            "class_name": "com.test.C", "method_name": "$init", "args": ["java.lang.String"],
            "action": "测试自定义", "messages": "测试说明",
        }, timeout=5)
        assert r.status_code == 200 and r.json().get("id")
        hid = r.json()["id"]
        r = s.put(f"{BASE}/api/custom-hooks/{hid}", json={"action": "已更新动作", "enabled": True}, timeout=5)
        assert r.status_code == 200 and r.json()["action"] == "已更新动作"
        r = s.get(f"{BASE}/api/custom-hooks", timeout=5)
        assert any(h["id"] == hid for h in r.json())
        r = s.delete(f"{BASE}/api/custom-hooks/{hid}", timeout=5)
        assert r.status_code == 200 and r.json().get("ok") is True
        print("[PASS] custom-hooks CRUD")

        # 创建 demo 会话
        r = s.post(f"{BASE}/api/sessions", json={"package": "com.demo.island", "mode": "demo", "options": {}}, timeout=10)
        assert r.status_code == 200, r.text
        sid = r.json()["session_id"]
        created_sids.append(sid)
        assert r.json()["state"]["status"] == "running"
        print("[PASS] POST /api/sessions demo -> sid =", sid)

        # WS 会话推送
        ws_types, ws_ev = asyncio.run(check_ws_session(sid))
        print("[PASS] /ws/sessions/{sid} 收到消息类型:", sorted(ws_types))

        # 拉取事件
        time.sleep(2.0)
        r = s.get(f"{BASE}/api/sessions/{sid}/events", params={"after_id": 0}, timeout=5)
        assert r.status_code == 200
        events = r.json()["events"]
        assert len(events) >= 2, f"事件过少: {len(events)}"
        risk_only = s.get(f"{BASE}/api/sessions/{sid}/events", params={"only_risk": True}, timeout=5).json()["events"]
        assert all(e["verdict_level"] != "none" for e in risk_only)
        print(f"[PASS] GET events -> total={len(events)}, risk={len(risk_only)}")

        # 同意 T0
        r = s.post(f"{BASE}/api/sessions/{sid}/agreed", json={"agreed": True, "source": "manual"}, timeout=5)
        assert r.status_code == 200 and r.json()["agreed"] is True and r.json()["t0_ts_ms"]
        print("[PASS] POST agreed ->", r.json())

        # 模块热开关
        r = s.post(f"{BASE}/api/sessions/{sid}/modules", json={"module": "location", "enable": False}, timeout=5)
        assert r.status_code == 200 and "location" not in r.json()["enabled_modules"]
        r = s.post(f"{BASE}/api/sessions/{sid}/modules", json={"module": "location", "enable": True}, timeout=5)
        assert r.status_code == 200 and "location" in r.json()["enabled_modules"]
        print("[PASS] 模块热开关")

        # 会话内追加自定义 hook（默认持久化）
        r = s.post(f"{BASE}/api/sessions/{sid}/custom-hook", json={
            "class_name": "com.demo.Runtime", "method_name": "foo", "args": [], "action": "运行时Hook",
        }, timeout=5)
        assert r.status_code == 200 and r.json().get("ok") is True
        rhid = r.json()["hook"]["id"]
        s.delete(f"{BASE}/api/custom-hooks/{rhid}", timeout=5)
        print("[PASS] POST /api/sessions/{sid}/custom-hook")

        # 证据图静态访问
        shot_events = [e for e in s.get(f"{BASE}/api/sessions/{sid}/events", timeout=5).json()["events"] if e.get("screenshot")]
        assert shot_events, "无截图事件"
        shot = shot_events[0]["screenshot"]
        r = s.get(f"{BASE}/api/evidence/{shot}", timeout=5)
        assert r.status_code == 200 and len(r.content) > 100 and r.content[:4] == b"\x89PNG"
        print("[PASS] /api/evidence 静态截图下载 ->", len(r.content), "bytes")

        # 导出 Excel / Word HTTP 下载
        r = s.get(f"{BASE}/api/sessions/{sid}/export/excel", timeout=20)
        assert r.status_code == 200 and len(r.content) > 5120
        assert "spreadsheetml" in r.headers.get("Content-Type", "")
        print("[PASS] 导出 Excel HTTP 200, size =", len(r.content), "CT =", r.headers["Content-Type"])

        r = s.get(f"{BASE}/api/sessions/{sid}/export/word", timeout=20)
        assert r.status_code == 200 and len(r.content) > 5120
        assert "wordprocessingml" in r.headers.get("Content-Type", "")
        print("[PASS] 导出 Word HTTP 200, size =", len(r.content), "CT =", r.headers["Content-Type"])

        # 历史会话回放 state
        r = s.post(f"{BASE}/api/sessions/{sid}/stop", timeout=5)
        assert r.status_code == 200 and r.json()["state"]["status"] == "stopped"
        r = s.get(f"{BASE}/api/sessions/{sid}", timeout=5)
        assert r.status_code == 200 and r.json()["state"]["status"] == "stopped"
        assert r.json()["state"]["stats"]["total"] > 0
        r = s.get(f"{BASE}/api/sessions", timeout=5)
        assert r.status_code == 200 and any(x["session_id"] == sid for x in r.json())
        print("[PASS] 历史会话回放 state 与列表")

        # /ws/screen 无设备时发文本错误帧不断开
        screen_res = asyncio.run(check_ws_screen())
        print("[PASS] /ws/screen ->", screen_res)

        # 根路径
        r = s.get(f"{BASE}/", timeout=5)
        assert r.status_code == 200
        print("[PASS] GET / -> 200, CT =", r.headers.get("Content-Type"))

        print("\nALL LIVE SERVER TESTS PASSED!")
        return 0
    finally:
        # 清理测试期间新建的证据目录前先停止服务，避免占用
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
        # 恢复数据配置文件原貌
        for name, content in backups.items():
            p = ROOT / "data" / name
            if content is None:
                if p.exists():
                    p.unlink()
            else:
                p.write_bytes(content)
        print(f"[CLEANUP] 测试 uvicorn 进程已结束 (returncode={proc.returncode})，端口 18765 已释放")


if __name__ == "__main__":
    raise SystemExit(main())
