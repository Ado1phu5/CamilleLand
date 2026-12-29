"""CamilleLand MCP Server —— 让 AI Agent 通过 MCP 自动完成隐私合规检测闭环。

薄封装层：通过本地 HTTP（httpx，禁用环境代理）调用 CamilleLand 后端 FastAPI 接口。
兼容 mcp 1.x（FastMCP）与 mcp 2.x（MCPServer）。

用法：
  1. stdio（推荐挂到 WorkBuddy / Claude Desktop / Cursor）：
     python island/mcp_server.py
     或 python -m island.mcp_server

  2. Streamable HTTP（本机调试）：
     python island/mcp_server.py --transport streamable-http --host 127.0.0.1 --port 18766

环境变量：
  CAMILLE_BASE_URL        CamilleLand 后端地址，默认 http://127.0.0.1:18765
  CAMILLE_MCP_AUTOSTART   后端未运行时是否自动拉起本机后端，默认 1（设 0 关闭）
"""

from __future__ import annotations

import base64
import inspect
import io
import json
import logging
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlparse

if __package__ in (None, ""):
    # 支持直接以脚本绝对路径运行（不依赖 MCP 客户端配置 cwd）
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import httpx

from island.core.models import DATA_DIR, MODULE_LABELS, MODULES, RULES_META

# 兼容 mcp 1.x / 2.x
try:  # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _BaseMCPServer  # type: ignore
except ModuleNotFoundError:  # mcp 2.x
    from mcp.server.mcpserver import MCPServer as _BaseMCPServer  # type: ignore

from mcp.types import ImageContent, TextContent

try:  # mcp 1.x
    from mcp.server.fastmcp.exceptions import ToolError  # type: ignore
except ImportError:  # mcp 2.x
    from mcp.server.mcpserver.exceptions import ToolError  # type: ignore

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BASE_URL = os.environ.get("CAMILLE_BASE_URL", "http://127.0.0.1:18765")
MANAGED_PERMISSION_KEYS = ["location", "camera", "mic", "contacts", "phone", "sms", "storage", "calendar", "notify"]


# ---------------------------------------------------------------------------
# HTTP 客户端 + 后端自动拉起
# ---------------------------------------------------------------------------

class IslandClient:
    """对 CamilleLand REST API 的轻量封装（默认绕过所有系统/环境代理）。"""

    def __init__(self, base_url: str | None = None, transport: httpx.BaseTransport | None = None):
        self.base_url = (base_url or os.environ.get("CAMILLE_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")
        self._is_mock = transport is not None
        self._client = httpx.Client(
            base_url=self.base_url,
            trust_env=False,
            timeout=httpx.Timeout(30.0),
            transport=transport,
        )
        self._autostart_attempted = False

    def close(self) -> None:
        self._client.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json_body: Any = None,
        timeout: float = 30.0,
        raw_bytes: bool = False,
    ) -> Any:
        params = {k: v for k, v in (params or {}).items() if v is not None and v != ""}
        for attempt in range(2):
            try:
                resp = self._client.request(method, path, params=params, json=json_body, timeout=timeout)
            except (httpx.ConnectError, httpx.ConnectTimeout) as exc:
                if attempt == 0 and self._try_autostart():
                    continue
                raise RuntimeError(
                    f"无法连接 CamilleLand 后端 {self.base_url}。请先运行 start_island.py 启动工作台"
                    f"（或检查 CAMILLE_BASE_URL 配置）。原始错误：{exc}"
                ) from exc

            if resp.status_code >= 400:
                detail = resp.text[:400]
                try:
                    data = resp.json()
                    detail = data.get("detail") or data.get("message") or str(data)
                except Exception:
                    pass
                raise RuntimeError(f"后端返回 {resp.status_code}：{detail}")
            return resp.content if raw_bytes else resp.json()
        raise RuntimeError("unreachable")

    def get(self, path: str, **kw) -> Any:
        return self.request("GET", path, **kw)

    def post(self, path: str, body: Any = None, **kw) -> Any:
        return self.request("POST", path, json_body=body if body is not None else {}, **kw)

    def put(self, path: str, body: Any, **kw) -> Any:
        return self.request("PUT", path, json_body=body, **kw)

    def _try_autostart(self) -> bool:
        """本机回环后端未启动时自动拉起无头后端（日志重定向到文件，绝不污染 stdio）。"""
        if self._autostart_attempted or self._is_mock:
            return False
        if os.environ.get("CAMILLE_MCP_AUTOSTART", "1") == "0":
            return False
        parsed = urlparse(self.base_url)
        if parsed.hostname not in ("127.0.0.1", "localhost"):
            return False
        self._autostart_attempted = True

        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 18765
        log_dir = DATA_DIR / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / "mcp_autostart_backend.log"

        env = dict(os.environ)
        for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):
            env.pop(k, None)
        env["NO_PROXY"] = "*"

        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if os.name == "nt" else 0
        try:
            with open(log_path, "ab") as lf:
                subprocess.Popen(
                    [sys.executable, "-m", "uvicorn", "island.server.app:app", "--host", host, "--port", str(port)],
                    cwd=str(PROJECT_ROOT),
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=lf,
                    stderr=lf,
                    close_fds=True,
                    creationflags=creationflags,
                    start_new_session=(os.name != "nt"),
                )
        except Exception:
            return False

        deadline = time.time() + 45.0
        while time.time() < deadline:
            try:
                r = httpx.get(f"{self.base_url}/api/health", timeout=3.0, trust_env=False)
                if r.status_code == 200:
                    return True
            except Exception:
                pass
            time.sleep(1.0)
        return False


# ---------------------------------------------------------------------------
# 辅助函数
# ---------------------------------------------------------------------------

def _trunc(text: Any, limit: int) -> str:
    s = "" if text is None else str(text)
    return s if len(s) <= limit else s[:limit] + f"...[截断,共{len(s)}字符]"


def _stack_top(stacks: Any, lines: int = 5) -> str:
    s = str(stacks or "").strip()
    if not s:
        return ""
    out = [ln.strip() for ln in s.splitlines() if ln.strip()][:lines]
    return "\n".join(out)


def _compact_event(ev: dict, include_stack: bool, msg_chars: int) -> dict:
    d = {
        "id": ev.get("id"),
        "ts_ms": ev.get("ts_ms"),
        "module": ev.get("module"),
        "action": ev.get("action"),
        "messages": _trunc(ev.get("messages"), msg_chars),
        "arg": _trunc(ev.get("arg"), msg_chars),
        "subject": ev.get("subject"),
        "is_third_party": bool(ev.get("is_third_party")),
        "verdict_level": ev.get("verdict_level"),
        "rules": ev.get("rules") or [],
        "agreed": bool(ev.get("agreed")),
        "count": ev.get("count", 1),
        "screenshot": ev.get("screenshot") or "",
    }
    if ev.get("perm_state"):
        d["perm_state"] = ev.get("perm_state")
    if include_stack:
        d["stacks"] = ev.get("stacks") or ""
    else:
        d["stack_top"] = _stack_top(ev.get("stacks"), 5)
    return d


def _make_png_tools(png: bytes, grid: bool) -> bytes:
    """在截图上叠加带像素坐标标注的参考网格，帮助视觉模型准确点击（无 Pillow 时回退原图）。"""
    if not grid:
        return png
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return png

    im = Image.open(io.BytesIO(png)).convert("RGB")
    w, h = im.size
    draw = ImageDraw.Draw(im)
    for frac in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9):
        x = int(w * frac)
        y = int(h * frac)
        draw.line([(x, 0), (x, h)], fill=(0, 200, 220), width=1)
        draw.line([(0, y), (w, y)], fill=(0, 200, 220), width=1)
        draw.text((x + 2, 4), str(x), fill=(255, 230, 0), stroke_width=2, stroke_fill=(0, 0, 0))
        draw.text((4, y + 2), str(y), fill=(255, 230, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def _content_result(payload: dict, images: list[bytes]) -> list:
    blocks: list = [TextContent(type="text", text=json.dumps(payload, ensure_ascii=False, indent=2))]
    for png in images:
        blocks.append(
            ImageContent(
                type="image",
                data=base64.b64encode(png).decode("ascii"),
                mimeType="image/png",
            )
        )
    return blocks


# ---------------------------------------------------------------------------
# MCP Server 构建
# ---------------------------------------------------------------------------

SERVER_INSTRUCTIONS = (
    "CamilleLand Android 隐私合规检测 MCP。典型流程：get_health/list_devices → env_check / control_frida_server"
    "（Root 设备）或 inject_gadget + gadget_job_status（非 Root 免 Root 重打包）→ manage_permissions（可选预授权）→ "
    "start_session（默认 am_attach 冷启动抢注入，可 clear_data=true 复现首启弹窗）→ get_screen 看屏 → tap_screen / press_key "
    "操作 App → 在点击隐私政策『同意』前用 mark_agreed(agreed=True) 记录 T0 → query_events 拉取违规事件（默认只返回风险事件）→ "
    "get_event_detail 看完整堆栈与取证截图、add_custom_hook 动态验证 → export_report 导出 Word/Excel。"
    "注意：同一时刻仅一个真实 frida 会话，start_session 会自动停止旧的真实会话。"
)


def build_server(client: IslandClient | None = None) -> Any:
    client = client or IslandClient()
    srv = _BaseMCPServer("CamilleLand", instructions=SERVER_INSTRUCTIONS)
    tool_params = inspect.signature(srv.tool).parameters

    def tool(name: str, description: str, mixed_content: bool = False):
        def deco(fn):
            import functools

            @functools.wraps(fn)
            def wrapped(*args, **kwargs_inner):
                # mcp 2.x 会把普通异常包装成不含原文的 UnexpectedToolError；
                # 业务预期内的错误统一转为 ToolError，使完整排错信息作为 isError=True 回传给模型。
                try:
                    return fn(*args, **kwargs_inner)
                except ToolError:
                    raise
                except (ValueError, RuntimeError) as exc:
                    raise ToolError(str(exc)) from exc

            kwargs: dict[str, Any] = {"name": name, "description": description}
            if mixed_content and "structured_output" in tool_params:
                kwargs["structured_output"] = False
            return srv.tool(**kwargs)(wrapped)
        return deco

    # ---------------- 1. 环境与设备 ----------------

    @tool("get_health", "检查 CamilleLand 后端健康状态、Frida 版本、在线设备数，并返回 12 个 Hook 模块目录（供 start_session 与 set_session_modules 选择模块名）。")
    def get_health() -> dict:
        h = client.get("/api/health")
        h["modules"] = [{"name": m, "label": MODULE_LABELS[m]} for m in MODULES]
        h["base_url"] = client.base_url
        return h

    @tool("list_devices", "列出当前通过 ADB 连接的设备（含 serial、frida_ok 等状态）。")
    def list_devices() -> Any:
        return client.get("/api/devices")

    @tool("env_check", "设备注入环境预检：检查 ADB 在线、CPU ABI、Root/Magisk/adb root、SELinux 与 frida-server 现状，返回整改建议。拉起 server 前建议先调用。")
    def env_check(serial: str = "", try_adb_root: bool = False) -> Any:
        return client.post("/api/devices/env-check", {"serial": serial or None, "try_adb_root": try_adb_root}, timeout=60.0)

    @tool("frida_server_status", "查询设备端 frida-server 真状态（重点看 access：full=Root server 可用，jailed=非 Root 受限不可注入）。")
    def frida_server_status(serial: str = "") -> Any:
        return client.get("/api/devices/frida-server/status", params={"serial": serial})

    @tool(
        "control_frida_server",
        "启动（start，自动检测缺失或版本不符并下载部署匹配本机版本的 frida-server，首次可能耗时 1~3 分钟）或停止（stop）设备端 frida-server。非 Root 设备会被预检拦截并给出原因。",
    )
    def control_frida_server(serial: str = "", action: str = "start", port: int = 27042) -> Any:
        action = action.lower().strip()
        if action not in ("start", "stop"):
            raise ValueError("action 仅支持 start 或 stop")
        return client.post(
            "/api/devices/frida-server",
            {"serial": serial or None, "action": action, "port": port},
            timeout=240.0 if action == "start" else 30.0,
        )

    @tool("wireless_adb", "无线调试辅助：action=connect（adb connect 地址:端口）/ pair（配对码配对）/ tcpip（USB 已连接设备切换到网络 adb 监听）。")
    def wireless_adb(action: str = "connect", address: str = "", code: str = "", serial: str = "") -> Any:
        return client.post(
            "/api/devices/wireless",
            {"action": action, "address": address, "code": code, "serial": serial or None},
            timeout=30.0,
        )

    # ---------------- 2. 应用与 Gadget 注入 ----------------

    @tool("list_packages", "列出设备已安装的第三方应用包名。支持 keyword 关键字过滤与 limit 截断，减少上下文占用。非 Root 包名选择时可辅助定位目标 App。")
    def list_packages(serial: str = "", keyword: str = "", limit: int = 200) -> dict:
        pkgs = client.get("/api/packages", params={"serial": serial}, timeout=30.0)
        if keyword:
            kw = keyword.lower()
            pkgs = [p for p in pkgs if kw in str(p.get("package", "")).lower()]
        limit = max(1, min(int(limit), 1000))
        return {"total": len(pkgs), "packages": pkgs[:limit]}

    @tool(
        "manage_permissions",
        "免 Root 查询或批量授予/撤销 App 运行时权限（adb shell pm grant/revoke）。"
        f"action: status（查询当前权限状态）/ grant / revoke / all_grant / all_revoke。"
        f"keys 可选分组: {', '.join(MANAGED_PERMISSION_KEYS)}，留空表示全部受管权限。用于对照测试『授权后超范围收集』与『拒绝权限后是否偷跑』。",
    )
    def manage_permissions(serial: str = "", package: str = "", action: str = "status", keys: Optional[list[str]] = None) -> Any:
        if not package:
            raise ValueError("package 不能为空")
        action = action.lower().strip()
        if action == "status":
            return client.get("/api/devices/permissions", params={"serial": serial, "package": package})
        if action not in ("grant", "revoke", "all_grant", "all_revoke"):
            raise ValueError("action 必须为 status / grant / revoke / all_grant / all_revoke")
        return client.post(
            "/api/devices/permissions",
            {"serial": serial or None, "package": package, "action": action, "keys": keys or []},
            timeout=60.0,
        )

    @tool(
        "inject_gadget",
        "【高危副作用：会卸载并重装重签名 APK】非 Root 免 frida-server 注入：自动拉取设备 APK（或读取指定本地 APK 路径）→ apktool 反编译 → 注入 libfrida-gadget.so（默认独立随机高位端口 20000~55000，避免多个 Gadget 抢 27042 串包）→ 重签名安装 → 后台自动创建 Gadget Hook 会话（未进入 running 会自动清理并重试最多 3 次）。"
        "返回 job_id，随后用 gadget_job_status(job_id, wait_seconds=60) 轮询：仅当会话真正 running 才会 status=done 并返回 session_id，3 次全失败则 status=error（不再假 done）。"
        "仅支持包名（不支持纯数字 PID）。加固壳/强签名校验 App 重打包后可能闪退。gadget_port 可显式指定监听端口（一般留空自动分配）。",
    )
    def inject_gadget(
        serial: str = "",
        package: str = "",
        apk_path: str = "",
        abi: str = "",
        on_load_wait: bool = True,
        uninstall_first: bool = True,
        grant_runtime_permissions: bool = False,
        custom_inject_class: str = "",
        gadget_port: int = 0,
    ) -> Any:
        if not package and not apk_path:
            raise ValueError("package 与 apk_path 至少提供一个")
        body = {
            "serial": serial or None,
            "package": package,
            "apk_path": apk_path or None,
            "abi": abi or None,
            "on_load_wait": on_load_wait,
            "uninstall_first": uninstall_first,
            "grant_runtime_permissions": grant_runtime_permissions,
            "custom_inject_class": custom_inject_class or None,
            "gadget_port": int(gadget_port or 0),
        }
        return client.post("/api/gadget/inject", body, timeout=60.0)

    @tool("gadget_job_status", "查询 Gadget 重打包注入任务进度与结果。设置 wait_seconds（如 60）可在服务端阻塞轮询直至任务完成或超时，避免频繁手动轮询。")
    def gadget_job_status(job_id: str, wait_seconds: float = 0.0) -> dict:
        if not job_id:
            raise ValueError("job_id 不能为空")
        deadline = time.time() + max(0.0, min(float(wait_seconds), 600.0))
        while True:
            job = client.get(f"/api/gadget/jobs/{job_id}")
            status = job.get("status")
            if status != "running" or time.time() >= deadline:
                break
            time.sleep(min(2.0, max(0.2, deadline - time.time())))
        out = dict(job)
        logs = out.get("logs") or []
        out["logs"] = logs[-20:]
        out["logs_total"] = len(logs)
        return out

    # ---------------- 3. 会话与规则控制 ----------------

    @tool(
        "start_session",
        "创建真实 Frida Hook 会话（会自动停止已有的运行中真实会话）。"
        f"launch_mode: am_attach（默认推荐：force-stop 冷启动 + 轮询 PID 快速 attach）/ attach（附加已运行进程）/ spawn（Frida 原生 spawn，部分大型 App 会超时）。"
        f"package 支持包名或纯数字 PID（PID 强制 attach）。use_modules 传模块名列表（见 get_health 的 modules，默认全部 12 个）。"
        f"launch_mode='gadget' 时自动按设备+包名找回上次 Gadget 监听端口，也可传 gadget_port 显式指定（留空默认 27042）。"
        "clear_data=true 会先 pm clear 清空应用数据，专门用于复现『首次启动同意隐私政策前』行为。"
        "调用后会等待会话进入 running 或明确报错再返回。",
    )
    def start_session(
        package: str,
        device_serial: str = "",
        launch_mode: str = "am_attach",
        use_modules: Optional[list[str]] = None,
        clear_data: bool = False,
        evidence_delay_ms: int = 800,
        enable_tracerpid_bypass: bool = False,
        wait_ready_seconds: float = 12.0,
        gadget_port: int = 0,
    ) -> dict:
        if not package or not str(package).strip():
            raise ValueError("package 不能为空")
        if launch_mode not in ("am_attach", "attach", "spawn", "gadget"):
            raise ValueError("launch_mode 必须为 am_attach / attach / spawn / gadget")
        opts: dict[str, Any] = {
            "launch_mode": launch_mode,
            "clear_data": bool(clear_data),
            "evidence_delay_ms": int(evidence_delay_ms),
            "enable_tracerpid_bypass": bool(enable_tracerpid_bypass),
        }
        if device_serial:
            opts["device_serial"] = device_serial
        if gadget_port and int(gadget_port) > 0:
            opts["gadget_port"] = int(gadget_port)
        if use_modules:
            bad = [m for m in use_modules if m not in MODULES]
            if bad:
                raise ValueError(f"未知模块名 {bad}，合法模块见 get_health")
            opts["use_modules"] = list(use_modules)

        created = client.post("/api/sessions", {"package": str(package).strip(), "mode": "frida", "options": opts}, timeout=30.0)
        sid = created["session_id"]
        state = created.get("state") or {}
        deadline = time.time() + max(0.0, min(float(wait_ready_seconds), 120.0))
        while time.time() < deadline:
            state = (client.get(f"/api/sessions/{sid}").get("state") or {})
            if state.get("status") in ("running", "error", "stopped"):
                break
            time.sleep(0.6)
        result = {"session_id": sid, "state": state}
        if state.get("status") != "running":
            result["hint"] = "会话未进入 running：请检查 state.error（如非 Root 无 server 受限、进程未启动、PID 不存在等）。非 Root 设备建议改用 inject_gadget。"
        return result

    @tool("get_session", "获取会话详情：运行状态、T0 同意时间戳、模块开关、事件统计（total/risk/high/medium/sdk_count）与时间轴 markers。")
    def get_session(session_id: str) -> Any:
        return client.get(f"/api/sessions/{session_id}")

    @tool("list_sessions", "列出最近的检测会话（含历史会话与正在运行的会话）概要，返回 {'count': N, 'sessions': [...]}。")
    def list_sessions(limit: int = 20) -> dict:
        rows = client.get("/api/sessions", params={"limit": max(1, min(int(limit), 200))})
        out = []
        for r in rows:
            st = r.get("live_state") or {}
            out.append({
                "session_id": r.get("session_id"),
                "package": r.get("package"),
                "device_serial": r.get("device_serial"),
                "status": r.get("status"),
                "mode": r.get("mode"),
                "agreed": bool(st.get("agreed", r.get("agreed"))),
                "t0_ts_ms": st.get("t0_ts_ms", r.get("t0_ts_ms")),
                "created_at": r.get("created_at"),
                "stats": st.get("stats"),
                "error": st.get("error") or r.get("error") or "",
            })
        return {"count": len(out), "sessions": out}

    @tool("stop_session", "停止指定会话，分离 Frida 并落盘剩余延迟取证截图。历史会话在 GUI 回放不受影响。")
    def stop_session(session_id: str) -> Any:
        return client.post(f"/api/sessions/{session_id}/stop")

    @tool(
        "mark_agreed",
        "标记隐私政策同意状态（T0 时间轴）。在用户点击『同意』后立即调用 agreed=True 记录 T0，此后事件归属为『同意后』；"
        "agreed=False 可重置回『同意前』。只有内存中正在运行的会话可修改。",
    )
    def mark_agreed(session_id: str, agreed: bool = True, source: str = "mcp") -> Any:
        return client.post(f"/api/sessions/{session_id}/agreed", {"agreed": bool(agreed), "source": source})

    @tool(
        "set_session_modules",
        "运行时热开关模块（毫秒级生效，不还原 Hook 不重启 App）。单模块传 module + enable；批量传 modules={'phone': False, 'app': True}。",
    )
    def set_session_modules(session_id: str, module: str = "", enable: bool = True, modules: Optional[dict[str, bool]] = None) -> dict:
        targets: dict[str, bool] = {}
        if modules:
            targets.update(modules)
        if module:
            targets[module] = bool(enable)
        if not targets:
            raise ValueError("请提供 module 或 modules")
        for m in targets:
            if m not in MODULES:
                raise ValueError(f"未知模块 {m}，合法模块: {', '.join(MODULES)}")
        enabled_now: list[str] = []
        for m, en in targets.items():
            res = client.post(f"/api/sessions/{session_id}/modules", {"module": m, "enable": bool(en)})
            enabled_now = res.get("enabled_modules") or enabled_now
        return {"ok": True, "enabled_modules": enabled_now}

    @tool(
        "rules_config",
        "查看（updates 留空）或更新合规判定规则配置（R1 同意前收集、R2 第三方 SDK 私自收集、R3 同意前敏感权限、R4 高频超范围读取、R5 权限未授予/申请窗口期内读取）。"
        "示例更新：updates={'R4': {'enabled': True, 'level': 'high', 'thresholds': {'default': 5}}}，支持部分字段合并；R5 传 {'enabled': False} 可临时关闭。",
    )
    def rules_config(updates: Optional[dict[str, Any]] = None) -> Any:
        if updates is None:
            return client.get("/api/rules-config")
        return client.put("/api/rules-config", updates)

    # ---------------- 4. 屏幕交互 ----------------

    @tool(
        "get_screen",
        "截取手机当前屏幕并作为图片返回给多模态模型查看（实时 screencap，非缓存帧），附带分辨率与本地保存路径。"
        "grid=true 时叠加带像素坐标的参考网格，方便精确计算点击位置。",
    )
    def get_screen(serial: str = "", save_path: str = "", grid: bool = False) -> list:
        png = client.get("/api/screen/snapshot", params={"serial": serial}, timeout=15.0, raw_bytes=True)
        size = client.get("/api/screen/size", params={"serial": serial}, timeout=10.0)
        shown_png = _make_png_tools(png, True) if grid else png
        out_file = Path(save_path) if save_path else (DATA_DIR / "evidence" / f"mcp_screen_{int(time.time() * 1000)}.png")
        try:
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_bytes(png)
            saved = str(out_file)
        except Exception as e:
            saved = f"保存失败: {e}"
        info = {
            "width": size.get("width"),
            "height": size.get("height"),
            "grid_overlay": bool(grid),
            "saved_path": saved,
            "tip": "点击请使用原始屏幕像素坐标调用 tap_screen(x, y)。",
        }
        return _content_result(info, [shown_png])

    @tool("tap_screen", "在设备屏幕上模拟点击坐标 (x, y)。坐标为设备物理像素坐标（参考 get_screen 返回的 width/height）。")
    def tap_screen(x: int, y: int, serial: str = "") -> Any:
        if x < 0 or y < 0:
            raise ValueError("x、y 不能为负数")
        return client.post("/api/screen/tap", {"x": int(x), "y": int(y), "serial": serial or ""})

    @tool("press_key", "模拟按键：默认 KEYCODE_BACK（返回键），也可传 KEYCODE_HOME、KEYCODE_APP_SWITCH 或数字输入键如 KEYCODE_1。")
    def press_key(keycode: str = "KEYCODE_BACK", serial: str = "") -> Any:
        return client.post("/api/screen/key", {"keycode": keycode, "serial": serial or ""})

    # ---------------- 5. 事件与自定义 Hook ----------------

    @tool(
        "query_events",
        "查询会话事件（面向 LLM 上下文优化）。默认 only_risk=True 只返回命中规则的风险事件；"
        "额外支持 verdict_level（high/medium/low/none）、subject（如 SDK 名或 APP本身）、agreed（按事件发生时是否已点同意过滤：False=仅同意前/T0前、True=仅同意后/T0后）过滤。"
        "默认精简模式：arg/messages 截断到 max_field_chars，stacks 只保留 stack_top 前 5 行；include_stack=True 返回完整调用栈。"
        "翻页：传上一页返回的 last_id 作为 after_id。",
    )
    def query_events(
        session_id: str,
        only_risk: bool = True,
        module: str = "",
        verdict_level: str = "",
        subject: str = "",
        agreed: Optional[bool] = None,
        after_id: int = 0,
        limit: int = 50,
        include_stack: bool = False,
        max_field_chars: int = 240,
    ) -> dict:
        limit = max(1, min(int(limit), 500))
        max_field_chars = max(50, min(int(max_field_chars), 2000))
        # 拉取比 limit 更大的候选集再做精确过滤（后端仅支持 module / only_risk / after_id）
        fetch_limit = min(limit * 8, 8000) if (verdict_level or subject or agreed is not None) else min(max(limit, 200), 8000)
        data = client.get(
            f"/api/sessions/{session_id}/events",
            params={"after_id": after_id, "only_risk": only_risk, "module": module, "limit": max(fetch_limit, limit)},
        )
        raw_events = data.get("events") or []
        filtered = []
        for ev in raw_events:
            if verdict_level and ev.get("verdict_level") != verdict_level:
                continue
            if subject and subject.lower() not in str(ev.get("subject") or "").lower():
                continue
            if agreed is not None and bool(ev.get("agreed")) != bool(agreed):
                continue
            filtered.append(ev)
            if len(filtered) >= limit:
                break

        by_level: dict[str, int] = {}
        by_subject: dict[str, int] = {}
        for ev in filtered:
            lv = ev.get("verdict_level") or "none"
            by_level[lv] = by_level.get(lv, 0) + 1
            sub = ev.get("subject") or "未知"
            by_subject[sub] = by_subject.get(sub, 0) + 1

        last_id = filtered[-1]["id"] if filtered else after_id
        return {
            "returned": len(filtered),
            "last_id": last_id,
            "has_more": bool(filtered and last_id < raw_events[-1]["id"]),
            "level_counts": by_level,
            "subject_counts": by_subject,
            "markers": data.get("markers") or [],
            "events": [_compact_event(ev, include_stack, max_field_chars) for ev in filtered],
        }

    @tool(
        "get_event_detail",
        "获取单条事件的完整详情：完整调用栈、完整参数、命中规则，并在 include_screenshot=True 且存在取证截图时直接返回截图画面供查看。",
    )
    def get_event_detail(session_id: str, event_id: int, include_screenshot: bool = True) -> list:
        data = client.get(f"/api/sessions/{session_id}/events", params={"after_id": max(0, int(event_id) - 1), "limit": 50})
        ev = next((e for e in (data.get("events") or []) if e.get("id") == int(event_id)), None)
        if ev is None:
            raise ValueError(f"未找到事件 id={event_id}（可先用 query_events 查看有效事件 id）")
        images: list[bytes] = []
        shot = ev.get("screenshot") or ""
        if include_screenshot and shot:
            try:
                png = client.get(f"/api/evidence/{shot}", raw_bytes=True, timeout=10.0)
                images.append(png)
            except Exception:
                pass
        ev = dict(ev)
        ev["screenshot_url"] = f"{client.base_url}/api/evidence/{shot}" if shot else ""
        return _content_result({"event": ev, "screenshot_attached": bool(images)}, images)

    @tool(
        "add_custom_hook",
        "向正在运行的会话动态下发自定义 Java 方法 Hook（无需重启 App 或会话），同时保存到全局自定义 Hook 库。"
        "class_name 如 'android.telephony.TelephonyManager'，method_name 如 'getImei'（构造函数填 $init 或 <init>），"
        "args 为参数类型名列表用于过滤特定重载（如 ['int']，留空匹配所有重载）。"
        "注意：这是 Hook 目标 Java 方法的敏感操作，仅对授权测试目标使用。下发后会自动开启当前会话的 custom 模块。"
        "该规则会持久化到全局自定义 Hook 库并在后续会话自动加载；若它与内置模块 Hook 了同一方法签名，后加载的自定义 Hook 会覆盖内置监听回调，做临时验证后建议及时清理规则。",
    )
    def add_custom_hook(
        session_id: str,
        class_name: str,
        method_name: str,
        args: Optional[list[str]] = None,
        action: str = "",
        messages: str = "",
    ) -> dict:
        if not class_name or not method_name:
            raise ValueError("class_name 与 method_name 不能为空")
        rule = {
            "class_name": class_name.strip(),
            "method_name": method_name.strip(),
            "args": list(args or []),
            "action": action or f"自定义Hook {class_name.split('.')[-1]}.{method_name}",
            "messages": messages or f"调用自定义监控接口 {class_name}.{method_name}",
            "enabled": True,
        }
        res = client.post(f"/api/sessions/{session_id}/custom-hook", rule)
        # custom 模块默认关闭或未开启时自定义 Hook 会被过滤，这里自动确保开启
        try:
            mod_res = client.post(f"/api/sessions/{session_id}/modules", {"module": "custom", "enable": True})
        except Exception:
            mod_res = {}
        return {
            "ok": True,
            "hook": res.get("hook"),
            "enabled_modules": mod_res.get("enabled_modules"),
            "tip": "Hook 规则已下发并持久化。触发对应方法后可用 query_events(module='custom', only_risk=False) 查看捕获记录。",
        }

    # ---------------- 6. 合规问题聚合与报告导出 ----------------

    @tool(
        "summarize_compliance_issues",
        "面向结论的合规问题聚合清单（无需逐条读取几百条原始事件）。自动分页拉全会话事件并按「主要规则+模块+操作」分组。"
        "only_risk=True 仅统计 verdict_level != 'none' 的违规事件，False 统计全部行为；module 可选模块过滤；"
        "agreed=False 仅统计同意前事件（事件 agreed=False），agreed=True 仅统计同意后事件，None 不过滤；"
        "max_issues 返回条目上限（最大 100）。event_count 为事件条数，merged_hits 为累加 count 的合并调用次数。"
        "返回问题清单（含级别、证据截图 URL、栈顶样本与整改建议）、severity_counts、top_sdks 及可直接复述给用户的 summary_text。",
    )
    def summarize_compliance_issues(
        session_id: str,
        only_risk: bool = True,
        module: str = "",
        agreed: Optional[bool] = None,
        max_issues: int = 30,
        include_sample_stack: bool = True,
    ) -> dict:
        if not session_id:
            raise ValueError("session_id 不能为空")
        try:
            from island.core.report import RULE_DESC
        except Exception:
            RULE_DESC = {}
        rule_names = {r["rule_id"]: r["name"] for r in RULES_META}
        rule_advice = {
            rid: (vals[2] if isinstance(vals, (tuple, list)) and len(vals) >= 3 else "")
            for rid, vals in (RULE_DESC or {}).items()
        }
        level_rank = {"high": 0, "medium": 1, "low": 2, "none": 3}
        max_issues = max(1, min(int(max_issues), 100))
        page_limit = 2000
        safety_cap = 100000

        detail = client.get(f"/api/sessions/{session_id}")
        state = detail.get("state") or {}
        sess_info = detail.get("session") or {}
        markers_raw = detail.get("markers") or []

        all_events: list[dict] = []
        after_id = 0
        markers_from_events: list = []
        while len(all_events) < safety_cap:
            data = client.get(
                f"/api/sessions/{session_id}/events",
                params={"after_id": after_id, "only_risk": False, "limit": page_limit},
            )
            page = data.get("events") or []
            if not markers_from_events and data.get("markers"):
                markers_from_events = data["markers"]
            if not page:
                break
            all_events.extend(page)
            page_ids = [int(e["id"]) for e in page if e.get("id") is not None]
            next_after = max(page_ids) if page_ids else after_id
            if len(page) < page_limit or next_after <= after_id:
                break
            after_id = next_after
        all_events = all_events[:safety_cap]
        if not markers_raw:
            markers_raw = markers_from_events

        risk_events_total = sum(1 for e in all_events if (e.get("verdict_level") or "none") != "none")
        filtered: list[dict] = []
        for ev in all_events:
            lv = ev.get("verdict_level") or "none"
            if only_risk and lv == "none":
                continue
            if module and ev.get("module") != module:
                continue
            if agreed is not None and bool(ev.get("agreed")) != bool(agreed):
                continue
            filtered.append(ev)

        severity_counts = {"high": 0, "medium": 0, "low": 0, "none": 0}
        pre_risk_groups: set = set()
        pre_risk_count = 0
        for ev in filtered:
            lv = ev.get("verdict_level") or "none"
            severity_counts[lv] = severity_counts.get(lv, 0) + 1
            if lv != "none" and not ev.get("agreed"):
                pre_risk_count += 1

        def _rule_entries(ev: dict) -> list[dict]:
            out = []
            for r in ev.get("rules") or []:
                if isinstance(r, dict):
                    out.append(r)
                elif isinstance(r, str) and r:
                    out.append({"rule_id": r, "name": rule_names.get(r, r), "level": ev.get("verdict_level")})
            if not out and (ev.get("verdict_level") or "none") != "none":
                out.append({"rule_id": "R1", "name": rule_names.get("R1", "违规"), "level": ev.get("verdict_level")})
            return out

        groups: dict[tuple, dict] = {}
        for ev in filtered:
            entries = _rule_entries(ev)
            primary_rid = str(entries[0].get("rule_id") or "R?") if entries else "NONE"
            primary_name = (entries[0].get("name") if entries else "") or rule_names.get(primary_rid, "常规未命中行为")
            mod = ev.get("module") or ""
            act = ev.get("action") or ""
            key = (primary_rid, mod, act)
            g = groups.get(key)
            if g is None:
                msg_label = str(ev.get("messages") or "").strip().splitlines()[0] if ev.get("messages") else ""
                msg_label = msg_label.split("（权限拒绝抛出异常被拦截", 1)[0]
                action_label = msg_label[:40] if msg_label else (act or mod or "未知操作")
                g = {
                    "key": key,
                    "rule_ids": [],
                    "primary_rule_id": primary_rid,
                    "rule_name": primary_name,
                    "module": mod,
                    "module_label": MODULE_LABELS.get(mod, mod),
                    "action": act,
                    "title": f"{primary_name} - {action_label}",
                    "level": "none",
                    "event_count": 0,
                    "merged_hits": 0,
                    "first_ts_ms": None,
                    "last_ts_ms": None,
                    "pre_consent_count": 0,
                    "post_consent_count": 0,
                    "subjects": {},
                    "sdk_related": False,
                    "rule_reasons": [],
                    "perm_states": [],
                    "sample_args": [],
                    "screenshots": [],
                    "sample_stack": "",
                    "recommendation": rule_advice.get(primary_rid, ""),
                }
                groups[key] = g
            for entry in entries:
                rid = str(entry.get("rule_id") or "")
                if rid and rid not in g["rule_ids"]:
                    g["rule_ids"].append(rid)
                reason = str(entry.get("reason") or "").strip()
                if reason and reason not in g["rule_reasons"] and len(g["rule_reasons"]) < 3:
                    g["rule_reasons"].append(reason)
            ps = str(ev.get("perm_state") or "").strip()
            if ps and ps not in g["perm_states"] and len(g["perm_states"]) < 4:
                g["perm_states"].append(ps)
            ev_lv = ev.get("verdict_level") or "none"
            if level_rank.get(ev_lv, 3) < level_rank.get(g["level"], 3):
                g["level"] = ev_lv
            try:
                cnt = max(1, int(ev.get("count") or 1))
            except Exception:
                cnt = 1
            g["event_count"] += 1
            g["merged_hits"] += cnt
            ts = ev.get("ts_ms")
            if ts is not None:
                try:
                    ts_val = int(ts)
                    g["first_ts_ms"] = ts_val if g["first_ts_ms"] is None else min(g["first_ts_ms"], ts_val)
                    g["last_ts_ms"] = ts_val if g["last_ts_ms"] is None else max(g["last_ts_ms"], ts_val)
                except Exception:
                    pass
            if bool(ev.get("agreed")):
                g["post_consent_count"] += 1
            else:
                g["pre_consent_count"] += 1
                if ev_lv != "none":
                    pre_risk_groups.add(key)
            sub = ev.get("subject") or "未知主体"
            g["subjects"][sub] = g["subjects"].get(sub, 0) + 1
            if ev.get("is_third_party"):
                g["sdk_related"] = True
            arg = ev.get("arg")
            if arg:
                arg_s = str(arg)[:150]
                if arg_s and arg_s not in g["sample_args"] and len(g["sample_args"]) < 2:
                    g["sample_args"].append(arg_s)
            sc = ev.get("screenshot")
            if sc and sc not in g["screenshots"] and len(g["screenshots"]) < 3:
                g["screenshots"].append(sc)
            if include_sample_stack and not g["sample_stack"] and ev.get("stacks"):
                g["sample_stack"] = _stack_top(ev.get("stacks"), 8)

        sorted_groups = sorted(
            groups.values(),
            key=lambda g: (level_rank.get(g["level"], 3), -g["merged_hits"], -g["event_count"]),
        )
        issues = []
        for g in sorted_groups[:max_issues]:
            issues.append({
                "rule_ids": g["rule_ids"],
                "module": g["module"],
                "action": g["action"],
                "title": g["title"],
                "level": g["level"],
                "event_count": g["event_count"],
                "merged_hits": g["merged_hits"],
                "first_ts_ms": g["first_ts_ms"],
                "last_ts_ms": g["last_ts_ms"],
                "pre_consent_count": g["pre_consent_count"],
                "post_consent_count": g["post_consent_count"],
                "top_subjects": [
                    {"subject": s, "count": c}
                    for s, c in sorted(g["subjects"].items(), key=lambda kv: -kv[1])[:3]
                ],
                "sdk_related": g["sdk_related"],
                "rule_reasons": g["rule_reasons"],
                "perm_states": g["perm_states"],
                "sample_args": g["sample_args"],
                "evidence_screenshots": g["screenshots"],
                "evidence_urls": [f"{client.base_url}/api/evidence/{fn}" for fn in g["screenshots"]],
                "sample_stack": g["sample_stack"] if include_sample_stack else "",
                "recommendation": g["recommendation"],
            })

        sdk_stats: dict[str, dict] = {}
        for ev in filtered:
            if not ev.get("is_third_party"):
                continue
            sub = ev.get("subject") or "未知SDK"
            st = sdk_stats.setdefault(sub, {"subject": sub, "count": 0, "merged_hits": 0})
            st["count"] += 1
            try:
                st["merged_hits"] += max(1, int(ev.get("count") or 1))
            except Exception:
                st["merged_hits"] += 1
        top_sdks = sorted(sdk_stats.values(), key=lambda x: -x["merged_hits"])[:5]

        package = state.get("package") or sess_info.get("package") or ""
        session_status = state.get("status") or sess_info.get("status") or ""
        sess_agreed = bool(state.get("agreed", sess_info.get("agreed", False)))
        t0_ts_ms = state.get("t0_ts_ms", sess_info.get("t0_ts_ms"))
        matched_n = len(filtered)
        scope_label = "风险事件" if only_risk else "行为事件"
        markers = [
            {"kind": m.get("kind"), "label": m.get("label"), "ts_ms": m.get("ts_ms")}
            for m in markers_raw
        ]

        if not all_events:
            summary_text = (
                f"会话 {session_id}（包名 {package or '未知'}）当前未采集到任何事件，无法生成违规问题清单。"
                f"请确认 Hook 会话处于 running 状态且目标模块已开启，或先在 App 内触发相关操作后再调用本工具。"
            )
        elif matched_n == 0:
            summary_text = (
                f"该会话共扫描到 {len(all_events)} 条行为事件（其中风险事件 {risk_events_total} 条），"
                f"但按当前过滤条件（only_risk={only_risk}, module={module or '全部'}, agreed={agreed}）未匹配到任何{scope_label}。"
                f"建议放宽过滤条件（如 agreed=None、module='' 或 only_risk=False）后重新汇总。"
            )
        else:
            top_titles = "；".join(f"{g['title']}（{g['merged_hits']}次，{g['level']}）" for g in sorted_groups[:3])
            summary_text = (
                f"该会话（包名 {package or '未知'}，状态 {session_status}）共扫描 {len(all_events)} 条事件，其中风险事件 {risk_events_total} 条；"
                f"当前过滤范围内共 {matched_n} 条{scope_label}，聚合为 {len(sorted_groups)} 类问题。"
                f"其中在同意隐私政策前发生 {pre_risk_count} 次违规收集（涉及 {len(pre_risk_groups)} 类问题）。"
                f"主要问题包括：{top_titles}。"
            )
            if top_sdks:
                sdk_brief = "、".join(f"{s['subject']}（{s['count']}条）" for s in top_sdks[:3])
                summary_text += f" 涉及第三方 SDK 违规/收集主体主要为：{sdk_brief}，建议优先升级 SDK 版本并延迟至同意后初始化。"
            else:
                summary_text += " 建议结合整改建议将采集行为收敛至隐私政策同意回调之后，并用 export_report 导出正式报告。"

        return {
            "session_id": session_id,
            "package": package,
            "session_status": session_status,
            "agreed": sess_agreed,
            "t0_ts_ms": t0_ts_ms,
            "total_events_scanned": len(all_events),
            "risk_events_total": risk_events_total,
            "matched_events_in_filter": matched_n,
            "issues_returned": len(issues),
            "has_more_issues": len(sorted_groups) > max_issues,
            "severity_counts": severity_counts,
            "top_sdks": top_sdks,
            "markers": markers,
            "summary_text": summary_text,
            "issues": issues,
        }

    # ---------------- 6b. 报告导出 ----------------

    @tool("export_report", "导出指定会话的隐私合规检测报告，返回本地文件绝对路径。format 支持 word（含截图、调用栈与整改建议）或 excel（问题汇总+全量轨迹双 Sheet）。")
    def export_report(session_id: str, format: str = "word", output_dir: str = "") -> dict:
        fmt = format.lower().strip()
        if fmt not in ("word", "excel"):
            raise ValueError("format 仅支持 word 或 excel")
        content = client.get(f"/api/sessions/{session_id}/export/{fmt}", raw_bytes=True, timeout=120.0)
        ext = "docx" if fmt == "word" else "xlsx"
        out_dir = Path(output_dir) if output_dir else (DATA_DIR / "reports")
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / f"{session_id}_privacy_report.{ext}"
        out_path.write_bytes(content)
        return {"format": fmt, "path": str(out_path), "size": len(content)}

    # ---------------- 7. MCP Prompts（合规检测 SOP 模板） ----------------

    prompt_params = inspect.signature(srv.prompt).parameters

    def prompt(name: str, description: str):
        kwargs: dict[str, Any] = {"name": name, "description": description}
        kwargs = {k: v for k, v in kwargs.items() if k in prompt_params}
        return srv.prompt(**kwargs)

    @prompt("compliance_first_launch_audit", "首启『同意隐私政策前违规收集』专项检测 SOP：覆盖 Root/非 Root 注入选路、权限预清理、隐私弹窗停留取证、T0 同意标记、聚合汇总与导出全流程。")
    def compliance_first_launch_audit(package: str, serial: str = "") -> str:
        serial_arg = f'"{serial}"' if serial else '""（默认设备）'
        return f"""# 首启「同意隐私政策前违规收集」专项 SOP（目标包名：{package}，设备 serial：{serial_arg}）

你是 Android 隐私合规检测 Agent。请严格按以下步骤调用 CamilleLand MCP 工具执行，绝不凭猜测点击坐标：

## 1. 环境预检与注入通道选路
- 调用 `get_health()` 确认后端健康、Frida 版本与可用模块列表。
- 调用 `env_check(serial="{serial}")` 与 `frida_server_status(serial="{serial}")` 判断 Root / frida-server 状态：
  - **Root / full access**：调用 `control_frida_server(serial="{serial}", action="start")` 确保 server 运行。
  - **非 Root / jailed（受限不可注入）**：禁止直接用普通 am_attach 注入，改用 Gadget 通道：
    - 方式 A：`inject_gadget(serial="{serial}", package="{package}")` 拿到 `job_id`，再用 `gadget_job_status(job_id=..., wait_seconds=60)` 轮询直至 `status=done` 获取后台会话（若需重新拉起会话则 `start_session(package="{package}", device_serial="{serial}", launch_mode="gadget")`）。
    - 方式 B：已装好 Gadget 包时直接 `start_session(package="{package}", device_serial="{serial}", launch_mode="gadget")`。
    - 注意：inject_gadget 会卸载重装重签名 APK（仅用于测试机/授权 App，会丢本地数据）。同设备并发注入会被后端以 **409 拒绝，这是正常的并发保护**，遇到 409 先查询已有任务/会话状态，不要反复重试注入。

## 2. 权限与数据初始化（复现纯净首启）
- 调用 `manage_permissions(serial="{serial}", package="{package}", action="status")` 查看权限现状。
- Root 设备调用 `start_session(package="{package}", device_serial="{serial}", clear_data=True, launch_mode="am_attach")` 清数据冷启动抢注入。
- 非 Root 设备若 `pm clear` 受限（国产 ROM 降级记 marker 而非真清数据），先用 `manage_permissions(serial="{serial}", package="{package}", action="all_revoke")` 撤销运行时权限并手动退出账号/清理缓存后，以 `clear_data=False` 启动；关注 markers 中的降级提示。

## 3. 隐私弹窗停留取证（严禁先点「同意」！）
- **绝对不要在记录同意前基线前点击『同意』！** 先让隐私政策弹窗原样停留 10~20 秒（SDK 自启动常在此时触发）。
- 调用 `get_screen(serial="{serial}", grid=True)` 查看弹窗并记录坐标（此阶段除查看外不要点同意/拒绝导致流程提前结束）。
- 调用 `query_events(session_id=..., only_risk=True, agreed=False, limit=100)` 拉取同意前违规事件（事件 `agreed=False` 表示同意前）；也可用 `summarize_compliance_issues(session_id=..., only_risk=True, agreed=False)` 先做中期小结。

## 4. 点击同意并立即标记 T0
- 通过 `get_screen(serial="{serial}", grid=True)` 计算『同意』按钮像素坐标，调用 `tap_screen(x=..., y=..., serial="{serial}")` 点击。
- **点击后立即**调用 `mark_agreed(session_id=..., agreed=True, source="mcp")` 记录 T0 时间戳。
- 同意后再用 `get_screen` / `tap_screen` / `press_key` 正常浏览几个核心页面（首页、我的、设置等），制造同意后对照样本。

## 5. 复核、动态验证与报告导出
- 调用 `summarize_compliance_issues(session_id=..., only_risk=True, max_issues=30)` 与 `summarize_compliance_issues(session_id=..., only_risk=True, agreed=False)` 获取按规则聚合的问题清单、证据截图 URL 与整改建议；用 `get_event_detail(session_id=..., event_id=..., include_screenshot=True)` 抽查关键证据截图与完整堆栈。
- 若发现疑似漏报接口（如特定自定义 SDK 方法），可调用 `add_custom_hook(session_id=..., class_name=..., method_name=..., args=[...], messages=...)` 下发临时 Hook 后复现操作，再用 `query_events(module="custom", only_risk=False)` 验证（验证完注意清理/评估持久化规则影响）。
- 检测完成后调用 `stop_session(session_id=...)`，再调用 `export_report(session_id=..., format="word")` 和 `export_report(session_id=..., format="excel")` 导出报告，向用户复述 `summary_text` 核心结论与文件路径。"""

    @prompt("permission_dialog_compliance_audit", "权限弹窗合规专项 SOP：验证权限申请时机（是否弹框前偷跑）、拒绝后是否继续读取、授权后是否超范围收集。")
    def permission_dialog_compliance_audit(package: str, serial: str = "") -> str:
        return f"""# 权限弹窗合规专项 SOP（目标包名：{package}，serial="{serial}"）

目标：验证 App 权限申请时机是否合规（先弹框说明后调用接口 vs 弹框前偷读）、用户拒绝后是否偷跑、授权后是否超范围高频收集。

## 1. 预置权限与启动 Hook 会话
- 调用 `manage_permissions(serial="{serial}", package="{package}", action="status")` 记录初始权限状态。
- 针对目标权限撤销（keys 可选：location, camera, mic, contacts, phone, sms, storage, calendar, notify），例如测定位：
  `manage_permissions(serial="{serial}", package="{package}", action="revoke", keys=["location"])`
- 调用 `start_session(package="{package}", device_serial="{serial}", clear_data=False, use_modules=["permission", "location", "system", "phone", "media", "camera", "bluetooth", "custom"])` 启动会话（**use_modules 必须包含 `permission`**，如测其他敏感接口一并加入对应模块；不确定模块名先 `get_health()`）。

## 2. 阶段 A：观察弹框前是否偷跑敏感接口
- 用 `get_screen(serial="{serial}", grid=True)` 观察是否出现系统权限弹窗；在出现弹框后**先不要点击任何按钮**，停留 5~10 秒。
- 调用 `query_events(session_id=..., module="permission", only_risk=False, include_stack=True, limit=100)` 找到 `requestPermissions` 系统弹框请求事件，记录其 `id` 与 `ts_ms`（记为 T_req）。
- 调用 `query_events(session_id=..., only_risk=False, module="", limit=200)`（或按对应敏感模块如 `location` 查询）检查 **id < T_req 或 ts_ms < T_req 且并非用户已触发业务所必需**的敏感接口调用：
  - 若敏感接口读取发生在系统权限弹框之前，属于「未授权先读取/绕过弹框申请」高风险行为；注意：若先前无权限直接读取会失败或抛 SecurityException，也记录其调用意图。
  - 同步检查隐私政策同意前是否申请权限（命中规则 R3「同意前申请敏感权限」）。

## 3. 阶段 B：点击「不允许/拒绝」后是否偷跑
- 在 `get_screen` 中定位「不允许 / 拒绝 / 暂不」按钮坐标，调用 `tap_screen(x=..., y=..., serial="{serial}")` 点击拒绝（若弹「不再询问」先不勾选）。
- 继续浏览页面并静置约 15~30 秒，然后调用：
  - `query_events(session_id=..., only_risk=False, limit=100)` 检查拒绝时间点之后是否仍反复调用被拒绝的敏感接口（如定位、通讯录、剪贴板）。
  - 开启 R5 时，权限处于 `denied` 状态的敏感读取（事件 `perm_state="denied"`）会自动命中 R5 风险，可直接用 `only_risk=True` 拉取；另可留意权限申请弹窗未返回前 5 秒内抢跑读取的时序违规。
  - 可对比 `manage_permissions(serial="{serial}", package="{package}", action="status")` 确认权限确实处于 denied 状态。

## 4. 阶段 C：授权后对照测试（超范围/高频收集）
- 通过系统弹窗允许或调用 `manage_permissions(serial="{serial}", package="{package}", action="grant", keys=[...])` 授予目标权限。
- 在**未触发相关具体业务**的页面静置 30~60 秒，用 `query_events(session_id=..., only_risk=False, module="<对应模块>", limit=100)` 检查后台是否高频读取（结合 R4 阈值，可用 `rules_config()` 查看 `thresholds`）。
- 调用 `get_event_detail(session_id=..., event_id=..., include_screenshot=True)` 核查关键事件的调用栈与截图，确认是 App 业务代码还是第三方 SDK 发起（看 `subject` 与 `is_third_party`）。

## 5. 汇总与导出
- 调用 `summarize_compliance_issues(session_id=..., only_risk=True)` 和 `summarize_compliance_issues(session_id=..., module="permission", only_risk=False)` 输出问题聚合、证据 URL 与整改建议。
- 调用 `export_report(session_id=..., format="word")` 与 `export_report(session_id=..., format="excel")` 导出报告；测试结束后可调用 `manage_permissions` 恢复权限基线并 `stop_session(session_id=...)`。"""

    @prompt("sdk_tracking_audit", "第三方 SDK 私自收集与高频超范围检测 SOP：静置区分 App 业务与 SDK 自启动轮询、R2/R4 阈值核查与恢复、SDK 归属聚合。")
    def sdk_tracking_audit(package: str, serial: str = "") -> str:
        return f"""# 第三方 SDK 私自收集与高频超范围检测 SOP（目标包名：{package}，serial="{serial}"）

目标：揪出第三方 SDK 私自收集（尤其同意前初始化偷跑）与后台高频轮询行为，准确定位 SDK 归属并给出整改建议。

## 1. 全模块启动会话（不预授权业务）
- 先调用 `get_health()` 获取全部合法模块名列表。
- 用 `manage_permissions(serial="{serial}", package="{package}", action="revoke")` 撤销非必要敏感权限（避免干扰基线，也可按需保留对照）。
- 调用 `start_session(package="{package}", device_serial="{serial}", clear_data=True, use_modules=None)`（`use_modules=None` 即默认开启全部 12 个模块）。非 Root 无 server 环境改走 `inject_gadget` + `gadget_job_status` 或 `start_session(launch_mode="gadget")`。

## 2. 静置观测：区分 App 主动业务与 SDK 自启动/轮询
- 隐私弹窗出现后**不要点同意**，静置 15 秒：调用 `query_events(session_id=..., agreed=False, only_risk=True, limit=100)` 抓取同意前自启动行为。
- 通过 `get_screen` 点击「同意」后**立即** `mark_agreed(session_id=..., agreed=True)`。
- 之后**将 App 停留在首页且完全不进行任何触摸操作（静置 60 秒）**。这段时间捕获到的网络/设备信息/位置/剪贴板读取，极大概率为 SDK 自启动或后台定时轮询，而非用户触发的业务行为。
- 再对比手动触发具体业务（如点击搜索、地图页）前后的调用差异，区分正常业务调用。

## 3. 规则阈值核查与 SDK 维度过滤
- 调用 `rules_config()`（updates 留空）查看当前 R1~R5 配置：
  - R2「第三方SDK私自收集」默认 medium（同意前命中 R2 会升为 high）。
  - R4「高频/超范围读取」默认 `thresholds` 如 `{{"default": 3, "clipboard": 10}}`（10 秒窗口内累计 count 超阈值触发）。
  - R5「权限未授予/申请中读取」默认 medium：对应权限状态为 `denied` 仍调用敏感接口，或 `requestPermissions` 发起后 5 秒窗口内未确认授予即抢跑读取时命中（依据事件 `perm_state` 与权限申请时间窗判定）。
- 如需做高频敏感度测试，可临时调用 `rules_config(updates={{"R4": {{"enabled": True, "level": "high", "thresholds": {{"default": 2}}}}}})` 后复测；**测试结束前必须调用 `rules_config(updates=<原始配置>)` 恢复原阈值与等级**，并在报告中注明测试期阈值调整。
- 用 `query_events(session_id=..., subject="<SDK名或关键字>", only_risk=False, limit=100)` 按 `subject` 过滤特定 SDK；结合 `is_third_party=True` 与 `subject != "APP本身"` 筛选第三方行为。`subject` 是宽泛子串匹配，注意核对完整堆栈包名前缀确认归属。

## 4. 取证与归属确认
- 对疑似 SDK 私自收集事件调用 `get_event_detail(session_id=..., event_id=..., include_screenshot=True)`，查看完整 `stacks`（找到 SDK 包名如 com.amap / com.baidu / com.umeng 等）和取证截图，核对隐私政策披露清单是否包含该 SDK 与该用途。
- 若内置 Hook 未覆盖某 SDK 私有接口，可用 `add_custom_hook(session_id=..., class_name=..., method_name=...)` 定向 Hook 后复测。

## 5. 汇总 SDK 归属与导出报告
- 调用 `summarize_compliance_issues(session_id=..., only_risk=True, max_issues=50)`：读取返回的 `top_sdks`（Top 5 第三方主体）、各 issue 的 `top_subjects` / `sdk_related` / `merged_hits`（合并调用次数）与 `recommendation`。
- 调用 `rules_config` 确认阈值已恢复后，执行 `export_report(session_id=..., format="word")` 与 `export_report(session_id=..., format="excel")` 导出报告。"""

    @prompt("non_root_injection_guide", "非 Root 真机注入选路与排障 SOP：jailed 含义、Gadget 重打包风险与限制、国产 ROM 安装确认页处理、INTERNET 权限与 409 并发说明。")
    def non_root_injection_guide() -> str:
        return """# 非 Root 真机注入选路与排障 SOP（CamilleLand 工具实操指南）

当测试手机无 Root / 无法解锁 BL，或 Frida 注入报受限时使用本指南。核心工具：`list_devices`、`env_check`、`frida_server_status`、`control_frida_server`、`inject_gadget`、`gadget_job_status`、`start_session`、`manage_permissions`、`get_screen`、`tap_screen`。

## 1. 先判状态：理解 jailed 与预检拦截
- 调用 `env_check(serial="<设备序列号>")` 和 `frida_server_status(serial=...)`。
- `frida_server_status` 返回的 `access`：
  - `full`：Root frida-server 可用，直接 `control_frida_server(serial=..., action="start")` 后走普通 `start_session(package=..., launch_mode="am_attach")`。
  - `jailed`：非 Root 受限环境（无 Root 权限运行 server 或仅 adb shell 权限受限）。此时 server 无法跨进程 attach 其他 App，普通 `start_session`（am_attach / attach / spawn）会被后端预检拦截并返回提示，不要反复重试普通模式。
- 若手机**已 Root**但 server 未启动：直接调用 `control_frida_server(serial=..., action="start")`（会自动下载匹配本机 Frida 版本的 server 并部署，首次约 1~3 分钟），不要走 Gadget 重打包。

## 2. 非 Root 普通 App：inject_gadget 重打包注入
- 调用 `inject_gadget(serial="<序列号>", package="<包名>")`（也可传 `apk_path` 指定本地 APK；`grant_runtime_permissions=True` 可在安装后预授权运行时权限）。
- 流程自动完成：拉取 APK → apktool 反编译 → 注入 `libfrida-gadget.so` → 重签名 → 卸载原包并安装重签包 → 自动创建 Gadget Hook 会话。
- **重要限制与副作用（执行前向用户说明）**：
  - 会**卸载并重装重签名 APK**，原 App 本地数据与登录态会丢失，仅用于测试机与明确授权的 App；系统应用/依赖原始签名的登录 SDK（微信/支付等）可能不可用。
  - **加固壳（360/腾讯乐固/爱加密等）或强签名校验 App** 重打包后可能闪退或触发风控，若启动即闪退应换未加固测试包或 Root 设备。
  - Gadget 运行要求 App 声明 `INTERNET` 权限：**CamilleLand 后端已自动往二进制 AndroidManifest.xml 补入 INTERNET 权限**，无需手工改包。
  - **同设备并发注入会被后端以 HTTP 409 拒绝，属正常并发保护**：不要并发调用多个 `inject_gadget` 或对同一设备反复 `start_session`。

## 3. 国产 ROM（ColorOS / MIUI / OriginOS 等）安装页排障
- 安装重签 APK 时，ColorOS 等系统常弹出「安装增强防护」「深度扫描/安全检测」「风险提醒，仍然安装」等确认页，或默认阻止 USB 安装。
- `inject_gadget` 的安装超时已放宽至 **600 秒**，不要因为 1~2 分钟没结束就中断任务；用 `gadget_job_status(job_id=..., wait_seconds=60)` 持续查看进度。
- 出现确认页时：调用 `get_screen(serial="<序列号>", grid=True)` 查看屏幕文字与按钮位置，用 `tap_screen(x=..., y=..., serial="<序列号>")` 点击「仍然安装 / 继续安装 / 完成」。若按钮需要人脸识别/锁屏密码或脚本多次点击无效，**请人工在手机上点击确认**。
- 若手机完全禁止 USB 安装或人工也无法安装，则改用系统自带包/可卸载预装渠道，或换用 `manage_permissions` 做无 Hook 权限测试。

## 4. Gadget 独立端口、自动重连与任务栈清理
- **独立随机端口**：每次 `inject_gadget` 构建默认写入独立随机高位端口（20000~55000，可通过 `gadget_port` 指定），避免多个测试包后台并存时都监听 27042 导致 `adb forward` 连到别的 App 的 Gadget。
- **自动重试与真实完成状态**：`inject_gadget` 安装后自动建会话若失败/超时/未进入 running，会停止该失败会话并退避重试，最多 3 次；仅当会话真正 `running` 任务才置 `done`，3 次全失败则任务 `status=error`。
- **端口记忆**：后端会按「设备+包名」记忆最近一次 Gadget 端口，后续直接 `start_session(package=..., device_serial="<序列号>", launch_mode="gadget")` 不传 `gadget_port` 也会自动找回（也可显式传 `gadget_port`）。
- 重连前会自动执行 force-stop、同步等待进程退出并清理残留任务栈（避免冷启动恢复到非首页旧 Activity 或旧 socket 占用）。
- 若手动重连仍偶发超时或 `status` 未变 running：先调用 `stop_session(session_id=...)` 清理旧会话，稍候重试 `start_session(package=..., device_serial=..., launch_mode="gadget", wait_ready_seconds=30)`；仍失败则检查 `get_screen` 看 App 是否闪退在启动页/签名校验页。

## 5. 只想测权限授予/拒绝时：无需 Hook 注入
- 若测试目标只是「权限弹窗授予/拒绝后 App 的界面表现、是否崩溃或阻断核心功能」，完全不需要 Gadget 重打包或 Frida：
  - 直接 `manage_permissions(serial=..., package=..., action="revoke" / "grant" / "all_revoke", keys=[...])` 改变权限状态；
  - 配合 `press_key`（如 KEYCODE_BACK 退出重进或杀进程重启后 `get_screen`）与 `tap_screen` 观察功能表现。此方式零重打包、不丢数据、不闪退。"""

    return srv


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="CamilleLand MCP Server（兼容 mcp 1.x / 2.x）")
    parser.add_argument("--transport", choices=["stdio", "streamable-http"], default="stdio", help="MCP 传输方式（默认 stdio）")
    parser.add_argument("--base-url", default=None, help="CamilleLand 后端地址（默认取环境变量 CAMILLE_BASE_URL 或 http://127.0.0.1:18765）")
    parser.add_argument("--host", default="127.0.0.1", help="streamable-http 监听地址（默认仅本机回环 127.0.0.1）")
    parser.add_argument("--port", type=int, default=18766, help="streamable-http 监听端口（默认 18766）")
    args = parser.parse_args()

    if args.base_url:
        os.environ["CAMILLE_BASE_URL"] = args.base_url

    # 确保任何 httpx 本地请求都不受环境代理影响，且避免 httpx INFO 日志刷屏 stderr
    os.environ["NO_PROXY"] = "127.0.0.1,localhost"
    os.environ["no_proxy"] = "127.0.0.1,localhost"
    logging.getLogger("httpx").setLevel(logging.WARNING)

    srv = build_server(IslandClient(base_url=args.base_url))

    if args.transport == "stdio":
        # stdio 下严禁向 stdout 打印任何非协议内容
        srv.run(transport="stdio")
        return

    if args.host not in ("127.0.0.1", "localhost"):
        print("[WARN] 非回环监听未内置身份鉴权，请勿暴露到公网或不可信网络。", file=sys.stderr, flush=True)

    # 区分 mcp 1.x（通过 settings.host/port）与 mcp 2.x（run 直接接收 host/port 关键字参数）
    if _BaseMCPServer.__name__ == "FastMCP" and hasattr(srv, "settings"):
        srv.settings.host = args.host
        srv.settings.port = args.port
        srv.run(transport="streamable-http")
    else:
        srv.run(transport="streamable-http", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
