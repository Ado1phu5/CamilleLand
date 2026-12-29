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

from island.core.models import DATA_DIR, MODULE_LABELS, MODULES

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
        "【高危副作用：会卸载并重装重签名 APK】非 Root 免 frida-server 注入：自动拉取设备 APK（或读取指定本地 APK 路径）→ apktool 反编译 → 注入 libfrida-gadget.so → 重签名安装 → 后台自动创建 Gadget Hook 会话。"
        "返回 job_id，随后用 gadget_job_status(job_id, wait_seconds=60) 轮询直至 status=done 并拿到 session_id。"
        "仅支持包名（不支持纯数字 PID）。加固壳/强签名校验 App 重打包后可能闪退。",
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
        "查看（updates 留空）或更新合规判定规则配置（R1 同意前收集、R2 第三方 SDK 私自收集、R3 同意前敏感权限、R4 高频超范围读取）。"
        "示例更新：updates={'R4': {'enabled': True, 'level': 'high', 'thresholds': {'default': 5}}}，支持部分字段合并。",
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
        "额外支持 verdict_level（high/medium/low/none）、subject（如 SDK 名或 APP本身）、agreed（True=仅同意前、False=仅同意后）过滤。"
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

    # ---------------- 6. 报告导出 ----------------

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
