"""会话生命周期管理与 WebSocket 订阅桥接。"""

import asyncio
import copy
import json
import threading
import uuid

from island.core.demo import DemoSession
from island.core.models import DATA_DIR, MODULES, now_ms
from island.core.rules import RuleEngine, default_rule_config
from island.core.sdk_matcher import SdkMatcher
from island.core.session import HookSession
from island.core.storage import Storage


class SessionManager:
    def __init__(self, storage=None, sdk_matcher=None):
        self.storage = storage or Storage()
        self.sdk_matcher = sdk_matcher or SdkMatcher()
        self.rule_config_path = DATA_DIR / "rule_config.json"
        self.rule_config = self._load_rule_config()

        self._lock = threading.RLock()
        self._sessions: dict[str, object] = {}
        self._subs: dict[str, set] = {}
        self._loop: asyncio.AbstractEventLoop | None = None

    def _load_rule_config(self) -> dict:
        if self.rule_config_path.is_file():
            try:
                data = json.loads(self.rule_config_path.read_text(encoding="utf-8"))
                return RuleEngine(config=data).get_config()
            except Exception:
                pass
        return default_rule_config()

    def set_loop(self, loop) -> None:
        self._loop = loop

    def update_rule_config(self, cfg: dict) -> dict:
        normalized = RuleEngine(config=cfg).get_config()
        self.rule_config_path.parent.mkdir(parents=True, exist_ok=True)
        self.rule_config_path.write_text(json.dumps(normalized, ensure_ascii=False, indent=2), encoding="utf-8")
        self.rule_config = normalized
        return normalized

    @staticmethod
    def _queue_put(q, msg) -> None:
        try:
            q.put_nowait(msg)
        except asyncio.QueueFull:
            try:
                q.get_nowait()
                q.put_nowait(msg)
            except Exception:
                pass

    def _broadcast(self, sid: str, msg: dict) -> None:
        with self._lock:
            qs = list(self._subs.get(sid, ()))
        if not qs:
            return
        loop = self._loop
        for q in qs:
            try:
                if loop is not None and loop.is_running():
                    loop.call_soon_threadsafe(self._queue_put, q, msg)
                else:
                    self._queue_put(q, msg)
            except Exception:
                pass

    def subscribe(self, sid: str, q) -> None:
        with self._lock:
            self._subs.setdefault(sid, set()).add(q)

    def unsubscribe(self, sid: str, q) -> None:
        with self._lock:
            s = self._subs.get(sid)
            if s and q in s:
                s.discard(q)
                if not s:
                    self._subs.pop(sid, None)

    def _make_callbacks(self, sid: str) -> dict:
        return {
            "on_event": lambda ev: self._broadcast(sid, {"type": "event", "data": ev}),
            "on_status": lambda st: self._broadcast(sid, {"type": "status", "data": st}),
            "on_marker": lambda m: self._broadcast(sid, {"type": "marker", "data": m}),
        }

    def create_session(self, package: str, mode: str = "frida", options: dict | None = None):
        mode = "demo" if mode == "demo" else "frida"
        options = copy.deepcopy(options or {})

        if mode == "frida":
            # 同设备同时最多一个真实会话：自动停止旧 frida 会话
            for s in list(self._sessions.values()):
                try:
                    st = s.get_state()
                    if st.get("mode") == "frida" and st.get("status") in ("starting", "running"):
                        s.stop()
                except Exception:
                    pass

        sid = str(uuid.uuid4())
        device_serial = options.get("device_serial") or None
        self.storage.create_session(sid, package, device_serial, options, mode=mode)

        cls = DemoSession if mode == "demo" else HookSession
        engine = RuleEngine(config=self.rule_config)
        sess = cls(sid, package, options, self._make_callbacks(sid), self.storage, self.sdk_matcher, rule_engine=engine)
        with self._lock:
            self._sessions[sid] = sess
        sess.start()
        return sess

    def get_session_obj(self, sid: str):
        with self._lock:
            return self._sessions.get(sid)

    @staticmethod
    def _compute_stats(events: list[dict]) -> dict:
        subjects = {e.get("subject") for e in events if e.get("is_third_party") and e.get("subject") and e.get("subject") != "APP本身"}
        return {
            "total": len(events),
            "risk": sum(1 for e in events if e.get("verdict_level") != "none"),
            "high": sum(1 for e in events if e.get("verdict_level") == "high"),
            "medium": sum(1 for e in events if e.get("verdict_level") == "medium"),
            "sdk_count": len(subjects),
        }

    def build_state(self, sid: str) -> dict | None:
        obj = self.get_session_obj(sid)
        if obj is not None:
            return obj.get_state()
        rec = self.storage.get_session(sid)
        if not rec:
            return None
        db_status = rec.get("status") or "stopped"
        if db_status in ("running", "starting"):
            db_status = "stopped"
            try:
                self.storage.update_session(sid, status="stopped")
            except Exception:
                pass
        events = self.storage.list_events(sid, limit=100000)
        opts = rec.get("options") or {}
        use_modules = opts.get("use_modules") or []
        enabled = [m for m in MODULES if m in use_modules] if use_modules else list(MODULES)
        return {
            "session_id": sid,
            "package": rec.get("package"),
            "mode": rec.get("mode") or "frida",
            "status": db_status,
            "agreed": bool(rec.get("agreed")),
            "t0_ts_ms": rec.get("t0_ts_ms"),
            "loaded_modules": enabled,
            "enabled_modules": enabled,
            "error": rec.get("error") or "",
            "created_at": rec.get("created_at") or now_ms(),
            "stats": self._compute_stats(events),
        }

    def get_detail(self, sid: str) -> dict | None:
        state = self.build_state(sid)
        if state is None:
            return None
        return {
            "state": state,
            "session": self.storage.get_session(sid),
            "markers": self.storage.list_markers(sid),
        }

    def list_sessions(self, limit=50) -> list[dict]:
        rows = self.storage.list_sessions(limit=limit)
        for r in rows:
            sid = r["session_id"]
            obj = self.get_session_obj(sid)
            if obj is not None:
                st = obj.get_state()
                r["live_state"] = st
                r["status"] = st.get("status", r.get("status"))
            elif r.get("status") in ("running", "starting"):
                r["status"] = "stopped"
        return rows

    def feed_frame_to_active(self, png: bytes) -> None:
        ts = now_ms()
        with self._lock:
            sessions = list(self._sessions.values())
        for s in sessions:
            try:
                if s.get_state().get("status") in ("running", "starting"):
                    s.evidence_ring.add_frame(png, ts)
            except Exception:
                pass
