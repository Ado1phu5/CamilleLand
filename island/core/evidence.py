"""截图证据环形缓冲：按时间戳就近落盘并复用帧。"""

import threading
from collections import deque

from .models import DATA_DIR


class EvidenceRing:
    def __init__(self, max_age_sec=10.0):
        self.max_age_sec = float(max_age_sec)
        self._frames = deque()  # (ts_ms, png_bytes)
        self._lock = threading.Lock()
        self._last_saved = {}  # session_id -> (frame_ts_ms, rel_path)

    def add_frame(self, png_bytes: bytes, ts_ms: int) -> None:
        if not png_bytes:
            return
        with self._lock:
            self._frames.append((int(ts_ms), bytes(png_bytes)))
            newest = int(ts_ms)
            cutoff = newest - int(self.max_age_sec * 1000)
            while self._frames and self._frames[0][0] < cutoff:
                self._frames.popleft()

    def save_evidence(self, session_id: str, event_ts_ms: int, cooldown_ms: int = 500) -> str | None:
        with self._lock:
            if not self._frames:
                return None
            event_ts_ms = int(event_ts_ms)
            best_ts, best_png = min(self._frames, key=lambda item: abs(item[0] - event_ts_ms))

            last = self._last_saved.get(session_id)
            if last and abs(best_ts - last[0]) < int(cooldown_ms):
                prev_rel = last[1]
                if (DATA_DIR / "evidence" / prev_rel).is_file():
                    return prev_rel

            rel = f"{session_id}/ev_{best_ts}.png"
            out_dir = DATA_DIR / "evidence" / session_id
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"ev_{best_ts}.png"
            if not out_path.is_file():
                out_path.write_bytes(best_png)
            self._last_saved[session_id] = (best_ts, rel)
            return rel

    def latest_frame_png(self) -> bytes | None:
        with self._lock:
            return self._frames[-1][1] if self._frames else None

    def save_evidence_after(self, session_id: str, anchor_ts_ms: int) -> str | None:
        """只选锚点时刻之后（允许 30ms 容差）的最新近帧落盘，避免截到行为发生前的旧画面。"""
        with self._lock:
            after_frames = [f for f in self._frames if f[0] >= int(anchor_ts_ms) - 30]
            if not after_frames:
                return None
            best_ts, best_png = min(after_frames, key=lambda f: f[0])
            rel = f"{session_id}/ev_{best_ts}.png"
            out_dir = DATA_DIR / "evidence" / session_id
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"ev_{best_ts}.png"
            if not out_path.is_file():
                out_path.write_bytes(best_png)
            self._last_saved[session_id] = (best_ts, rel)
            return rel

    def latest_frame_ts(self) -> int | None:
        with self._lock:
            return int(self._frames[-1][0]) if self._frames else None
