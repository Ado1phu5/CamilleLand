"""第三方 SDK 堆栈前缀匹配。"""

import ast
import json
import re
import threading
from pathlib import Path

from .models import DATA_DIR, PROJECT_ROOT

SYSTEM_PREFIXES = (
    "java.", "javax.", "android.", "androidx.", "dalvik.",
    "libcore.", "com.android.internal.", "java.lang.",
)

_AT_RE = re.compile(r"at\s+([\w.$]+)\.")
_PAREN_RE = re.compile(r"\s([\w.$]+)\(")


def _clean_pkg(pkg: str) -> str:
    return str(pkg or "").strip().rstrip(".")


def _normalize_rules(raw) -> list[dict]:
    out = []
    if not isinstance(raw, list):
        return out
    for item in raw:
        if not isinstance(item, dict):
            continue
        pkg = _clean_pkg(item.get("package_name", ""))
        name = str(item.get("sdk_name", "") or "").strip()
        if pkg and name:
            out.append({"package_name": pkg, "sdk_name": name})
    return out


class SdkMatcher:
    def __init__(self, sdk_json_path=None):
        self._lock = threading.RLock()
        self.sdk_json_path = Path(sdk_json_path) if sdk_json_path else None
        self.rules: list[dict] = []
        self._reload()

    def _source_path(self) -> Path:
        if self.sdk_json_path and self.sdk_json_path.is_file():
            return self.sdk_json_path
        custom = DATA_DIR / "sdk_rules.json"
        if custom.is_file():
            return custom
        return PROJECT_ROOT / "utlis" / "sdk.json"

    def _reload(self) -> None:
        path = self._source_path()
        rules = []
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            try:
                data = json.loads(text)
            except Exception:
                data = ast.literal_eval(text)
            rules = _normalize_rules(data)
        with self._lock:
            self.rules = rules

    @staticmethod
    def _extract_classes(line: str) -> list[str]:
        candidates = []
        for m in _AT_RE.finditer(line):
            val = m.group(1).rstrip(".")
            if val:
                candidates.append(val)
        for m in _PAREN_RE.finditer(line):
            val = m.group(1)
            if "." in val:
                candidates.append(val)
        return candidates

    def identify(self, stacks: str) -> dict:
        stacks = stacks or ""
        with self._lock:
            rules = list(self.rules)

        subject = "APP本身"
        found_subject = False
        matched = []
        seen_sdk = set()

        for line in stacks.splitlines():
            classes = self._extract_classes(line)
            # 过滤系统类候选，保持业务帧
            biz_classes = [
                c for c in classes
                if not c.startswith(SYSTEM_PREFIXES) and "." in c
            ]
            if not biz_classes:
                continue
            line_sdks = []
            for cls in biz_classes:
                for r in rules:
                    pkg = r["package_name"]
                    if len(pkg) >= 5 and "." in pkg and (cls == pkg or cls.startswith(pkg + ".")):
                        line_sdks.append(r)
            if not line_sdks:
                continue
            for r in line_sdks:
                key = (r["sdk_name"], r["package_name"])
                if key not in seen_sdk:
                    seen_sdk.add(key)
                    matched.append({"package_name": r["package_name"], "sdk_name": r["sdk_name"]})
            if not found_subject:
                subject = line_sdks[0]["sdk_name"]
                found_subject = True

        return {
            "subject": subject,
            "is_third_party": found_subject,
            "matched_sdks": matched,
        }

    def list_rules(self) -> list[dict]:
        with self._lock:
            return [dict(r) for r in self.rules]

    def save_rules(self, rules: list[dict]) -> None:
        normalized = _normalize_rules(rules)
        custom = DATA_DIR / "sdk_rules.json"
        custom.parent.mkdir(parents=True, exist_ok=True)
        custom.write_text(json.dumps(normalized, ensure_ascii=False, indent=2), encoding="utf-8")
        with self._lock:
            self.sdk_json_path = None
            self.rules = normalized
