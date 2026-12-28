"""演示会话：无需真机模拟逼真隐私合规事件流与证据截图。"""

import random
import struct
import time
import zlib

from .models import now_ms
from .session import BaseSession


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    raw = tag + data
    return struct.pack(">I", len(data)) + raw + struct.pack(">I", zlib.crc32(raw) & 0xFFFFFFFF)


def make_demo_png(seq: int = 0, agreed: bool = False, width: int = 216, height: int = 384) -> bytes:
    """纯 Python 生成有效的模拟手机界面 PNG（预同意琥珀色 / 同意后绿色调）。"""
    if agreed:
        header_col = (16, 185, 129)
        banner_col = (6, 95, 70)
    else:
        header_col = (245, 158, 11)
        banner_col = (120, 53, 15)
    bg = (245, 247, 250)
    card = (255, 255, 255)
    dark = (51, 65, 85)

    rows = []
    offset = (seq * 23) % 200
    for y in range(height):
        row = bytearray([0])  # filter byte 0
        for x in range(width):
            if y < 44:
                px = header_col
            elif 56 <= y < 140 and 12 <= x < width - 12:
                px = banner_col
            elif 160 <= y < 250 and 12 <= x < width - 12:
                # 模拟条款文本条纹
                if (y % 22) in range(4, 12) and 22 <= x < width - 22 - ((seq * 7) % 30):
                    px = dark if y < 176 else (148, 163, 184)
                else:
                    px = card
            elif y >= height - 76 and y < height - 32 and 20 <= x < width - 20:
                # 底部同意按钮，位置轻微移动便于区分帧
                bx = 20 + offset // 20
                px = header_col if bx <= x < bx + 140 else bg
            elif y % 48 < 3:
                px = (226, 232, 240)
            else:
                px = bg
            row.extend(px)
        rows.append(bytes(row))
    raw = b"".join(rows)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + _png_chunk(b"IDAT", zlib.compress(raw, 6))
        + _png_chunk(b"IEND", b"")
    )


def _stack(lines: list[str]) -> str:
    return "\n".join(lines)


UMENG_STACK = _stack([
    " at com.umeng.analytics.MobclickAgent.onResume(MobclickAgent.java:188)",
    " at com.umeng.commonsdk.internal.crash.UMCrash.getDeviceId(UMCrash.java:412)",
    " at android.telephony.TelephonyManager.getImei(TelephonyManager.java:1250)",
    " at com.example.demo.app.AnalyticsHelper.initAnalytics(AnalyticsHelper.java:42)",
    " at com.example.demo.app.MainActivity.onCreate(MainActivity.java:56)",
    " at android.app.Activity.performCreate(Activity.java:8000)",
])

TENCENT_STACK = _stack([
    " at com.tencent.stat.StatService.getDeviceInfo(StatService.java:309)",
    " at android.telephony.TelephonyManager.getDeviceId(TelephonyManager.java:1188)",
    " at com.example.demo.app.DeviceUtil.getImei(DeviceUtil.java:27)",
    " at com.example.demo.app.SplashActivity.initSDK(SplashActivity.java:88)",
])

APP_INSTALL_STACK = _stack([
    " at android.app.ApplicationPackageManager.getInstalledPackages(ApplicationPackageManager.java:940)",
    " at com.example.demo.app.PackageHelper.listPackages(PackageHelper.java:33)",
    " at com.example.demo.app.MainActivity.scanApps(MainActivity.java:102)",
])

PERM_STACK = _stack([
    " at android.app.Activity.requestPermissions(Activity.java:4500)",
    " at androidx.core.app.ActivityCompat.requestPermissions(ActivityCompat.java:501)",
    " at com.example.demo.app.MainActivity.checkPermission(MainActivity.java:77)",
])

APP_NORMAL_STACK = _stack([
    " at android.app.Activity.requestPermissions(Activity.java:4500)",
    " at com.example.demo.app.MainActivity.onClick(MainActivity.java:140)",
])

AMAP_STACK = _stack([
    " at com.amap.api.location.AMapLocationClient.getLastKnownLocation(AMapLocationClient.java:215)",
    " at android.location.LocationManager.getLastKnownLocation(LocationManager.java:2001)",
    " at com.example.demo.app.LocationHelper.getLocation(LocationHelper.java:51)",
    " at com.example.demo.app.HomeActivity.onResume(HomeActivity.java:93)",
])

CLIPBOARD_STACK = _stack([
    " at android.content.ClipboardManager.getPrimaryClip(ClipboardManager.java:180)",
    " at com.umeng.common.analytics.UMUtils.readClipboard(UMUtils.java:64)",
    " at com.example.demo.app.HomeActivity.readClip(HomeActivity.java:129)",
])

SENSOR_STACK = _stack([
    " at android.hardware.SensorManager.registerListener(SensorManager.java:780)",
    " at com.example.demo.app.ShakeManager.start(ShakeManager.java:35)",
])

# (module, action, messages, arg, stacks, count)
PRE_AGREE_SCRIPT = [
    ("system", "获取AndroidId", "读取安卓ID（设备唯一标识）", "参数0：android_id", UMENG_STACK, 1),
    ("phone", "获取设备IMEI", "通过 TelephonyManager 读取 IMEI", "参数0：slotIndex=0", TENCENT_STACK, 2),
    ("phone", "获取设备IMEI", "通过 TelephonyManager 读取 IMEI", "参数0：slotIndex=0", TENCENT_STACK, 2),
    ("app", "获取已安装应用列表", "读取设备已安装应用列表 getInstalledPackages", "无参数", APP_INSTALL_STACK, 1),
    ("permission", "申请敏感权限", "动态申请电话/存储敏感权限", "参数0：[android.permission.READ_PHONE_STATE]", PERM_STACK, 1),
    ("system", "获取AndroidId", "读取安卓ID用于统计分析", "参数0：android_id", UMENG_STACK, 1),
    ("permission", "普通权限申请", "申请通知权限（非敏感权限）", "参数0：android.permission.POST_NOTIFICATIONS", APP_NORMAL_STACK, 1),
    ("phone", "获取设备IMEI", "高频重复读取 IMEI", "参数0：slotIndex=0", TENCENT_STACK, 3),
]

POST_AGREE_SCRIPT = [
    ("location", "获取最后已知位置", "高德 SDK 获取定位信息 getLastKnownLocation", "无参数", AMAP_STACK, 1),
    ("system", "读取剪贴板内容", "读取剪贴板文本（疑似口令/口令识别）", "参数0：primaryClip", CLIPBOARD_STACK, 6),
    ("system", "读取剪贴板内容", "读取剪贴板文本（高频触发）", "参数0：primaryClip", CLIPBOARD_STACK, 6),
    ("location", "持续定位监听", "请求定位更新 requestLocationUpdates", "参数0：gps, minTime=1000ms", AMAP_STACK, 1),
    ("sensor", "注册传感器监听", "摇一摇功能注册加速度传感器", "参数0：type=1", SENSOR_STACK, 1),
    ("app", "读取应用列表", "业务分享功能查询可用应用", "参数0：flags=0", APP_INSTALL_STACK, 1),
]


class DemoSession(BaseSession):
    MODE = "demo"

    def __init__(self, session_id: str, package: str, options: dict, callbacks: dict,
                 storage, sdk_matcher, rule_engine=None, evidence_ring=None):
        super().__init__(session_id, package, options, callbacks, storage, sdk_matcher, rule_engine, evidence_ring)
        self._seq = 0
        self._reminder_sent = False
        self._start_mono = time.time()

    def _on_start_sync(self) -> None:
        self._status = "running"
        self._loaded_modules = list(self._enabled_modules)
        self.storage.update_session(self.session_id, status="running")
        self.evidence_ring.add_frame(make_demo_png(0, self._agreed), now_ms())

    def set_module(self, module: str, enabled: bool) -> None:
        super().set_module(module, enabled)
        with self._lock:
            self._loaded_modules = [m for m in self._loaded_modules if enabled or m != module]
            if enabled and module not in self._loaded_modules:
                self._loaded_modules.append(module)

    def _pick_item(self, pool):
        with self._lock:
            candidates = [it for it in pool if it[0] in self._enabled_modules]
            if not candidates:
                candidates = list(pool)
            idx = self._seq % len(candidates)
            return candidates[idx]

    def _emit_step(self):
        self._seq += 1
        with self._lock:
            agreed = self._agreed
        png = make_demo_png(self._seq, agreed)
        ts = now_ms()
        self.evidence_ring.add_frame(png, ts)
        pool = POST_AGREE_SCRIPT if agreed else PRE_AGREE_SCRIPT
        module, action, messages, arg, stacks, count = self._pick_item(pool)
        self._process_notice({
            "module": module,
            "ts_ms": ts,
            "action": action,
            "messages": messages,
            "arg": arg,
            "stacks": stacks,
            "count": count,
        })

    def _run(self) -> None:
        self._start_mono = time.time()
        # 启动立即产出首条事件
        self._emit_step()
        while not self._stop_event.is_set():
            interval = random.uniform(0.8, 1.8)
            if self._stop_event.wait(interval):
                break
            if (
                not self._reminder_sent
                and not self._agreed
                and (time.time() - self._start_mono) >= 25.0
            ):
                self._reminder_sent = True
                self._emit_marker("note", "已运行超过 25 秒仍未标记同意，建议点击「标记已同意 · 记 T0」对比同意前后行为")
            self._emit_step()
