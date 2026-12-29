"""隐私合规规则引擎 R1~R5。"""

import copy
import threading
import time
from collections import deque

from .models import RULES_META, now_ms


# R5 敏感模块 -> 权限分组映射（与 agent.js 中 perm_state 检查保持一致）
R5_MODULE_GROUP = {
    "location": "location",
    "phone": "phone",
    "camera": "camera",
    "media": "media",
    "app": "app_list",
}
# 权限名字符串（小写）-> 权限分组，用于从 requestPermissions 参数中识别申请的权限组
PERM_STR_TO_GROUP = {
    "android.permission.access_fine_location": "location",
    "android.permission.access_coarse_location": "location",
    "android.permission.read_phone_state": "phone",
    "android.permission.read_phone_numbers": "phone",
    "android.permission.camera": "camera",
    "android.permission.record_audio": "media",
}


def default_rule_config() -> dict:
    return {
        "R1": {"enabled": True, "level": "high"},
        "R2": {"enabled": True, "level": "medium"},
        "R3": {"enabled": True, "level": "medium"},
        "R4": {"enabled": True, "level": "medium", "thresholds": {"default": 3, "clipboard": 10}},
        "R5": {"enabled": True, "level": "medium"},
    }


_RULE_NAMES = {m["rule_id"]: m["name"] for m in RULES_META}


def _merge_config(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    if not isinstance(override, dict):
        return out
    for rid, val in override.items():
        if rid not in out or not isinstance(val, dict):
            continue
        for k, v in val.items():
            if k == "thresholds" and isinstance(v, dict):
                merged_th = dict(out[rid].get("thresholds", {}))
                for tk, tv in v.items():
                    try:
                        merged_th[tk] = max(1, int(tv))
                    except Exception:
                        pass
                out[rid]["thresholds"] = merged_th
            elif k in out[rid]:
                out[rid][k] = v
    return out


class RuleEngine:
    WINDOW_SEC = 10.0
    R5_PERM_WINDOW_MS = 5000  # 权限申请发起后 5s 内视为弹窗处理窗口

    def __init__(self, config=None):
        self._lock = threading.RLock()
        self._config = _merge_config(default_rule_config(), config or {})
        self._windows: dict[str, deque] = {}
        self._perm_req_times: dict[str, list[int]] = {}

    def get_config(self) -> dict:
        with self._lock:
            return copy.deepcopy(self._config)

    def update_config(self, cfg: dict) -> None:
        with self._lock:
            self._config = _merge_config(default_rule_config(), cfg or {})

    def _hit(self, rid: str, level: str = None, reason: str = "") -> dict:
        h = {"rule_id": rid, "name": _RULE_NAMES[rid], "level": level or self._config[rid]["level"]}
        if reason:
            h["reason"] = reason
        return h

    def evaluate(self, event: dict, agreed: bool) -> list[dict]:
        with self._lock:
            cfg = self._config
            hits = []
            module = event.get("module", "")
            messages = str(event.get("messages") or "")
            action = str(event.get("action") or "")
            subject = str(event.get("subject") or "APP本身")
            is_third_party = bool(event.get("is_third_party"))

            if cfg["R1"].get("enabled") and not agreed and module != "permission":
                hits.append(self._hit("R1"))

            if cfg["R2"].get("enabled") and is_third_party:
                lvl = "high" if not agreed else cfg["R2"]["level"]
                hits.append(self._hit("R2", lvl))

            if cfg["R3"].get("enabled") and not agreed and module == "permission":
                hits.append(self._hit("R3"))

            # R5 状态维护与判定：权限未授予(denied)仍调用，或权限申请窗口期内尚未授予即抢先读取
            ts_ms = int(event.get("ts_ms") or now_ms())
            if module == "permission":
                raw_arg = str(event.get("arg") or "") + " " + str(event.get("messages") or "")
                found_groups = {grp for perm_l, grp in PERM_STR_TO_GROUP.items() if perm_l in raw_arg.lower()}
                for grp in found_groups:
                    self._perm_req_times.setdefault(grp, []).append(ts_ms)

            if cfg.get("R5", {}).get("enabled") and module in R5_MODULE_GROUP:
                group = R5_MODULE_GROUP[module]
                perm_state = str(event.get("perm_state") or "unknown")
                times = [t for t in self._perm_req_times.get(group, []) if 0 <= ts_ms - t <= self.R5_PERM_WINDOW_MS]
                if perm_state == "denied":
                    if times:
                        delta_ms = ts_ms - max(times)
                        hits.append(self._hit("R5", reason=f"{group} 权限申请发起后 {delta_ms}ms（结果窗口期内，当前 denied 未确认授予）即调用敏感接口"))
                    else:
                        hits.append(self._hit("R5", reason=f"{group} 权限当前处于未授予/已拒绝状态(denied)，仍调用敏感接口"))
                elif perm_state != "granted":
                    if times:
                        delta_ms = ts_ms - max(times)
                        hits.append(self._hit("R5", reason=f"{group} 权限申请发起后 {delta_ms}ms（结果窗口期内）且未确认授予即读取"))
                # 清理过期权限申请记录，防内存缓慢增长
                cutoff = ts_ms - 60000
                for g in list(self._perm_req_times):
                    self._perm_req_times[g] = [t for t in self._perm_req_times[g] if t >= cutoff]

            if cfg["R4"].get("enabled"):
                try:
                    cnt = int(event.get("count") or 1)
                except Exception:
                    cnt = 1
                cnt = max(1, cnt)
                key = f"{action}|{subject}"
                now = time.time()
                dq = self._windows.setdefault(key, deque())
                while dq and now - dq[0][0] > self.WINDOW_SEC:
                    dq.popleft()
                dq.append((now, cnt))

                ths = cfg["R4"].get("thresholds", {})
                combined = (messages + " " + action).lower()
                is_clip = ("剪贴板" in (messages + action)) or ("clipboard" in combined)
                threshold = int(ths.get("clipboard", 10) if is_clip else ths.get("default", 3))
                total = sum(c for _, c in dq)
                if total > threshold:
                    hits.append(self._hit("R4"))
                    # 阶梯触发：消费掉 threshold 次配额（仅保留超出的余量 remain），避免同波次每次后续调用都重复命中
                    consume = threshold
                    new_dq = deque()
                    for ts, c in dq:
                        if consume <= 0:
                            new_dq.append((ts, c))
                        elif c > consume:
                            new_dq.append((ts, c - consume))
                            consume = 0
                        else:
                            consume -= c
                    self._windows[key] = new_dq

            return hits
