"""FastAPI 应用入口：REST + WebSocket + 静态托管。"""

import asyncio
import time
import json
import re
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

import frida
from fastapi import Body, FastAPI, File, HTTPException, Query, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from island.core.device import (
    _run_adb,
    _text,
    check_device_readiness,
    check_env,
    frida_server_status,
    get_permission_state,
    list_devices,
    list_packages,
    list_processes,
    manage_permissions,
    shizuku_status,
    start_frida_server,
    stop_frida_server,
    wireless_adb,
)
from island.core.gadget import (
    UPLOADS_DIR,
    connect_gadget_session_with_retry,
    get_job,
    log_gadget_job,
    submit_gadget_job,
)
from island.core.models import DATA_DIR, MODULE_LABELS, MODULES, PROJECT_ROOT
from island.core.report import export_excel, export_word
from island.server.manager import SessionManager
from island.server.schemas import (
    AgreedBody,
    KeyBody,
    ModuleBody,
    SdkRulesBody,
    SessionCreateBody,
    TapBody,
)

EVIDENCE_DIR = DATA_DIR / "evidence"
REPORTS_DIR = DATA_DIR / "reports"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
WEB_DIST = PROJECT_ROOT / "web" / "dist"

manager = SessionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    manager.set_loop(asyncio.get_running_loop())
    yield


app = FastAPI(title="Camille Island API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/api/evidence", StaticFiles(directory=str(EVIDENCE_DIR)), name="evidence")


_health_dev_cache = {"ts": 0.0, "count": 0}


@app.get("/api/health")
def health():
    now = time.time()
    if now - _health_dev_cache["ts"] < 5.0:
        dev_count = _health_dev_cache["count"]
    else:
        try:
            out = _run_adb(["devices"], timeout=3).decode("utf-8", "ignore")
            dev_count = sum(1 for ln in out.splitlines()[1:] if ln.strip().endswith("\tdevice") or (len(ln.split()) == 2 and ln.split()[1] == "device"))
        except Exception:
            dev_count = 0
        _health_dev_cache["ts"] = now
        _health_dev_cache["count"] = dev_count
    return {
        "ok": True,
        "frida_version": getattr(frida, "__version__", "16.5.9"),
        "device_count": dev_count,
        "web_built": (WEB_DIST / "index.html").is_file(),
    }


@app.get("/api/env")
def api_env(serial: str = "", host: str = ""):
    return check_env(serial=serial or None, host=host or None)


@app.get("/api/devices")
def api_devices():
    return list_devices()


@app.get("/api/devices/frida-server/status")
def api_frida_server_status(serial: str = Query(default="")):
    return frida_server_status(serial or None)


@app.post("/api/devices/env-check")
def api_device_env_check(body: dict = Body(default={})):
    serial = body.get("serial") or None
    try_adb_root = bool(body.get("try_adb_root", False))
    return check_device_readiness(serial, try_adb_root=try_adb_root)


@app.post("/api/devices/frida-server")
def api_frida_server_control(body: dict = Body(...)):
    serial = body.get("serial") or None
    action = body.get("action") or "start"
    port = int(body.get("port") or 27042)
    if action == "stop":
        return stop_frida_server(serial)
    return start_frida_server(serial, port=port)


@app.post("/api/devices/wireless")
def api_devices_wireless(body: dict = Body(...)):
    return wireless_adb(
        action=body.get("action") or "connect",
        address=body.get("address") or "",
        code=body.get("code") or "",
        serial=body.get("serial") or None,
    )


@app.get("/api/devices/shizuku")
def api_devices_shizuku(serial: str = Query(default="")):
    return shizuku_status(serial or None)


@app.get("/api/devices/permissions")
def api_get_permissions(serial: str = Query(default=""), package: str = Query(default="")):
    return get_permission_state(serial or None, package)


@app.post("/api/devices/permissions")
def api_manage_permissions(body: dict = Body(...)):
    return manage_permissions(
        body.get("serial") or None,
        body.get("package") or "",
        action=body.get("action") or "grant",
        keys=body.get("keys") or [],
    )


@app.post("/api/gadget/upload")
async def api_gadget_upload(file: UploadFile = File(...)):
    name = Path(file.filename or "app.apk").name
    if not name.lower().endswith(".apk"):
        raise HTTPException(status_code=400, detail="请上传 .apk 安装包文件")
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    dst = UPLOADS_DIR / f"{uuid.uuid4().hex[:10]}_{name}"
    content = await file.read()
    if len(content) < 4096:
        raise HTTPException(status_code=400, detail="上传的 APK 文件过小或为空")
    dst.write_bytes(content)
    return {"apk_path": str(dst), "filename": name, "size": len(content)}


@app.post("/api/gadget/inject")
def api_gadget_inject(body: dict = Body(default={})):
    serial = body.get("serial") or None
    package = (body.get("package") or "").strip()
    apk_path = body.get("apk_path") or None
    if not package and not apk_path:
        raise HTTPException(status_code=400, detail="请填写目标包名或上传 APK 文件")
    if str(package).isdigit():
        raise HTTPException(status_code=400, detail="Gadget 重打包请填写包名，不支持纯数字 PID")

    extra_options = dict(body.get("options") or {})
    pkg_name = package or None
    requested_port = int(body.get("gadget_port") or 0)

    def _on_built(result: dict) -> str:
        nonlocal pkg_name
        pkg_name = result.get("package") or pkg_name or ""
        opts = dict(extra_options)
        opts["launch_mode"] = "gadget"
        opts["device_serial"] = result.get("serial") or serial
        opts["clear_data"] = False
        opts["on_load_wait"] = result.get("on_load_wait", True)
        port = int(result.get("gadget_port") or requested_port or 0)
        if port > 0:
            opts["gadget_port"] = port
        sid, _state = connect_gadget_session_with_retry(
            manager.create_session,
            pkg_name,
            opts,
            max_attempts=3,
            ready_timeout_s=45.0,
            backoff_s=3.0,
            log=lambda m: log_gadget_job(job_id_holder[0], m) if job_id_holder[0] else None,
        )
        return sid

    job_id_holder: list[str] = []
    try:
        job_id = submit_gadget_job(
            {
                "serial": serial,
                "package": package,
                "apk_path": apk_path,
                "abi": body.get("abi") or None,
                "on_load_wait": body.get("on_load_wait", True),
                "uninstall_first": body.get("uninstall_first", True),
                "grant_runtime_permissions": body.get("grant_runtime_permissions", False),
                "custom_inject_class": body.get("custom_inject_class") or None,
                "gadget_port": requested_port,
            },
            on_built=_on_built,
        )
        job_id_holder.append(job_id)
    except RuntimeError as e:
        raise HTTPException(status_code=409, detail=str(e))
    return {"job_id": job_id}


@app.get("/api/gadget/jobs/{job_id}")
def api_gadget_job(job_id: str):
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    return job


@app.get("/api/packages")
def api_packages(serial: str = ""):
    return list_packages(serial=serial or None)


@app.get("/api/processes")
def api_processes(serial: str = ""):
    return list_processes(serial=serial or None)


@app.get("/api/modules")
def api_modules():
    return [{"name": m, "label": MODULE_LABELS[m]} for m in MODULES]


@app.get("/api/sdk-rules")
def api_get_sdk_rules():
    return {"rules": manager.sdk_matcher.list_rules()}


@app.put("/api/sdk-rules")
def api_put_sdk_rules(body: SdkRulesBody = Body(...)):
    rules = body.rules
    for r in rules:
        if not isinstance(r, dict) or not str(r.get("package_name") or "").strip() or not str(r.get("sdk_name") or "").strip():
            raise HTTPException(status_code=400, detail="每条 SDK 规则必须包含非空 package_name 与 sdk_name")
    manager.sdk_matcher.save_rules(rules)
    return {"ok": True, "count": len(manager.sdk_matcher.list_rules())}


@app.get("/api/rules-config")
def api_get_rules_config():
    return manager.rule_config


@app.put("/api/rules-config")
def api_put_rules_config(cfg: dict = Body(...)):
    try:
        manager.update_rule_config(cfg)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"规则配置无效: {e}")
    return {"ok": True}


@app.get("/api/custom-hooks")
def api_list_custom_hooks():
    return manager.storage.list_custom_hooks(only_enabled=False)


@app.post("/api/custom-hooks")
def api_create_custom_hook(rule: dict = Body(...)):
    if not rule.get("class_name"):
        raise HTTPException(status_code=400, detail="class_name 不能为空")
    return manager.storage.upsert_custom_hook(rule)


@app.put("/api/custom-hooks/{hid}")
def api_update_custom_hook(hid: int, rule: dict = Body(...)):
    existing = [h for h in manager.storage.list_custom_hooks() if h["id"] == hid]
    if not existing:
        raise HTTPException(status_code=404, detail="自定义 Hook 不存在")
    merged = {**existing[0], **rule, "id": hid}
    return manager.storage.upsert_custom_hook(merged)


@app.delete("/api/custom-hooks/{hid}")
def api_delete_custom_hook(hid: int):
    manager.storage.delete_custom_hook(hid)
    return {"ok": True}


@app.get("/api/sessions")
def api_list_sessions(limit: int = 50):
    return manager.list_sessions(limit=limit)


@app.post("/api/sessions")
def api_create_session(body: SessionCreateBody):
    if not body.package or not body.package.strip():
        raise HTTPException(status_code=400, detail="package 不能为空")
    try:
        sess = manager.create_session(body.package.strip(), mode=body.mode, options=body.options or {})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建会话失败: {e}")
    return {"session_id": sess.session_id, "state": sess.get_state()}


@app.get("/api/sessions/{sid}")
def api_get_session(sid: str):
    detail = manager.get_detail(sid)
    if detail is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return detail


@app.post("/api/sessions/{sid}/stop")
def api_stop_session(sid: str):
    sess = manager.get_session_obj(sid)
    if sess is not None:
        sess.stop()
        return {"state": sess.get_state()}
    manager.storage.update_session(sid, status="stopped")
    state = manager.build_state(sid)
    if state is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    return {"state": state}


@app.get("/api/sessions/{sid}/screen-frame")
def api_session_screen_frame(sid: str):
    sess = manager.get_session_obj(sid)
    if sess is None:
        raise HTTPException(status_code=404, detail="会话未在内存中运行")
    ring = getattr(sess, "evidence_ring", None)
    png = ring.latest_frame_png() if ring is not None else None
    if not png:
        raise HTTPException(status_code=404, detail="暂无屏幕帧")
    return Response(content=png, media_type="image/png", headers={"Cache-Control": "no-store"})


@app.post("/api/sessions/{sid}/agreed")
def api_agreed(sid: str, body: AgreedBody):
    sess = manager.get_session_obj(sid)
    if sess is None:
        raise HTTPException(status_code=404, detail="会话未在内存中运行（历史会话不可修改同意状态）")
    return sess.set_agreed(body.agreed, source=body.source)


@app.post("/api/sessions/{sid}/modules")
def api_toggle_module(sid: str, body: ModuleBody):
    sess = manager.get_session_obj(sid)
    if sess is None:
        raise HTTPException(status_code=404, detail="会话未在内存中运行")
    enable = body.enable if body.enable is not None else (body.enabled if body.enabled is not None else True)
    sess.set_module(body.module, bool(enable))
    return {"ok": True, "enabled_modules": sess.get_state()["enabled_modules"]}


@app.post("/api/sessions/{sid}/custom-hook")
def api_session_custom_hook(sid: str, rule: dict = Body(...)):
    sess = manager.get_session_obj(sid)
    if sess is None:
        raise HTTPException(status_code=404, detail="会话未在内存中运行")
    if not rule.get("class_name"):
        raise HTTPException(status_code=400, detail="class_name 不能为空")
    sess.add_custom_hook(rule)
    saved = manager.storage.upsert_custom_hook(rule)
    return {"ok": True, "hook": saved}


@app.get("/api/sessions/{sid}/events")
def api_session_events(
    sid: str,
    after_id: int = 0,
    only_risk: bool = False,
    module: str = "",
    limit: int = 2000,
):
    if manager.build_state(sid) is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    events = manager.storage.list_events(sid, after_id=after_id, only_risk=only_risk, module=module or None, limit=limit)
    markers = manager.storage.list_markers(sid)
    return {"events": events, "markers": markers}


@app.get("/api/sessions/{sid}/export/excel")
def api_export_excel(sid: str):
    if manager.build_state(sid) is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    try:
        path = export_excel(sid, manager.storage, manager.sdk_matcher)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出 Excel 失败: {e}")
    return FileResponse(
        str(path),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=f"camille_report_{sid[:8]}.xlsx",
    )


@app.get("/api/sessions/{sid}/export/word")
def api_export_word(sid: str):
    if manager.build_state(sid) is None:
        raise HTTPException(status_code=404, detail="会话不存在")
    try:
        path = export_word(sid, manager.storage)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出 Word 失败: {e}")
    return FileResponse(
        str(path),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=f"camille_report_{sid[:8]}.docx",
    )


@app.post("/api/screen/tap")
def api_screen_tap(body: TapBody):
    try:
        _run_adb(["shell", "input", "tap", str(int(body.x)), str(int(body.y))], serial=body.serial or None, timeout=5)
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"模拟点击失败（未连接设备？）: {e}")


@app.post("/api/screen/key")
def api_screen_key(body: KeyBody):
    kc = str(body.keycode or "KEYCODE_BACK").upper()
    if kc not in ("KEYCODE_BACK", "KEYCODE_HOME", "KEYCODE_APP_SWITCH") and not re.fullmatch(r"[A-Z0-9_]{1,32}", kc):
        raise HTTPException(status_code=400, detail="不支持的按键编码")
    try:
        _run_adb(["shell", "input", "keyevent", kc], serial=body.serial or None, timeout=5)
        return {"ok": True}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"按键模拟失败（未连接设备？）: {e}")


@app.get("/api/screen/size")
def api_screen_size(serial: str = ""):
    try:
        out = _text(_run_adb(["shell", "wm", "size"], serial=serial or None, timeout=4))
        m = re.search(r"Physical size:\s*(\d+)x(\d+)", out)
        if m:
            return {"width": int(m.group(1)), "height": int(m.group(2))}
        m2 = re.search(r"(\d+)x(\d+)", out)
        if m2:
            return {"width": int(m2.group(1)), "height": int(m2.group(2))}
    except Exception:
        pass
    return {"width": 1080, "height": 1920}


def _capture_screen_png(serial: str | None) -> bytes | None:
    last_err = ""
    for _ in range(3):
        try:
            png = _run_adb(["exec-out", "screencap", "-p"], serial=serial, timeout=10)
            if png and png[:4] == b"\x89PNG":
                return png
            last_err = f"返回非 PNG 数据（{len(png or b'')} 字节）"
        except Exception as e:
            last_err = str(e) or type(e).__name__
        time.sleep(0.4)
    if last_err:
        _log_capture_err(serial, last_err)
    return None


def _log_capture_err(serial: str | None, err: str) -> None:
    import sys as _sys
    print(f"[snapshot] screencap failed serial={serial}: {err}", file=_sys.stderr, flush=True)


@app.get("/api/screen/snapshot")
def api_screen_snapshot(serial: str = Query(default="")):
    png = _capture_screen_png(serial or None)
    if not png:
        raise HTTPException(status_code=503, detail="实时截图失败：设备未响应 screencap 或连接瞬断（可重试）")
    return Response(content=png, media_type="image/png", headers={"Cache-Control": "no-store"})


@app.websocket("/ws/sessions/{sid}")
async def ws_session(websocket: WebSocket, sid: str):
    await websocket.accept()
    state = manager.build_state(sid)
    if state is None:
        await websocket.send_json({"type": "error", "data": "会话不存在"})
        await websocket.close()
        return

    q: asyncio.Queue = asyncio.Queue(maxsize=2000)
    manager.subscribe(sid, q)

    async def _receiver():
        try:
            while True:
                await websocket.receive_text()
        except Exception:
            try:
                q.put_nowait(None)
            except Exception:
                pass

    recv_task = asyncio.create_task(_receiver())
    try:
        await websocket.send_json({"type": "status", "data": manager.build_state(sid) or state})
        await websocket.send_json({"type": "markers", "data": manager.storage.list_markers(sid)})
        while True:
            msg = await q.get()
            if msg is None:
                break
            await websocket.send_json(msg)
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        manager.unsubscribe(sid, q)
        recv_task.cancel()
        try:
            await websocket.close()
        except Exception:
            pass


@app.websocket("/ws/screen")
async def ws_screen(websocket: WebSocket, serial: str = Query(default="")):
    await websocket.accept()
    ctrl = {"paused": False, "closed": False}

    async def _reader():
        try:
            while True:
                msg = await websocket.receive_text()
                low = (msg or "").lower()
                if "pause" in low:
                    ctrl["paused"] = True
                elif "resume" in low:
                    ctrl["paused"] = False
        except Exception:
            ctrl["closed"] = True

    reader_task = asyncio.create_task(_reader())
    try:
        while not ctrl["closed"]:
            if ctrl["paused"]:
                await asyncio.sleep(0.5)
                continue
            t0 = asyncio.get_running_loop().time()
            png = None
            try:
                png = await asyncio.wait_for(
                    asyncio.to_thread(_capture_screen_png, serial or None), timeout=5.0
                )
            except Exception:
                png = None

            if png:
                await websocket.send_bytes(png)
                manager.feed_frame_to_active(png)
                elapsed = asyncio.get_running_loop().time() - t0
                # 节能帧率 ~1.5fps，点击弹窗足够且大幅降低模拟器 PNG 编码负载
                if elapsed < 0.65:
                    await asyncio.sleep(0.65 - elapsed)
            else:
                try:
                    await websocket.send_text(json.dumps(
                        {"type": "screen_error", "message": "未检测到 ADB 设备或截图失败"}, ensure_ascii=False
                    ))
                except WebSocketDisconnect:
                    break
                await asyncio.sleep(1.5)
    except WebSocketDisconnect:
        pass
    except Exception:
        pass
    finally:
        ctrl["closed"] = True
        reader_task.cancel()
        try:
            await websocket.close()
        except Exception:
            pass


if (WEB_DIST / "index.html").is_file():
    app.mount("/", StaticFiles(directory=str(WEB_DIST), html=True), name="web")
else:
    @app.get("/")
    def index_not_built():
        return JSONResponse({
            "ok": True,
            "name": "Camille Island API",
            "message": "前端尚未构建（web/dist/index.html 不存在），API 已就绪；可在 web 目录执行 npm run build 或启动 Vite 开发服务（端口 18766）。",
        })
