"""全局常量与路径定义。"""

import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"

MODULES = [
    "permission", "phone", "system", "app", "location", "network",
    "camera", "bluetooth", "file", "media", "sensor", "custom",
]

MODULE_LABELS = {
    "permission": "权限申请",
    "phone": "电话/基站",
    "system": "系统标识",
    "app": "应用列表",
    "location": "位置信息",
    "network": "网络信息",
    "camera": "摄像头",
    "bluetooth": "蓝牙",
    "file": "文件读写",
    "media": "麦克风/录音",
    "sensor": "传感器",
    "custom": "自定义Hook",
}

RULES_META = [
    {"rule_id": "R1", "name": "同意前收集个人信息", "default_level": "high"},
    {"rule_id": "R2", "name": "第三方SDK私自收集", "default_level": "medium"},
    {"rule_id": "R3", "name": "同意前申请敏感权限", "default_level": "medium"},
    {"rule_id": "R4", "name": "高频/超范围读取", "default_level": "medium"},
    {"rule_id": "R5", "name": "权限未授予/申请中读取", "default_level": "medium"},
]

LEVEL_ORDER = {"none": 0, "low": 1, "medium": 2, "high": 3}


def now_ms() -> int:
    return int(time.time() * 1000)
