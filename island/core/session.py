"""Frida Hook 会话与公共会话基类。"""

import copy
import threading
import time
from pathlib import Path
import traceback

from .device import _run_adb
from .evidence import EvidenceRing
from .models import LEVEL_ORDER, MODULES, PROJECT_ROOT, now_ms
from .rules import RuleEngine


class BaseSession:
    MODE = "frida"

    def __init__(self, session_id: str, package: str, options: dict, callbacks: dict,
                 storage, sdk_matcher, rule_engine=None, evidence_ring=None):
        self.session_id = session_id
        self.package = package
        self.options = options or {}
        self.callbacks = callbacks or {}
        self.storage = storage
        self.sdk_matcher = sdk_matcher
        self.rule_engine = rule_engine or RuleEngine()

        self._lock = threading.RLock()
        self._stop_event = threading.Event()
        self._loaded_event = threading.Event()
        self._run_thread = None

        self._evidence_delay_ms = max(0, int(self.options.get("evidence_delay_ms", 800) or 0))
        self._ev_q = []
        self._ev_cv = threading.Condition()
        self._ev_worker_thread = None

        self._status = "starting"
        self._agreed = False
        self._t0_ts_ms = None
        self._error = ""
        self._created_at = now_ms()

        use_modules = self.options.get("use_modules") or []
        nouse_modules = self.options.get("nouse_modules") or []
        if isinstance(use_modules, str):
            use_modules = [m.strip() for m in use_modules.split(",") if m.strip()]
        if isinstance(nouse_modules, str):
            nouse_modules = [m.strip() for m in nouse_modules.split(",") if m.strip()]
        if use_modules:
            self._enabled_modules = [m for m in MODULES if m in use_modules]
        elif nouse_modules:
            self._enabled_modules = [m for m in MODULES if m not in nouse_modules]
        else:
            self._enabled_modules = list(MODULES)
        self._loaded_modules = []

        self._stats = {"total": 0, "risk": 0, "high": 0, "medium": 0, "sdk_count": 0}
        self._subjects = set()

        custom_hooks = self.options.get("custom_hooks")
        if custom_hooks is None:
            try:
                custom_hooks = storage.list_custom_hooks(only_enabled=True)
            except Exception:
                custom_hooks = []
        self._custom_hooks = [self._normalize_hook(h) for h in (custom_hooks or []) if h.get("enabled", True)]

        external_ring = evidence_ring or self.options.get("evidence_ring")
        self._external_ring = external_ring is not None
        self.evidence_ring = external_ring if external_ring is not None else EvidenceRing()

    @staticmethod
    def _normalize_hook(rule: dict) -> dict:
        args = rule.get("args") or []
        if isinstance(args, str):
            args = [a.strip() for a in args.split(",") if a.strip()]
        return {
            "class_name": str(rule.get("class_name") or ""),
            "method_name": str(rule.get("method_name") or "$init"),
            "args": list(args),
            "action": str(rule.get("action") or "自定义调用"),
            "messages": str(rule.get("messages") or "用户自定义Hook触发"),
        }

    # ---- 生命周期 ----
    def _on_start_sync(self) -> None:
        pass

    def start(self) -> None:
        with self._lock:
            if self._run_thread is not None and self._run_thread.is_alive():
                return
            self._on_start_sync()
            self.storage.update_session(self.session_id, status=self._status, agreed=self._agreed)
        self._emit_marker("start", f"开始检测 {self.package}", ts_ms=now_ms())
        self._safe_status_cb()
        if self._evidence_delay_ms > 0:
            self._ev_worker_thread = threading.Thread(
                target=self._evidence_worker, daemon=True, name=f"ev-witness-{self.session_id[:8]}"
            )
            self._ev_worker_thread.start()
        self._run_thread = threading.Thread(
            target=self._run_safe, daemon=True, name=f"camille-{self.session_id[:8]}"
        )
        self._run_thread.start()

    def stop(self) -> None:
        with self._lock:
            if self._status == "stopped" and self._stop_event.is_set():
                return
            self._stop_event.set()
        # 停止前把待延迟取证的事件全部立即落库，保证不丢数据
        self._flush_pending_events()
        try:
            self._cleanup_hook()
        except Exception:
            pass
        with self._lock:
            self._status = "stopped"
            self.storage.update_session(
                self.session_id, status="stopped", agreed=self._agreed, t0_ts_ms=self._t0_ts_ms
            )
        self._emit_marker("stop", "停止检测", ts_ms=now_ms())
        self._safe_status_cb()

    def _cleanup_hook(self) -> None:
        pass

    def set_agreed(self, agreed: bool, source: str = "manual") -> dict:
        agreed = bool(agreed)
        with self._lock:
            prev = self._agreed
            self._agreed = agreed
            if agreed and not prev:
                self._t0_ts_ms = now_ms()
            elif not agreed and prev:
                self._t0_ts_ms = None
            t0 = self._t0_ts_ms
            self.storage.update_session(self.session_id, agreed=agreed, t0_ts_ms=t0)
        if agreed and not prev:
            label = "用户点击同意并继续 (T0)" if source == "manual" else f"标记已同意 ({source}) (T0)"
            self._emit_marker("agree", label, ts_ms=t0 or now_ms())
        elif not agreed:
            self._emit_marker("unagree", "重置为同意隐私政策前", ts_ms=now_ms())
        self._safe_status_cb()
        return {"agreed": agreed, "t0_ts_ms": t0}

    def set_module(self, module: str, enabled: bool) -> None:
        with self._lock:
            if enabled and module not in self._enabled_modules:
                self._enabled_modules.append(module)
            elif not enabled and module in self._enabled_modules:
                self._enabled_modules.remove(module)

    def add_custom_hook(self, rule: dict) -> None:
        norm = self._normalize_hook(rule)
        with self._lock:
            self._custom_hooks.append(norm)

    def get_state(self) -> dict:
        with self._lock:
            stats = dict(self._stats)
            stats["sdk_count"] = len(self._subjects)
            return {
                "session_id": self.session_id,
                "package": self.package,
                "mode": self.MODE,
                "status": self._status,
                "agreed": self._agreed,
                "t0_ts_ms": self._t0_ts_ms,
                "loaded_modules": list(self._loaded_modules),
                "enabled_modules": list(self._enabled_modules),
                "error": self._error,
                "created_at": self._created_at,
                "stats": stats,
            }

    # ---- 内部工具 ----
    def _set_status(self, status: str, error: str = "") -> None:
        with self._lock:
            self._status = status
            self._error = error or ""
        try:
            self.storage.update_session(self.session_id, status=status, error=error or "")
        except Exception:
            pass
        self._safe_status_cb()

    def _emit_marker(self, kind: str, label: str, ts_ms: int | None = None) -> dict:
        ts = int(ts_ms or now_ms())
        try:
            m = self.storage.add_marker(self.session_id, ts, kind, label)
        except Exception:
            m = {"id": 0, "session_id": self.session_id, "ts_ms": ts, "kind": kind, "label": label}
        cb = self.callbacks.get("on_marker")
        if cb:
            try:
                cb(m)
            except Exception:
                pass
        return m

    def _safe_status_cb(self) -> None:
        cb = self.callbacks.get("on_status")
        if cb:
            try:
                cb(self.get_state())
            except Exception:
                pass

    def _run_safe(self) -> None:
        try:
            self._run()
        except Exception as e:
            if not self._stop_event.is_set():
                msg = self._format_error(e)
                traceback.print_exc()
                self._set_status("error", msg)
                self._emit_marker("error", f"检测异常：{msg}")
            try:
                self._cleanup_hook()
            except Exception:
                pass

    @staticmethod
    def _format_error(e: Exception) -> str:
        text = str(e)
        if "JAILED_MODE:" in text:
            return text.replace("JAILED_MODE:", "").strip()
        low = text.lower()
        if "unable to find application" in low or "processnotfound" in type(e).__name__.lower():
            return f"找不到目标应用包名或进程，请检查包名是否正确: {text}"
        if "device not found" in low:
            return f"未找到 USB/目标设备（请检查设备连接、驱动或 frida-server）: {text}"
        if "need gadget" in low or "jailed" in low:
            return "模拟器/设备未运行 frida-server（被识别为未 root 的 jailed 模式）。请点击顶栏「拉起 server」按钮，或检查 frida-server 是否在后台运行"
        if "unable to find application with identifier" in low or "unable to find process" in low:
            return f"找不到目标应用（请核对包名拼写或改用运行中的进程 PID）: {text}"
        if "servernotrunning" in type(e).__name__.lower() or "unable to connect" in low:
            return f"frida-server 未运行或无法连接设备: {text}"
        if "protocol" in type(e).__name__.lower() or "transport" in type(e).__name__.lower():
            return f"frida 通信异常（版本不一致或连接超时）: {text}"
        return f"Frida Hook 启动失败: {text}"

    def _process_notice(self, data: dict) -> dict | None:
        module = str(data.get("module") or "custom")
        with self._lock:
            if module not in self._enabled_modules:
                return None
            agreed = self._agreed

        stacks = str(data.get("stacks") or "")
        try:
            ident = self.sdk_matcher.identify(stacks)
        except Exception:
            ident = {"subject": "APP本身", "is_third_party": False, "matched_sdks": []}

        try:
            cnt = max(1, int(data.get("count") or 1))
        except Exception:
            cnt = 1

        ev = {
            "session_id": self.session_id,
            "ts_ms": int(data.get("ts_ms") or now_ms()),
            "module": module,
            "action": str(data.get("action") or ""),
            "messages": str(data.get("messages") or ""),
            "arg": str(data.get("arg") if data.get("arg") is not None else "无参数"),
            "stacks": stacks,
            "count": cnt,
            "subject": ident.get("subject", "APP本身"),
            "is_third_party": bool(ident.get("is_third_party")),
            "agreed": agreed,
            "perm_state": str(data.get("perm_state") or ""),
        }
        rules = self.rule_engine.evaluate(ev, agreed)
        ev["rules"] = rules
        ev["verdict_level"] = "none"
        for r in rules:
            if LEVEL_ORDER.get(r.get("level"), 0) > LEVEL_ORDER.get(ev["verdict_level"], 0):
                ev["verdict_level"] = r.get("level", "none")

        ev["screenshot"] = None
        if self._evidence_delay_ms > 0 and not self._stop_event.is_set():
            ev["_recv_ts"] = now_ms()
            with self._ev_cv:
                self._ev_q.append(ev)
                self._ev_cv.notify_all()
        else:
            self._finalize_events([ev])
        return ev

    def _capture_now_rel(self) -> str | None:
        """立即抓一张当前屏幕并入环形队列，返回证据相对路径。"""
        try:
            serial = self.options.get("device_serial")
            png = _run_adb(["exec-out", "screencap", "-p"], serial=serial, timeout=4)
            if png and png[:4] == b"\x89PNG":
                ts = now_ms()
                self.evidence_ring.add_frame(png, ts)
                return self.evidence_ring.save_evidence_after(self.session_id, ts)
        except Exception:
            pass
        return None

    def _fallback_rel(self, anchor_ts: int) -> str | None:
        try:
            self._ensure_fresh_frame(anchor_ts)
            return self.evidence_ring.save_evidence_after(self.session_id, anchor_ts - 2500) or self.evidence_ring.save_evidence(
                self.session_id, anchor_ts
            )
        except Exception:
            return None

    def _evidence_worker(self) -> None:
        while True:
            batch = []
            with self._ev_cv:
                if not self._ev_q:
                    if self._stop_event.is_set():
                        return
                    self._ev_cv.wait(timeout=0.3)
                    continue
                now = now_ms()
                due_min = min(e["_recv_ts"] for e in self._ev_q) + self._evidence_delay_ms
                if due_min > now and not self._stop_event.is_set():
                    self._ev_cv.wait(timeout=min((due_min - now) / 1000.0, 0.2))
                    continue
                if self._stop_event.is_set():
                    batch = self._ev_q[:]
                    self._ev_q.clear()
                else:
                    remain = []
                    for e in self._ev_q:
                        if e["_recv_ts"] + self._evidence_delay_ms <= now + 30:
                            batch.append(e)
                        else:
                            remain.append(e)
                    self._ev_q = remain
            if batch:
                try:
                    self._finalize_events(batch)
                except Exception:
                    traceback.print_exc()

    def _flush_pending_events(self) -> None:
        with self._ev_cv:
            batch = self._ev_q[:]
            self._ev_q.clear()
        if batch:
            self._finalize_events(batch)

    def _finalize_events(self, batch: list) -> None:
        if not batch:
            return
        # 延迟点已到：强制实时抓一张当前全新屏幕图，确保截到弹窗等界面变化后的真实结果（同批共用）
        snap_rel = self._capture_now_rel()
        for ev in batch:
            anchor = ev.pop("_recv_ts", ev["ts_ms"])
            ev["_anchor_ts"] = anchor
            ev["screenshot"] = snap_rel
        # 实时抓屏失败的兜底（如无真机的演示会话则使用内存环形队列里的模拟画面帧）
        for ev in batch:
            if not ev.get("screenshot"):
                ev["screenshot"] = self.evidence_ring.save_evidence_after(self.session_id, ev["_anchor_ts"])
            if not ev.get("screenshot"):
                ev["screenshot"] = self._fallback_rel(ev["_anchor_ts"])
            ev.pop("_anchor_ts", None)

        for ev in batch:
            try:
                ev["id"] = self.storage.insert_event(self.session_id, ev)
            except Exception:
                continue
            with self._lock:
                self._stats["total"] += 1
                if ev["verdict_level"] != "none":
                    self._stats["risk"] += 1
                if ev["verdict_level"] == "high":
                    self._stats["high"] += 1
                elif ev["verdict_level"] == "medium":
                    self._stats["medium"] += 1
                if ev["is_third_party"] and ev["subject"] and ev["subject"] != "APP本身":
                    self._subjects.add(ev["subject"])
            cb = self.callbacks.get("on_event")
            if cb:
                try:
                    cb(copy.deepcopy(ev))
                except Exception:
                    pass

    def _run(self) -> None:
        raise NotImplementedError


class HookSession(BaseSession):
    MODE = "frida"

    def __init__(self, session_id: str, package: str, options: dict, callbacks: dict,
                 storage, sdk_matcher, rule_engine=None, evidence_ring=None):
        super().__init__(session_id, package, options, callbacks, storage, sdk_matcher, rule_engine, evidence_ring)
        self._device = None
        self._frida_session = None
        self._script = None
        self._pid = None
        self._script_lock = threading.Lock()

    def _cleanup_hook(self) -> None:
        with self._script_lock:
            if self._script is not None:
                try:
                    self._script.unload()
                except Exception:
                    pass
                self._script = None
            if self._frida_session is not None:
                try:
                    self._frida_session.detach()
                except Exception:
                    pass
                self._frida_session = None
        # 必须移除 Frida DeviceManager 中的 remote device，否则其后台 RPC 连接池继续持有连接，
        # 导致 Gadget listen 单客户端槽位被占用，后续会话再连报 ProtocolError（unable to communicate with remote frida-server）。
        remote_addr = getattr(self, "_gadget_remote_addr", None)
        if remote_addr:
            try:
                import frida as _frida
                _frida.get_device_manager().remove_remote_device(remote_addr)
            except Exception:
                pass
            self._gadget_remote_addr = None
        local_port = getattr(self, "_gadget_local_port", None)
        if local_port:
            try:
                _run_adb(["forward", "--remove", f"tcp:{local_port}"], serial=self.options.get("device_serial"), timeout=5)
            except Exception:
                pass
            self._gadget_local_port = None

    def _post(self, obj: dict) -> None:
        with self._script_lock:
            if self._script is not None:
                self._script.post(obj)

    def set_module(self, module: str, enabled: bool) -> None:
        super().set_module(module, enabled)
        try:
            self._post({"type": "set_module", "name": module, "enable": bool(enabled)})
        except Exception:
            pass

    def add_custom_hook(self, rule: dict) -> None:
        super().add_custom_hook(rule)
        norm = self._normalize_hook(rule)
        try:
            self._post({"type": "custom_add", "rule": norm})
        except Exception:
            pass

    def _build_modules_spec(self) -> dict:
        use_modules = self.options.get("use_modules") or []
        nouse_modules = self.options.get("nouse_modules") or []
        if isinstance(use_modules, str):
            use_modules = [m.strip() for m in use_modules.split(",") if m.strip()]
        if isinstance(nouse_modules, str):
            nouse_modules = [m.strip() for m in nouse_modules.split(",") if m.strip()]
        if use_modules:
            return {"type": "use", "data": list(use_modules)}
        if nouse_modules:
            return {"type": "nouse", "data": list(nouse_modules)}
        return {"type": "all", "data": []}

    def _build_init_msg(self) -> dict:
        return {
            "type": "init",
            "pkg_name": self.package,
            "modules": self._build_modules_spec(),
            "custom_hooks": [dict(h) for h in self._custom_hooks],
            "bypass_tracerpid": bool(self.options.get("enable_tracerpid_bypass", False)),
        }

    def _on_frida_message(self, message, payload) -> None:
        try:
            if message.get("type") == "send":
                data = message.get("payload") or {}
                mtype = data.get("type")
                if mtype == "loaded":
                    mods = data.get("modules")
                    with self._lock:
                        if isinstance(mods, list) and mods:
                            self._loaded_modules = list(mods)
                        else:
                            self._loaded_modules = list(self._enabled_modules)
                    self._loaded_event.set()
                elif mtype == "notice":
                    self._process_notice(data)
                elif mtype == "module_error":
                    print(f"[Island] module_error: {data.get('module')} -> {data.get('error')}")
                elif mtype == "ready":
                    pass
            elif message.get("type") == "log":
                print(f"[AgentJS] {message.get('payload')}", flush=True)
            elif message.get("type") == "error":
                print(f"[Island] frida script error: {message.get('description') or message}")
        except Exception:
            traceback.print_exc()

    def _ensure_fresh_frame(self, event_ts_ms: int) -> None:
        """按需取图：内存中已有 2.5 秒内的新鲜截图则直接复用，否则才调一次 adb 抓屏。"""
        try:
            ts = self.evidence_ring.latest_frame_ts()
            if ts is not None and abs(int(event_ts_ms) - ts) <= 2500:
                return
            serial = self.options.get("device_serial")
            png = _run_adb(["exec-out", "screencap", "-p"], serial=serial, timeout=4)
            if png and png[:4] == b"\x89PNG":
                self.evidence_ring.add_frame(png, now_ms())
        except Exception:
            pass

    def _screencap_loop(self) -> None:
        serial = self.options.get("device_serial")
        while not self._stop_event.is_set():
            start = time.time()
            try:
                png = _run_adb(["exec-out", "screencap", "-p"], serial=serial, timeout=4)
                if png and png[:4] == b"\x89PNG":
                    self.evidence_ring.add_frame(png, now_ms())
            except Exception:
                pass
            elapsed = time.time() - start
            self._stop_event.wait(max(0.05, 0.8 - elapsed))

    def _resolve_running_pid(self) -> int:
        if str(self.package).isdigit():
            return int(self.package)
        target_pid = None
        try:
            for app in self._device.enumerate_applications(scope="minimal"):
                if getattr(app, "identifier", "") == self.package and getattr(app, "pid", 0):
                    target_pid = int(app.pid)
                    break
        except Exception:
            pass
        if not target_pid:
            try:
                for p in self._device.enumerate_processes():
                    if p.name == self.package or p.name.startswith(self.package + ":"):
                        target_pid = int(p.pid)
                        break
            except Exception:
                pass
        if not target_pid:
            raise RuntimeError(f"包名 {self.package} 当前未在运行，请先手动打开 APP 再使用 attach，或直接填写进程 PID")
        return int(target_pid)

    def _force_stop_sync(self, pkg: str, serial: str | None, timeout_s: float = 4.0) -> None:
        """执行 am force-stop 并轮询确认旧进程已退出。

        Android 的 force-stop 在 AMS 内异步杀进程；若紧接着 am start，intent 会被投递给
        尚未死透的旧实例（am start 打印 delivered to currently running instance），随后旧进程
        被杀且不会再拉起新进程。真机多次重连失败即源于此竞态。
        """
        _run_adb(["shell", "am", "force-stop", pkg], serial=serial, timeout=8)
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            try:
                out = _run_adb(["shell", "pidof", pkg], serial=serial, timeout=2).decode().strip()
            except Exception:
                out = ""
            if not out:
                return
            time.sleep(0.15)

    def _resolve_launcher_comp(self, pkg: str, serial: str | None) -> str:
        comp = f"{pkg}/.MainActivity"
        try:
            raw = _run_adb(
                ["shell", "cmd", "package", "resolve-activity", "--brief", "-c", "android.intent.category.LAUNCHER", pkg],
                serial=serial,
                timeout=6,
            ).decode("utf-8", "ignore")
            lines = [ln.strip() for ln in raw.splitlines() if "/" in ln]
            if lines:
                comp = lines[-1]
        except Exception:
            pass
        return comp

    def _wake_and_start_activity(self, comp: str, serial: str | None) -> None:
        try:
            _run_adb(["shell", "input", "keyevent", "KEYCODE_WAKEUP"], serial=serial, timeout=3)
            _run_adb(["shell", "wm", "dismiss-keyguard"], serial=serial, timeout=3)
        except Exception:
            pass
        # FLAG_ACTIVITY_NEW_TASK | FLAG_ACTIVITY_CLEAR_TASK (0x10008000)：
        # 清理残留任务栈（尤其是 force-stop 后仍悬浮的系统权限弹窗 GrantPermissionsActivity，
        # 否则系统会报 "intent has been delivered to currently running top-most instance" 而不再拉起新进程）
        threading.Thread(
            target=lambda: _run_adb(["shell", "am", "start", "-n", comp, "-f", "0x10008000"], serial=serial, timeout=15),
            daemon=True,
        ).start()

    def _cold_launch_and_attach(self, serial: str | None) -> int:
        """绕过 frida spawn 启动门控：同步等待 force-stop 完成 -> am start 拉起 + 高频轮询 pidof 抢 PID attach。"""
        pkg = str(self.package)
        self._force_stop_sync(pkg, serial)
        comp = self._resolve_launcher_comp(pkg, serial)

        t_start = time.time()
        last_start = 0.0
        self._wake_and_start_activity(comp, serial)
        last_start = t_start

        while time.time() - t_start < 15:
            if self._stop_event.is_set():
                raise RuntimeError("启动被取消")
            try:
                out = _run_adb(["shell", "pidof", pkg], serial=serial, timeout=3).decode().strip()
            except Exception:
                out = ""
            for tok in out.split():
                if tok.isdigit():
                    cost = round(time.time() - t_start, 2)
                    self._emit_marker("note", f"冷启动发现进程 PID={tok}（{cost}s），正在抢 attach")
                    return int(tok)
            # 若前一次 am start 被系统或延迟 force-stop 吞掉，1.8s 后自动补发拉起
            if time.time() - last_start > 1.8:
                last_start = time.time()
                threading.Thread(
                    target=lambda: _run_adb(["shell", "am", "start", "-n", comp, "-f", "0x10008000"], serial=serial, timeout=15),
                    daemon=True,
                ).start()
            time.sleep(0.05)
        raise RuntimeError(f"拉起 {pkg} 后 15 秒内未发现进程（启动组件 {comp}），请检查包名或应用是否被系统拦截")

    def _pick_script_path(self, frida_mod) -> Path:
        """Frida 17+ 不内置 Java bridge，改用预编译内嵌 frida-java-bridge 的 agent.bundle.js；16.x 用原生 agent.js。"""
        custom = self.options.get("agent_script")
        if custom:
            p = Path(str(custom))
            if not p.is_absolute():
                p = PROJECT_ROOT / p
            return p
        try:
            major = int(str(getattr(frida_mod, "__version__", "16.0.0")).split(".")[0])
        except Exception:
            major = 16
        agent_dir = PROJECT_ROOT / "island" / "agent"
        if major >= 17 and (agent_dir / "agent.bundle.js").is_file():
            return agent_dir / "agent.bundle.js"
        if (agent_dir / "agent.js").is_file():
            return agent_dir / "agent.js"
        return agent_dir / "agent.bundle.js"

    def _connect_gadget_device(self, frida_mod, serial):
        """Gadget 模式：通过 adb forward 将手机本地 Gadget 端口映射到宿主机独立端口后走 remote device 连接。"""
        from .gadget import recall_gadget_port

        local_port = int(self.options.get("gadget_local_port") or 27043)
        gadget_port = int(
            self.options.get("gadget_port")
            or recall_gadget_port(serial, str(self.package))
            or 27042
        )
        if serial:
            _run_adb(["forward", f"tcp:{local_port}", f"tcp:{gadget_port}"], serial=serial, timeout=8)
            addr = f"127.0.0.1:{local_port}"
            self._device = frida_mod.get_device_manager().add_remote_device(addr)
            self._gadget_remote_addr = addr
        else:
            host = self.options.get("gadget_host") or "127.0.0.1:27042"
            addr = host
            self._device = frida_mod.get_device_manager().add_remote_device(addr)
            self._gadget_remote_addr = addr
        return addr

    def _setup_gadget_device(self, frida_mod, serial):
        """Gadget 模式：配置 adb forward、冷启动 App（若 on_load=wait 会阻塞在 loadLibrary 等连接）并连接 remote device。"""
        import socket

        from .gadget import recall_gadget_port, remember_gadget_port

        gadget_port = int(
            self.options.get("gadget_port")
            or recall_gadget_port(serial, str(self.package))
            or 27042
        )
        remember_gadget_port(serial, str(self.package), gadget_port)
        local_port = int(self.options.get("gadget_local_port") or 0)
        if local_port <= 0:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(("127.0.0.1", 0))
                local_port = s.getsockname()[1]
        self._gadget_local_port = local_port

        # 先确认旧进程死透（避免 am start 投递给将死实例），按需 pm clear 后再拉起
        self._force_stop_sync(str(self.package), serial)
        if self.options.get("clear_data") and not str(self.package).isdigit():
            try:
                _run_adb(["shell", "pm", "clear", str(self.package)], serial=serial, timeout=15)
                self._emit_marker("note", "已清除应用数据复现首启状态")
            except Exception as e:
                self._emit_marker("note", f"系统限制 pm clear（非 Root 国产 ROM 常见），已跳过清数据继续启动：{str(e)[:120]}")

        comp = self._resolve_launcher_comp(str(self.package), serial)
        if serial:
            self._wake_and_start_activity(comp, serial)
        last_start_ts = time.time()

        if serial:
            _run_adb(["forward", f"tcp:{local_port}", f"tcp:{gadget_port}"], serial=serial, timeout=8)
            addr = f"127.0.0.1:{local_port}"
        else:
            addr = self.options.get("gadget_host") or f"127.0.0.1:{gadget_port}"
        self._emit_marker("note", f"Gadget 模式：adb forward {addr} -> tcp:{gadget_port}，连接 Gadget ...")

        dev = frida_mod.get_device_manager().add_remote_device(addr)
        self._gadget_remote_addr = addr
        deadline = time.time() + 25
        last_err = None
        while time.time() < deadline and not self._stop_event.is_set():
            try:
                dev.enumerate_processes()
                self._device = dev
                # 找宿主进程 PID：Gadget 模式进程名通常显示为 Gadget 或应用名
                pid = None
                try:
                    pid_out = _run_adb(["shell", "pidof", str(self.package)], serial=serial, timeout=3).decode("utf-8", "ignore").strip() if serial else ""
                    toks = [int(t) for t in pid_out.split() if t.isdigit()]
                    if toks:
                        pid = toks[0]
                except Exception:
                    pass
                if pid:
                    self._pid = int(pid)
                    self._frida_session = dev.attach(int(self._pid))
                    self._emit_marker("note", f"已成功连接进程内 Gadget（PID={self._pid}）")
                    return
                # 退化：按应用名或 Gadget 关键字 attach
                for p in dev.enumerate_processes():
                    if p.name in ("Gadget", str(self.package)) or str(self.package) in p.name:
                        self._pid = int(p.pid)
                        self._frida_session = dev.attach(int(self._pid))
                        self._emit_marker("note", f"已连接 Gadget 进程 {p.name}（PID={self._pid}）")
                        return
            except Exception as e:
                last_err = e
            if serial and time.time() - last_start_ts > 2.5:
                last_start_ts = time.time()
                try:
                    pid_now = _run_adb(["shell", "pidof", str(self.package)], serial=serial, timeout=2).decode().strip()
                except Exception:
                    pid_now = ""
                if not pid_now:
                    self._wake_and_start_activity(comp, serial)
            time.sleep(0.4)
        try:
            frida_mod.get_device_manager().remove_remote_device(addr)
        except Exception:
            pass
        self._gadget_remote_addr = None
        raise RuntimeError(f"连接 Gadget 超时（25s）：{last_err}。请确认已安装注入版 APK（需声明 INTERNET 权限）且旧会话已断开，或关闭 on_load 阻塞重试")

    def _run(self) -> None:
        import frida

        script_path = self._pick_script_path(frida)
        if not script_path.is_file():
            raise RuntimeError(f"未找到注入脚本 {script_path}（若使用 Frida 17，请先编译 agent.bundle.js）")

        host = self.options.get("host")
        serial = self.options.get("device_serial")
        launch_mode = self.options.get("launch_mode")
        if not launch_mode:
            launch_mode = "attach" if self.options.get("is_attach", False) else "spawn"
        # 纯数字 PID 是运行中的进程号，必须直接 attach，不可 force-stop / pm clear / am start
        if str(self.package).isdigit():
            launch_mode = "attach"

        if launch_mode == "gadget":
            self._setup_gadget_device(frida, serial)
        else:
            if host:
                self._device = frida.get_device_manager().add_remote_device(host)
            elif serial:
                self._device = frida.get_device(serial, timeout=5)
            else:
                self._device = frida.get_usb_device(timeout=5)

            # 预检：拒绝非 root 的 jailed ADB 模拟模式（能枚举进程但无法注入，避免无效冷启动目标 App）
            try:
                _params = self._device.query_system_parameters() or {}
                if _params.get("access") == "jailed":
                    raise RuntimeError(
                        "JAILED_MODE: 当前设备处于非 Root 受限模式（未运行 root 版 frida-server），仅能枚举进程但无法注入应用。"
                        "请换用已 Root（Magisk）并运行 frida-server 的设备，或点击左栏「非 Root 与注入工具箱」使用 Gadget 重打包注入。"
                    )
            except RuntimeError as e:
                if "JAILED_MODE:" in str(e):
                    raise
            except Exception:
                pass

            if self.options.get("clear_data") and not str(self.package).isdigit():
                self._force_stop_sync(str(self.package), serial)
                try:
                    out = _run_adb(["shell", "pm", "clear", str(self.package)], serial=serial, timeout=15).decode("utf-8", "ignore")
                    self._emit_marker("note", f"已清除应用数据复现首启状态（{out.strip()}）")
                except Exception as e:
                    self._emit_marker("note", f"系统限制 pm clear，已跳过清数据继续启动：{str(e)[:120]}")

            if launch_mode == "attach":
                target_pid = self._resolve_running_pid()
                self._pid = target_pid
                self._frida_session = self._device.attach(int(target_pid))
            elif launch_mode == "am_attach":
                self._pid = self._cold_launch_and_attach(serial)
                self._frida_session = self._device.attach(int(self._pid))
            else:
                self._pid = self._device.spawn([self.package])
                self._frida_session = self._device.attach(self._pid)

        with open(script_path, "r", encoding="utf-8") as f:
            code = f.read()
        script = self._frida_session.create_script(code)
        script.on("message", self._on_frida_message)
        with self._script_lock:
            self._script = script
        script.load()

        init_msg = self._build_init_msg()
        self._post(init_msg)
        if launch_mode in ("spawn", "gadget"):
            try:
                self._device.resume(self._pid)
            except Exception:
                # Gadget on_load=wait 在部分版本 attach 时已自动放行，resume 报 invalid PID 可忽略
                if launch_mode == "spawn":
                    raise

        wait_time = float(self.options.get("wait_time") or 0)
        if wait_time > 0:
            self._stop_event.wait(wait_time)
            self._post(init_msg)

        deadline = time.time() + (15.0 if launch_mode == "gadget" else 5.0)
        while not self._loaded_event.is_set() and time.time() < deadline and not self._stop_event.is_set():
            self._post(init_msg)
            if launch_mode == "gadget":
                try:
                    self._device.resume(self._pid)
                except Exception:
                    pass
            self._stop_event.wait(0.3)

        if self._stop_event.is_set():
            return

        with self._lock:
            if not self._loaded_modules:
                self._loaded_modules = list(self._enabled_modules)
        self._set_status("running")

        while not self._stop_event.wait(0.5):
            sess = self._frida_session
            if sess is not None and getattr(sess, "is_detached", False):
                self._set_status("stopped", "目标进程已退出或连接断开")
                break
