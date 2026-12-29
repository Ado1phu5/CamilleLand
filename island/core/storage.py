"""SQLite (WAL) 存储层，RLock 保证多线程安全。"""

import json
import sqlite3
import threading
from pathlib import Path

from .models import DATA_DIR, now_ms


class Storage:
    def __init__(self, db_path=None):
        self.db_path = Path(db_path) if db_path else (DATA_DIR / "island.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=NORMAL")
            self._init_tables()

    def _init_tables(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                package TEXT,
                device_serial TEXT,
                mode TEXT DEFAULT 'frida',
                status TEXT DEFAULT 'starting',
                agreed INTEGER DEFAULT 0,
                t0_ts_ms INTEGER,
                options_json TEXT,
                error TEXT DEFAULT '',
                created_at INTEGER,
                updated_at INTEGER
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                ts_ms INTEGER,
                module TEXT,
                action TEXT,
                messages TEXT,
                arg TEXT,
                stacks TEXT,
                count INTEGER,
                subject TEXT,
                is_third_party INTEGER,
                verdict_level TEXT,
                rules_json TEXT,
                agreed INTEGER,
                screenshot TEXT,
                perm_state TEXT DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_events_sid_id ON events(session_id, id);
            CREATE TABLE IF NOT EXISTS markers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                ts_ms INTEGER,
                kind TEXT,
                label TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_markers_sid ON markers(session_id, id);
            CREATE TABLE IF NOT EXISTS custom_hooks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_name TEXT,
                method_name TEXT,
                args_json TEXT,
                action TEXT,
                messages TEXT,
                enabled INTEGER DEFAULT 1,
                created_at INTEGER
            );
            """
        )
        # 平滑迁移：旧库 events 表若无 perm_state 列则自动补齐
        cols = {r[1] for r in self._conn.execute("PRAGMA table_info(events)").fetchall()}
        if "perm_state" not in cols:
            self._conn.execute("ALTER TABLE events ADD COLUMN perm_state TEXT NOT NULL DEFAULT ''")
        self._conn.commit()

    def close(self) -> None:
        with self._lock:
            try:
                self._conn.close()
            except Exception:
                pass

    def create_session(self, session_id, package, device_serial, options, mode="frida") -> None:
        now = now_ms()
        with self._lock:
            self._conn.execute(
                """INSERT INTO sessions
                (session_id, package, device_serial, mode, status, agreed, t0_ts_ms, options_json, error, created_at, updated_at)
                VALUES (?, ?, ?, ?, 'starting', 0, NULL, ?, '', ?, ?)""",
                (session_id, package, device_serial, mode, json.dumps(options or {}, ensure_ascii=False), now, now),
            )
            self._conn.commit()

    def update_session(self, session_id, **fields) -> None:
        if not fields:
            return
        allowed = {"status", "agreed", "t0_ts_ms", "error", "package", "device_serial", "mode"}
        cols = []
        vals = []
        for k, v in fields.items():
            if k not in allowed:
                continue
            if k == "agreed":
                v = 1 if v else 0
            cols.append(f"{k} = ?")
            vals.append(v)
        if not cols:
            return
        cols.append("updated_at = ?")
        vals.append(now_ms())
        vals.append(session_id)
        with self._lock:
            self._conn.execute(f"UPDATE sessions SET {', '.join(cols)} WHERE session_id = ?", vals)
            self._conn.commit()

    @staticmethod
    def _row_to_session(row) -> dict:
        d = dict(row)
        d["agreed"] = bool(d.get("agreed"))
        try:
            d["options"] = json.loads(d.get("options_json") or "{}")
        except Exception:
            d["options"] = {}
        return d

    def get_session(self, session_id) -> dict | None:
        with self._lock:
            row = self._conn.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,)).fetchone()
        return self._row_to_session(row) if row else None

    def list_sessions(self, limit=50) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM sessions ORDER BY created_at DESC, rowid DESC LIMIT ?", (int(limit),)
            ).fetchall()
        return [self._row_to_session(r) for r in rows]

    def insert_event(self, session_id, ev: dict) -> int:
        rules = ev.get("rules") or []
        with self._lock:
            cur = self._conn.execute(
                """INSERT INTO events
                (session_id, ts_ms, module, action, messages, arg, stacks, count, subject, is_third_party, verdict_level, rules_json, agreed, screenshot, perm_state)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    session_id,
                    int(ev.get("ts_ms") or now_ms()),
                    ev.get("module", ""),
                    ev.get("action", ""),
                    ev.get("messages", ""),
                    ev.get("arg", ""),
                    ev.get("stacks", ""),
                    int(ev.get("count") or 1),
                    ev.get("subject", "APP本身"),
                    1 if ev.get("is_third_party") else 0,
                    ev.get("verdict_level", "none"),
                    json.dumps(rules, ensure_ascii=False),
                    1 if ev.get("agreed") else 0,
                    ev.get("screenshot") or None,
                    ev.get("perm_state") or "",
                ),
            )
            self._conn.commit()
            return int(cur.lastrowid)

    def list_events(self, session_id, after_id=0, only_risk=False, module=None, limit=2000) -> list[dict]:
        sql = "SELECT * FROM events WHERE session_id = ? AND id > ?"
        params = [session_id, int(after_id or 0)]
        if only_risk:
            sql += " AND verdict_level != 'none'"
        if module:
            sql += " AND module = ?"
            params.append(module)
        sql += " ORDER BY id ASC LIMIT ?"
        params.append(int(limit or 2000))
        with self._lock:
            rows = self._conn.execute(sql, params).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d.pop("rules_json", None)
            try:
                d["rules"] = json.loads(r["rules_json"] or "[]")
            except Exception:
                d["rules"] = []
            d["is_third_party"] = bool(d["is_third_party"])
            d["agreed"] = bool(d["agreed"])
            out.append(d)
        return out

    def add_marker(self, session_id, ts_ms, kind, label) -> dict:
        with self._lock:
            cur = self._conn.execute(
                "INSERT INTO markers (session_id, ts_ms, kind, label) VALUES (?, ?, ?, ?)",
                (session_id, int(ts_ms), kind, label),
            )
            self._conn.commit()
            mid = int(cur.lastrowid)
        return {"id": mid, "session_id": session_id, "ts_ms": int(ts_ms), "kind": kind, "label": label}

    def list_markers(self, session_id) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM markers WHERE session_id = ? ORDER BY id ASC", (session_id,)
            ).fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def _row_to_hook(row) -> dict:
        d = dict(row)
        d.pop("args_json", None)
        try:
            d["args"] = json.loads(row["args_json"] or "[]")
        except Exception:
            d["args"] = []
        d["enabled"] = bool(d["enabled"])
        return d

    def upsert_custom_hook(self, hook: dict) -> dict:
        hook = hook or {}
        now = now_ms()
        cls = str(hook.get("class_name") or "").strip()
        method = str(hook.get("method_name") or "$init").strip()
        args = hook.get("args") or []
        if isinstance(args, str):
            args = [a.strip() for a in args.split(",") if a.strip()]
        args_json = json.dumps(list(args), ensure_ascii=False)
        action = str(hook.get("action") or "自定义调用")
        messages = str(hook.get("messages") or "用户自定义Hook触发")
        enabled = 1 if hook.get("enabled", True) else 0
        hid = hook.get("id")
        with self._lock:
            existing = None
            if hid is not None:
                existing = self._conn.execute("SELECT id, created_at FROM custom_hooks WHERE id = ?", (int(hid),)).fetchone()
            if existing:
                hid = int(existing["id"])
                created = existing["created_at"] or now
                self._conn.execute(
                    """UPDATE custom_hooks SET class_name=?, method_name=?, args_json=?, action=?, messages=?, enabled=?
                    WHERE id=?""",
                    (cls, method, args_json, action, messages, enabled, hid),
                )
            else:
                cur = self._conn.execute(
                    """INSERT INTO custom_hooks (class_name, method_name, args_json, action, messages, enabled, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (cls, method, args_json, action, messages, enabled, now),
                )
                hid = int(cur.lastrowid)
                created = now
            self._conn.commit()
        return {
            "id": hid, "class_name": cls, "method_name": method, "args": list(args),
            "action": action, "messages": messages, "enabled": bool(enabled), "created_at": created,
        }

    def list_custom_hooks(self, only_enabled=False) -> list[dict]:
        sql = "SELECT * FROM custom_hooks"
        if only_enabled:
            sql += " WHERE enabled = 1"
        sql += " ORDER BY id ASC"
        with self._lock:
            rows = self._conn.execute(sql).fetchall()
        return [self._row_to_hook(r) for r in rows]

    def delete_custom_hook(self, hook_id: int) -> None:
        with self._lock:
            self._conn.execute("DELETE FROM custom_hooks WHERE id = ?", (int(hook_id),))
            self._conn.commit()
