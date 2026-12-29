"""非 Root 真机 frida-gadget 一键注入、重签名与安装模块。"""

from __future__ import annotations

import json
import lzma
import os
import random
import re
import shutil
import struct
import subprocess
import threading
import time
import traceback
import uuid
import zipfile
from pathlib import Path

from .device import CREATE_NO_WINDOW, _run_adb, _text, _ABI_TO_FRIDA
from .models import DATA_DIR, PROJECT_ROOT

TOOLS_CACHE_DIR = DATA_DIR / "gadget_tools"
BUILDS_DIR = DATA_DIR / "gadget_builds"
UPLOADS_DIR = DATA_DIR / "uploads"

# job_id -> {status, logs, result, error, session_id, created_at}
GADGET_JOBS: dict[str, dict] = {}
_JOBS_LOCK = threading.Lock()

_ELF_MACHINE_ABI = {
    183: "arm64-v8a",  # EM_AARCH64
    40: "armeabi-v7a",  # EM_ARM
    62: "x86_64",  # EM_X86_64
    3: "x86",  # EM_386
}


def _ensure_dirs():
    for d in (TOOLS_CACHE_DIR, BUILDS_DIR, UPLOADS_DIR):
        d.mkdir(parents=True, exist_ok=True)


def _log(job_id: str, msg: str):
    with _JOBS_LOCK:
        job = GADGET_JOBS.get(job_id)
        if job is not None:
            job["logs"].append({"ts": int(time.time() * 1000), "text": str(msg)})


log_gadget_job = _log

# Gadget 独立监听端口池（避开默认 27042 被多个后台 Gadget 抢占串包的问题）
GADGET_PORT_RANGE = (20000, 55000)
GADGET_PORTS_FILE = DATA_DIR / "gadget_ports.json"
_recent_ports: set[int] = set()
_recent_lock = threading.Lock()


def list_device_listening_ports(serial: str | None) -> set[int]:
    """读取设备 /proc/net/tcp 与 tcp6 中处于 LISTEN（st=0A）的本地端口集合。失败时返回空集。"""
    ports: set[int] = set()
    try:
        raw = _run_adb(["shell", "cat", "/proc/net/tcp", "/proc/net/tcp6"], serial=serial, timeout=6).decode("utf-8", "ignore")
    except Exception:
        return ports
    for line in raw.splitlines():
        parts = line.split()
        if len(parts) >= 4 and ":" in parts[1] and parts[3].upper() == "0A":
            try:
                p = int(parts[1].split(":", 1)[1], 16)
                if 0 < p <= 65535:
                    ports.add(p)
            except ValueError:
                continue
    return ports


def pick_free_gadget_port(serial: str | None, preferred: int | None = None, log=None) -> int:
    """为 Gadget 挑选独立高位端口：显式 preferred 优先（校验未占用），否则随机避开设备已监听与近期已分配端口。"""
    log = log or (lambda _m: None)
    listening = list_device_listening_ports(serial)
    if preferred:
        p = int(preferred)
        if not (1024 <= p <= 65535):
            raise ValueError(f"无效的 Gadget 端口 {p}（允许范围 1024~65535）")
        if p in listening:
            raise RuntimeError(f"指定的 Gadget 端口 {p} 已被设备上其他进程监听，请更换端口或留空自动分配")
        with _recent_lock:
            _recent_ports.add(p)
        log(f"使用指定 Gadget 监听端口：{p}")
        return p

    rng = random.SystemRandom()
    lo, hi = GADGET_PORT_RANGE
    for _ in range(80):
        p = rng.randint(lo, hi)
        with _recent_lock:
            if p in listening or p in _recent_ports:
                continue
            _recent_ports.add(p)
            log(f"自动分配独立 Gadget 监听端口：{p}（已避开设备已监听端口与 27042 默认冲突）")
            return p
    # 极端兜底：顺序扫描可用端口
    for p in range(lo, hi + 1):
        with _recent_lock:
            if p not in listening and p not in _recent_ports:
                _recent_ports.add(p)
                return p
    raise RuntimeError(f"端口池 {lo}~{hi} 已无可用端口可供 Gadget 监听")


def _load_gadget_port_map() -> dict:
    try:
        if GADGET_PORTS_FILE.is_file():
            data = json.loads(GADGET_PORTS_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
    except Exception:
        pass
    return {}


def remember_gadget_port(serial: str | None, package: str, port: int) -> None:
    """记录包名+设备最近一次使用的 Gadget 端口，供后续 start_session(launch_mode='gadget') 不传端口时自动找回。"""
    if not package or not port:
        return
    try:
        with _recent_lock:
            data = _load_gadget_port_map()
            data[f"{serial or ''}|{package}"] = int(port)
            GADGET_PORTS_FILE.parent.mkdir(parents=True, exist_ok=True)
            tmp = GADGET_PORTS_FILE.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(GADGET_PORTS_FILE)
    except Exception:
        pass


def recall_gadget_port(serial: str | None, package: str) -> int:
    try:
        with _recent_lock:
            data = _load_gadget_port_map()
            val = int(data.get(f"{serial or ''}|{package}") or 0)
            return val if 1024 <= val <= 65535 else 0
    except Exception:
        return 0


def connect_gadget_session_with_retry(
    create_session_fn,
    package: str,
    base_options: dict,
    max_attempts: int = 3,
    ready_timeout_s: float = 45.0,
    backoff_s: float = 3.0,
    poll_interval_s: float = 0.5,
    log=None,
    sleep_fn=time.sleep,
    clock=time.monotonic,
) -> tuple[str, dict]:
    """创建 Gadget Hook 会话并等待其真正进入 running；失败/超时停止该会话并退避重试，最多 max_attempts 次。

    仅在会话 status=running 时返回 (session_id, state)；全部失败抛出 RuntimeError，杜绝「job done 但 session error」假完成。
    """
    log = log or (lambda _m: None)
    last_err = "未执行连接"
    max_attempts = max(1, int(max_attempts))
    for attempt in range(1, max_attempts + 1):
        opts = dict(base_options)
        log(f"第 {attempt}/{max_attempts} 次创建 Gadget Hook 会话并连接 ...")
        sess = None
        try:
            sess = create_session_fn(package, mode="frida", options=opts)
            deadline = clock() + max(0.1, float(ready_timeout_s))
            st = sess.get_state() or {}
            while True:
                st = sess.get_state() or {}
                status = st.get("status")
                if status == "running":
                    log(f"Gadget 会话已进入 running（session_id={sess.session_id}，第 {attempt} 次尝试成功）")
                    return sess.session_id, st
                if status in ("error", "stopped"):
                    last_err = st.get("error") or f"会话状态变为 {status}"
                    break
                remaining = deadline - clock()
                if remaining <= 0:
                    last_err = f"{ready_timeout_s:.0f}s 内会话仍为 {status}（未完成加载）"
                    break
                sleep_fn(min(float(poll_interval_s), max(0.01, remaining)))
        except Exception as e:
            last_err = str(e) or type(e).__name__
        finally:
            if sess is not None:
                try:
                    # 确认未返回 running 时才停止；若已 running 直接返回不会走到这里
                    st_now = sess.get_state() or {}
                    if st_now.get("status") != "running":
                        sess.stop()
                except Exception:
                    pass

        if attempt < max_attempts:
            log(f"第 {attempt} 次连接未成功：{str(last_err)[:200]}；{backoff_s}s 后重试（含旧连接/端口映射清理）")
            sleep_fn(float(backoff_s))
        else:
            log(f"第 {attempt} 次连接仍未成功：{str(last_err)[:200]}")

    raise RuntimeError(
        f"Gadget 会话自动连接 {max_attempts} 次均未进入 running，最后原因：{last_err}。"
        "请确认手机端测试包未被闪退拦截（可用 get_screen 查看），或稍后手动 start_session(launch_mode='gadget') 重连"
    )


def get_job(job_id: str) -> dict | None:
    with _JOBS_LOCK:
        j = GADGET_JOBS.get(job_id)
        return json.loads(json.dumps(j, ensure_ascii=False)) if j else None


def _run_proc(cmd: list, timeout: float = 180.0, cwd: str | None = None) -> str:
    r = subprocess.run(
        [str(c) for c in cmd],
        capture_output=True,
        timeout=timeout,
        cwd=cwd,
        shell=False,
        creationflags=CREATE_NO_WINDOW,
    )
    out = (r.stdout or b"").decode("utf-8", errors="replace")
    err = (r.stderr or b"").decode("utf-8", errors="replace")
    if r.returncode != 0:
        tail = (err + "\n" + out).strip()[-1500:]
        raise RuntimeError(f"命令执行失败 (rc={r.returncode}): {' '.join(str(c) for c in cmd[:4])}\n{tail}")
    return (out + "\n" + err).strip()


def _pm_path_installed(serial: str | None, package: str) -> bool:
    try:
        out = _run_adb(["shell", "pm", "path", package], serial=serial, timeout=10).decode("utf-8", "replace")
        return "package:" in out
    except Exception:
        return False


def ensure_package_uninstalled(serial: str | None, package: str, log=None) -> bool:
    """卸载前先探测是否已安装；首次安装（未装原包）时跳过卸载，避免 pm uninstall 报 Failure 中断任务。"""
    log = log or (lambda _msg: None)
    if not package:
        return False
    if not _pm_path_installed(serial, package):
        log(f"设备当前未安装 {package}，跳过卸载，直接安装重签名测试包")
        return False
    log(f"正在卸载原签名应用 {package}（将清空其本地数据）...")
    _run_adb(["shell", "pm", "uninstall", package], serial=serial, timeout=60)
    if _pm_path_installed(serial, package):
        raise RuntimeError(f"卸载后仍检测到 {package}，请检查设备是否禁止卸载该应用或存在多用户残留")
    return True


def find_java() -> str:
    cand = []
    if os.environ.get("JAVA_HOME"):
        cand.append(Path(os.environ["JAVA_HOME"]) / "bin" / ("java.exe" if os.name == "nt" else "java"))
    w = shutil.which("java")
    if w:
        cand.append(Path(w))
    for pat in (r"C:\Program Files\Java\jdk*\bin\java.exe", r"C:\Program Files\Eclipse Adoptium\jdk*\bin\java.exe"):
        cand.extend(sorted(Path("/").glob(pat.lstrip("C:/"))) if False else [])
    # Windows 常见安装目录 glob
    for base in ("C:/Program Files/Java", "C:/Program Files/Eclipse Adoptium"):
        b = Path(base)
        if b.is_dir():
            cand.extend(sorted(b.glob("*/bin/java.exe")))
    for c in cand:
        if c and c.is_file():
            return str(c)
    raise RuntimeError("未找到 java 命令，请先安装 JDK（建议 JDK 17+）并加入 PATH 或设置 JAVA_HOME")


def find_apktool_jar(job_id: str | None = None) -> Path:
    """优先复用本机已有 apktool jar，否则自动下载到缓存目录。"""
    _ensure_dirs()
    env_jar = os.environ.get("APKTOOL_JAR")
    candidates = []
    if env_jar:
        candidates.append(Path(env_jar))
    for folder in (Path("D:/tools/apktool"), Path.home() / "tools" / "apktool"):
        if folder.is_dir():
            candidates.extend(sorted(folder.glob("apktool*.jar"), reverse=True))
    cached = sorted(TOOLS_CACHE_DIR.glob("apktool*.jar"), reverse=True)
    candidates.extend(cached)
    for c in candidates:
        if c.is_file() and c.stat().st_size > 5 * 1024 * 1024:
            if job_id:
                _log(job_id, f"复用本机 apktool：{c}")
            return c

    target = TOOLS_CACHE_DIR / "apktool_2.10.1.jar"
    url = "https://github.com/iBotPeaches/Apktool/releases/download/v2.10.1/apktool_2.10.1.jar"
    if job_id:
        _log(job_id, "本机未发现 apktool，正在自动下载 apktool_2.10.1.jar ...")
    _download_file(url, target, timeout=120)
    if target.stat().st_size < 5 * 1024 * 1024:
        raise RuntimeError("下载的 apktool 文件异常（体积过小）")
    return target


def _download_file(url: str, target: Path, timeout: float = 180.0):
    import requests

    tmp = target.with_suffix(target.suffix + ".download")
    last_err = ""
    for label, proxies in (
        ("proxy7890", {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}),
        ("direct", None),
    ):
        try:
            sess = requests.Session()
            sess.trust_env = False
            with sess.get(url, stream=True, timeout=(10, timeout), proxies=proxies) as r:
                if r.status_code != 200:
                    raise RuntimeError(f"HTTP {r.status_code}")
                with open(tmp, "wb") as out:
                    for chunk in r.iter_content(chunk_size=256 * 1024):
                        if chunk:
                            out.write(chunk)
            tmp.replace(target)
            return
        except Exception as e:
            last_err = f"{label}: {e}"
            tmp.unlink(missing_ok=True)
    raise RuntimeError(f"下载失败 {url}：{last_err}")


LEGACY_GADGET_DIR = Path("D:/tools/frida-gadget")


def ensure_gadget_so(version: str, abi: str, job_id: str | None = None) -> Path:
    """确保本地有严格匹配 frida 版本与设备 ABI 的 libfrida-gadget.so。

    同时校验 ELF 架构与二进制内嵌版本号字符串：防止把本机遗留的 16.x 同名 libfrida-gadget.so
    误当作 17.x 注入，导致 Gadget 协议握手失败（ProtocolError）。
    """
    _ensure_dirs()
    arch_name = _ABI_TO_FRIDA.get(abi)
    if not arch_name:
        raise RuntimeError(f"暂不支持为设备 ABI {abi} 准备 frida-gadget（支持 arm64-v8a / armeabi-v7a / x86_64 / x86）")
    target = TOOLS_CACHE_DIR / f"frida-gadget-{version}-android-{arch_name}.so"
    expected_machine = {"arm64-v8a": 183, "armeabi-v7a": 40, "x86_64": 62, "x86": 3}[abi]
    ver_bytes = str(version).encode("ascii")

    def _valid_so(p: Path) -> bool:
        if not p.is_file() or p.stat().st_size < 1024 * 1024:
            return False
        data = p.read_bytes()
        if data[:4] != b"\x7fELF":
            return False
        machine = struct.unpack("<H", data[18:20])[0]
        return machine == expected_machine and ver_bytes in data

    if _valid_so(target):
        if job_id:
            _log(job_id, f"复用缓存的 frida-gadget {version}（{arch_name}）")
        return target

    # 仅复用文件名明确带版本号的二进制，不碰无版本号的 libfrida-gadget.so
    cand = LEGACY_GADGET_DIR / f"frida-gadget-{version}-android-{arch_name}.so"
    if _valid_so(cand):
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(cand, target)
        if job_id:
            _log(job_id, f"复用本机已有 frida-gadget 二进制：{cand}")
        return target
    if target.exists():
        # 缓存里是同名的错误版本二进制，清理后重新准备
        target.unlink(missing_ok=True)

    xz_cache = TOOLS_CACHE_DIR / f"frida-gadget-{version}-android-{arch_name}.so.xz"
    url = f"https://github.com/frida/frida/releases/download/{version}/frida-gadget-{version}-android-{arch_name}.so.xz"

    for attempt in range(2):
        if not xz_cache.is_file():
            if job_id:
                _log(job_id, f"正在下载官方 frida-gadget {version}（{arch_name}）...")
            _download_file(url, xz_cache, timeout=180)

        tmp = target.with_suffix(".tmp")
        try:
            with lzma.open(xz_cache, "rb") as fin, open(tmp, "wb") as fout:
                shutil.copyfileobj(fin, fout, length=512 * 1024)
            tmp.replace(target)
        except Exception:
            tmp.unlink(missing_ok=True)
            xz_cache.unlink(missing_ok=True)
            if attempt == 0:
                continue
            raise RuntimeError(f"frida-gadget {version} 压缩包解压失败") from None
        finally:
            tmp.unlink(missing_ok=True)

        if _valid_so(target):
            return target
        # 解压出来版本不符：删除缓存重新下载一次再校验
        target.unlink(missing_ok=True)
        xz_cache.unlink(missing_ok=True)

    raise RuntimeError(f"解压后的 frida-gadget 未通过版本/架构校验（期望版本 {version}，ABI {abi}）")


def _find_sdk_jar_and_tools() -> tuple[Path | None, Path | None, Path | None]:
    """返回 (apksigner.jar, zipalign.exe, build-tools 目录)。"""
    roots = []
    for env_k in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        if os.environ.get(env_k):
            roots.append(Path(os.environ[env_k]))
    local_appdata = os.environ.get("LOCALAPPDATA")
    if local_appdata:
        roots.append(Path(local_appdata) / "Android" / "Sdk")
    roots.extend([Path("D:/AndroidSDK"), Path("E:/AndroidSDK"), Path.home() / "Android" / "Sdk"])

    for root in roots:
        bt = root / "build-tools"
        if not bt.is_dir():
            continue
        jars = sorted(bt.glob("*/lib/apksigner.jar"), reverse=True)
        zips = sorted(bt.glob("*/zipalign.exe"), reverse=True)
        if jars:
            return jars[0], (zips[0] if zips else None), jars[0].parents[2]
    return None, None, None


def _find_keytool() -> str:
    j = Path(find_java()).parent / ("keytool.exe" if os.name == "nt" else "keytool")
    if j.is_file():
        return str(j)
    w = shutil.which("keytool")
    if w:
        return w
    raise RuntimeError("未找到 keytool（JDK 自带），无法生成签名证书")


def _ensure_keystore(job_id: str | None = None) -> Path:
    _ensure_dirs()
    ks = TOOLS_CACHE_DIR / "camilleland.keystore"
    if ks.is_file() and ks.stat().st_size > 1000:
        return ks
    _run_proc([
        _find_keytool(), "-genkeypair", "-v", "-keystore", str(ks),
        "-storepass", "camilleland", "-keypass", "camilleland", "-alias", "camilleland",
        "-keyalg", "RSA", "-keysize", "2048", "-validity", "36500",
        "-dname", "CN=CamilleLand Gadget, OU=Security, O=CamilleLand, L=GZ, ST=GD, C=CN",
    ], timeout=60)
    if job_id:
        _log(job_id, "已生成自签名调试证书（仅用于 Gadget 测试包）")
    return ks


def pull_device_apk(serial: str | None, package: str, work_dir: Path, abi: str, job_id: str) -> Path:
    """从设备提取 base APK；若存在对应 ABI 的 split_config APK 则合并其 lib/ 入库（兼容 Flutter 分包应用）。"""
    raw = _text(_run_adb(["shell", "pm", "path", package], serial=serial, timeout=15))
    paths = []
    for ln in raw.splitlines():
        ln = ln.strip()
        if ln.startswith("package:"):
            paths.append(ln[len("package:"):].strip())
    if not paths:
        raise RuntimeError(f"设备上未找到包 {package}（请确认包名拼写正确）")

    base = None
    abi_split = None
    abi_flavor = abi.replace("-", "_")  # arm64_v8a / armeabi_v7a? split 目录中 armeabi-v7a 常写作 arm64_v8a / armeabi_v7a
    abi_alias = {"arm64-v8a": ["arm64_v8a", "arm64"], "armeabi-v7a": ["armeabi_v7a"], "x86_64": ["x86_64"], "x86": ["x86"]}.get(abi, [])
    for p in paths:
        name = Path(p).name
        if name == "base.apk" or (base is None and "split_config" not in name and "split." not in name):
            base = p
        for a in abi_alias:
            if f"split_config.{a}.apk" in name or f".{a}.apk" in name:
                abi_split = p
    if base is None:
        base = paths[0]

    local_base = work_dir / "base_original.apk"
    _log(job_id, f"正在从设备拉取 {base} ...")
    _run_proc(["adb"] + (["-s", serial] if serial else []) + ["pull", base, str(local_base)], timeout=120)

    if abi_split:
        _log(job_id, f"检测到 ABI 分包，合并原生库：{abi_split}")
        local_split = work_dir / "split_abi.apk"
        _run_proc(["adb"] + (["-s", serial] if serial else []) + ["pull", abi_split, str(local_split)], timeout=120)
        merged = work_dir / "base_merged.apk"
        with zipfile.ZipFile(local_base, "r") as zin, zipfile.ZipFile(merged, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename.startswith("lib/"):
                    continue
                zout.writestr(item, zin.read(item.filename))
            with zipfile.ZipFile(local_split, "r") as zsp:
                for item in zsp.infolist():
                    if item.filename.startswith("lib/"):
                        zi = zipfile.ZipInfo(item.filename)
                        zout.writestr(zi, zsp.read(item.filename), compress_type=zipfile.ZIP_STORED)
        return merged
    return local_base


def _parse_axml(data: bytes) -> tuple[list, dict]:
    """极简二进制 AndroidManifest.xml (AXML) 解析器：返回 (扁平节点事件列表, 属性信息)。"""
    strings = []

    def u32(o):
        return struct.unpack_from("<I", data, o)[0]

    def u16(o):
        return struct.unpack_from("<H", data, o)[0]

    pos = 8  # 跳过 RES_XML_TYPE 外层头
    end_all = len(data)
    events = []
    stack_depth = 0
    while pos + 8 <= end_all:
        ctype = u16(pos)
        hsize = u16(pos + 2)
        csize = u32(pos + 4)
        if csize <= 0:
            break
        if ctype == 0x0001:  # String pool
            scnt = u32(pos + 8)
            flags = u32(pos + 16)
            str_start = u32(pos + 20)
            utf8 = bool(flags & 0x100)
            offsets_base = pos + hsize
            data_base = pos + str_start
            for i in range(scnt):
                so = u32(offsets_base + i * 4)
                s_pos = data_base + so
                try:
                    if utf8:
                        # UTF-8 编码：先跳过 u16 长度前缀，再读 u8 字节长度
                        p = s_pos
                        b1 = data[p]
                        p += 2 if (b1 & 0x80) else 1
                        b2 = data[p]
                        if b2 & 0x80:
                            blen = ((b2 & 0x7F) << 8) | data[p + 1]
                            p += 2
                        else:
                            blen = b2
                            p += 1
                        s = data[p:p + blen].decode("utf-8", errors="replace")
                    else:
                        s0 = u16(s_pos)
                        if s0 & 0x8000:
                            slen = ((s0 & 0x7FFF) << 16) | u16(s_pos + 2)
                            real_start = s_pos + 4
                        else:
                            slen = s0
                            real_start = s_pos + 2
                        s = data[real_start:real_start + slen * 2].decode("utf-16-le", errors="replace")
                    strings.append(s)
                except Exception:
                    strings.append("")
        elif ctype == 0x0102:  # Start element
            name_idx = u32(pos + 20)
            name = strings[name_idx] if name_idx < len(strings) else ""
            attr_start = u16(pos + 24)
            attr_cnt = u16(pos + 28)
            attrs = {}
            abase = pos + 16 + attr_start
            for i in range(attr_cnt):
                ao = abase + i * 20
                aname_idx = u32(ao + 4)
                raw_val = u32(ao + 8)
                dtype = data[ao + 15]
                dval = u32(ao + 16)
                aname = strings[aname_idx] if aname_idx < len(strings) else ""
                if raw_val != 0xFFFFFFFF and raw_val < len(strings):
                    aval = strings[raw_val]
                elif dtype == 0x03 and dval < len(strings):
                    aval = strings[dval]
                elif dtype == 0x12:
                    aval = "true" if dval else "false"
                else:
                    aval = str(dval)
                attrs[aname] = aval
            events.append((stack_depth, name, attrs))
            stack_depth += 1
        elif ctype == 0x0103:
            stack_depth = max(0, stack_depth - 1)
        pos += csize
    return events, {}


def parse_manifest_info(work_dir: Path) -> tuple[str, str | None, list[str], dict]:
    """解析 AndroidManifest.xml（兼容文本 XML 与二进制 AXML），返回 (package, app_name, launchers, app_attrs)。"""
    import xml.etree.ElementTree as ET

    mpath = work_dir / "AndroidManifest.xml"
    raw = mpath.read_bytes()
    pkg, app_name, launchers, app_attrs = "", None, [], {}

    if raw[:2] == b"\x03\x00":
        events, _ = _parse_axml(raw)
        for _, name, attrs in events:
            if name == "manifest":
                pkg = attrs.get("package", "")
            elif name == "application":
                app_name = attrs.get("name")
                app_attrs = dict(attrs)
                break
        # 精确扫描 launcher：对每个 activity 节点收集其后 depth 更深的 intent-filter 内 action/category
        for i, (depth, name, attrs) in enumerate(events):
            if name not in ("activity", "activity-alias"):
                continue
            actions, cats = set(), set()
            for d2, n2, a2 in events[i + 1:]:
                if d2 <= depth:
                    break
                if n2 == "action":
                    actions.add(a2.get("name", ""))
                elif n2 == "category":
                    cats.add(a2.get("name", ""))
            nm = attrs.get("name")
            if nm and "android.intent.action.MAIN" in actions and "android.intent.category.LAUNCHER" in cats:
                launchers.append(nm)
        # 兜底活动列表
        for depth, name, attrs in events:
            if name == "activity" and attrs.get("name") and attrs["name"] not in launchers:
                launchers.append(attrs["name"])
        return pkg, app_name, launchers, app_attrs

    ns = "{http://schemas.android.com/apk/res/android}"
    tree = ET.fromstring(raw)
    pkg = tree.attrib.get("package", "")
    app_el = tree.find("application")
    if app_el is not None:
        app_name = app_el.attrib.get(ns + "name")
        app_attrs = {k.replace(ns, ""): v for k, v in app_el.attrib.items()}
    for act_tag in ("activity", "activity-alias"):
        for act in tree.iter(act_tag):
            for it in act.findall("intent-filter"):
                actions = [a.attrib.get(ns + "name") for a in it.findall("action")]
                cats = [c.attrib.get(ns + "name") for c in it.findall("category")]
                if "android.intent.action.MAIN" in actions and "android.intent.category.LAUNCHER" in cats:
                    nm = act.attrib.get(ns + "name")
                    if nm and nm not in launchers:
                        launchers.append(nm)
    for act in tree.iter("activity"):
        nm = act.attrib.get(ns + "name")
        if nm and nm not in launchers:
            launchers.append(nm)
    return pkg, app_name, launchers, app_attrs


def _full_class_name(pkg: str, name: str) -> str:
    if name.startswith("."):
        return pkg + name
    if "." not in name and pkg:
        return pkg + "." + name
    return name


def find_smali_file(work_dir: Path, class_name: str) -> Path | None:
    rel = class_name.replace(".", "/") + ".smali"
    for d in sorted(work_dir.glob("smali*")):
        if d.is_dir():
            cand = d / rel
            if cand.is_file():
                return cand
    return None


def _build_loadlibrary_smali(reg: str) -> str:
    return (
        f"const-string {reg}, \"frida-gadget\"\n"
        f"    invoke-static {{{reg}}}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V\n"
        "    "
    )


def inject_load_library_into_smali(smali_path: Path) -> str:
    """在目标 smali 类的 <clinit> 头部注入 loadLibrary；无 <clinit> 则新建一个，安全扩容寄存器。"""
    text = smali_path.read_text(encoding="utf-8", errors="ignore")
    if '"frida-gadget"' in text and "loadLibrary" in text:
        return "already_injected"

    clinit_re = re.compile(r"(\.method\s+static\s+constructor\s+<clinit>\(\)V[\s\S]*?)(\.end\s+method)")
    m = clinit_re.search(text)
    if m:
        body = m.group(1)
        loc_m = re.search(r"^(\s*)\.locals\s+(\d+)", body, flags=re.M)
        if loc_m:
            n = int(loc_m.group(2))
            reg = f"v{n}"
            new_hdr = f"{loc_m.group(1)}.locals {n + 1}"
            body_new = body[:loc_m.start()] + new_hdr + body[loc_m.end():]
            insert_pos = body_new.index(new_hdr) + len(new_hdr)
        else:
            reg_m = re.search(r"^(\s*)\.registers\s+(\d+)", body, flags=re.M)
            if not reg_m:
                raise RuntimeError(f"无法解析寄存器声明：{smali_path}")
            r = int(reg_m.group(2))
            new_hdr = f"{reg_m.group(1)}.registers {r + 1}"
            body_new = body[:reg_m.start()] + new_hdr + body[reg_m.end():]
            reg = f"v{r}"
            insert_pos = body_new.index(new_hdr) + len(new_hdr)
        body_new = body_new[:insert_pos] + "\n    " + _build_loadlibrary_smali(reg) + body_new[insert_pos:]
        text = text[:m.start(1)] + body_new + text[m.end(1):]
        smali_path.write_text(text, encoding="utf-8")
        return "clinit"

    # 没有 <clinit> 时新建静态初始化块（smali 无 .end class 结束标记，直接追加到文件末尾即可）
    new_method = (
        "\n.method static constructor <clinit>()V\n"
        "    .locals 1\n\n"
        "    const-string v0, \"frida-gadget\"\n\n"
        "    invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V\n\n"
        "    return-void\n"
        ".end method\n"
    )
    text = text.rstrip() + "\n" + new_method
    smali_path.write_text(text, encoding="utf-8")
    return "new_clinit"


def _axml_u16(b, o):
    return int.from_bytes(b[o:o + 2], "little")


def _axml_u32(b, o):
    return int.from_bytes(b[o:o + 4], "little")


def _axml_str_pool_chunk(strings: list[str], utf8: bool, orig_header: bytes) -> bytes:
    import struct

    offsets, blob = [], bytearray()
    for s in strings:
        offsets.append(len(blob))
        if utf8:
            raw_b = s.encode("utf-8")
            u16_len = len(s.encode("utf-16-le")) // 2

            def enc8(n):
                return bytes([n]) if n < 0x80 else bytes([0x80 | (n >> 8), n & 0xFF])

            blob += enc8(u16_len) + enc8(len(raw_b)) + raw_b + b"\x00"
        else:
            raw_b = s.encode("utf-16-le")
            u16_len = len(s.encode("utf-16-le")) // 2

            def enc16(n):
                return struct.pack("<H", n) if n < 0x8000 else struct.pack("<HH", 0x8000 | (n >> 16), n & 0xFFFF)

            blob += enc16(u16_len) + raw_b + b"\x00\x00"
    while len(blob) % 4:
        blob.append(0)

    hsz = 28
    sstart = hsz + 4 * len(strings)
    total = sstart + len(blob)
    hdr = bytearray(orig_header[:28])
    flags = int.from_bytes(orig_header[16:20], "little")
    # type, headerSize, size, stringCount, styleCount, flags, stringsStart, stylesStart
    struct.pack_into("<HHIIIIII", hdr, 0, 0x0001, hsz, total, len(strings), 0, flags, sstart, 0)
    return bytes(hdr) + b"".join(struct.pack("<I", o) for o in offsets) + b"\x00" * (sstart - hsz - 4 * len(offsets)) + bytes(blob)


def _axml_start_el(name_idx: int, ns_idx: int, attr_ns: int, attr_name: int, val_idx: int) -> bytes:
    import struct

    size = 56  # 36 头与扩展 + 1 个属性（20B）
    buf = bytearray(size)
    struct.pack_into("<HHI", buf, 0, 0x0102, 16, size)
    struct.pack_into("<II", buf, 8, 1, 0xFFFFFFFF)
    struct.pack_into("<II", buf, 16, ns_idx, name_idx)
    struct.pack_into("<HHHHHH", buf, 24, 20, 20, 1, 0, 0, 0)
    struct.pack_into("<III", buf, 36, attr_ns, attr_name, val_idx)
    struct.pack_into("<HBBI", buf, 48, 8, 0, 0x03, val_idx)  # TYPE_STRING
    return bytes(buf)


def _axml_end_el(name_idx: int, ns_idx: int) -> bytes:
    import struct

    buf = bytearray(24)
    struct.pack_into("<HHI", buf, 0, 0x0103, 16, 24)
    struct.pack_into("<II", buf, 8, 1, 0xFFFFFFFF)
    struct.pack_into("<II", buf, 16, ns_idx, name_idx)
    return bytes(buf)


def patch_binary_axml_manifest(raw: bytes, add_internet: bool = True, fix_enl: bool = False) -> tuple[bytes, dict]:
    """直接修改二进制 AndroidManifest.xml（AOSP ResXMLTree 格式），无需全量解码资源。

    - 向字符串池末尾追加字符串（不改变已有字符串索引，ResourceMap 无需变化）；
    - 在 <application> 前插入 <uses-permission android:name="android.permission.INTERNET" />；
    - 若原清单已有 extractNativeLibs 属性且需修正，原地改为 boolean true（TYPE_INT_BOOLEAN）。
    """
    import struct

    if raw[:2] != b"\x03\x00":
        raise RuntimeError("不是有效的二进制 AXML 文件")

    pos = 8
    sp_span = None
    strings, utf8, flags = [], False, 0
    root_ns = 0xFFFFFFFF
    app_info = None  # (chunk_start, attr_name_idx_for_enl_pos...)
    name_attr_idx = None
    android_ns_idx = None
    existing_perms = []
    enl_attr_offsets = []  # 每个包含 extractNativeLibs 属性的 StartElement 中该属性的绝对偏移

    while pos + 8 <= len(raw):
        ctype = _axml_u16(raw, pos)
        csize = _axml_u32(raw, pos + 4)
        hsize = _axml_u16(raw, pos + 2)
        if csize <= 0:
            break
        if ctype == 0x0001:
            sp_span = (pos, pos + csize)
            flags = _axml_u32(raw, pos + 16)
            utf8 = bool(flags & 0x100)
            scnt = _axml_u32(raw, pos + 8)
            str_start = _axml_u32(raw, pos + 20)
            for i in range(scnt):
                so = _axml_u32(raw, pos + hsize + i * 4)
                sp = pos + str_start + so
                if utf8:
                    b1 = raw[sp]
                    p = sp + (2 if (b1 & 0x80) else 1)
                    b2 = raw[p]
                    if b2 & 0x80:
                        blen = ((b2 & 0x7F) << 8) | raw[p + 1]
                        p += 2
                    else:
                        blen = b2
                        p += 1
                    strings.append(raw[p:p + blen].decode("utf-8", "replace"))
                else:
                    s0 = _axml_u16(raw, sp)
                    if s0 & 0x8000:
                        slen = ((s0 & 0x7FFF) << 16) | _axml_u16(raw, sp + 2)
                        sp += 4
                    else:
                        slen = s0
                        sp += 2
                    strings.append(raw[sp:sp + slen * 2].decode("utf-16-le", "replace"))
        elif ctype == 0x0102:
            name_idx = _axml_u32(raw, pos + 20)
            name = strings[name_idx] if name_idx < len(strings) else ""
            attr_start = _axml_u16(raw, pos + 24)
            attr_cnt = _axml_u16(raw, pos + 28)
            abase = pos + 16 + attr_start
            attrs_here = {}
            for i in range(attr_cnt):
                ao = abase + i * 20
                an_idx = _axml_u32(raw, ao + 4)
                aname = strings[an_idx] if an_idx < len(strings) else ""
                attrs_here[aname] = (ao, strings[_axml_u32(raw, ao + 8)] if _axml_u32(raw, ao + 8) < len(strings) else "")
                if aname == "name" and android_ns_idx is None:
                    name_attr_idx = an_idx
                    android_ns_idx = _axml_u32(raw, ao)
            if name == "manifest":
                root_ns = _axml_u32(raw, pos + 16)
            elif name == "uses-permission":
                existing_perms.append(attrs_here.get("name", (0, ""))[1])
            elif name == "application":
                if "extractNativeLibs" in attrs_here:
                    enl_attr_offsets.append(attrs_here["extractNativeLibs"][0])
                if app_info is None:
                    app_info = pos
        pos += csize

    if app_info is None:
        raise RuntimeError("二进制 AXML 中未找到 <application> 节点")

    info = {"internet_added": False, "enl_fixed": False}
    cur_raw = bytearray(raw)

    # 1) 原地修复 extractNativeLibs（等长修改，不影响偏移）
    if fix_enl:
        for ao in enl_attr_offsets:
            struct.pack_into("<I", cur_raw, ao + 8, 0xFFFFFFFF)  # rawValue 置空
            struct.pack_into("<HBBI", cur_raw, ao + 12, 8, 0, 0x12, 1)  # TYPE_INT_BOOLEAN = 1
        info["enl_fixed"] = bool(enl_attr_offsets)

    # 2) 追加 INTERNET 权限（保持根元素下位于 application 之前）
    if add_internet and "android.permission.INTERNET" not in existing_perms:
        if not sp_span:
            raise RuntimeError("二进制 AXML 缺少字符串池")
        sp_start, sp_end = sp_span
        work_strings = list(strings) + ["uses-permission", "android.permission.INTERNET"]
        # 复用已有 "name" 属性索引与 android 命名空间；若原包无任何属性则兜底追加
        if name_attr_idx is None:
            work_strings.append("name")
            name_attr_idx = len(work_strings) - 1
        if android_ns_idx is None:
            uri = "http://schemas.android.com/apk/res/android"
            if uri in work_strings:
                android_ns_idx = work_strings.index(uri)
            else:
                work_strings.append(uri)
                android_ns_idx = len(work_strings) - 1

        idx_uses = work_strings.index("uses-permission")
        idx_perm = work_strings.index("android.permission.INTERNET")
        el_bytes = _axml_start_el(idx_uses, root_ns, android_ns_idx, name_attr_idx, idx_perm) + _axml_end_el(idx_uses, root_ns)

        # 偏移重算：字符串池大小变化会影响其后所有 chunk，app_info 偏移需按新字符串池长度重新定位
        new_sp_chunk = _axml_str_pool_chunk(work_strings, utf8, bytes(raw[sp_start:sp_end]))
        prefix = bytes(cur_raw[:sp_start]) + new_sp_chunk
        # 在原 sp_end..app_info 之间找出原 StartElement 序列，逐个拷贝直到原 <application> 起始位置
        seg_start = sp_end
        seg_end_in_new = app_info  # app_info 之前内容按原字节顺序紧随字符串池之后（中间可能有 ResourceMap/StartNamespace 等 chunk，长度不变）
        # 注意：若 ResourceMap 在 sp_end 之后、其内容按 string index 映射——我们未改变原 index，只追加尾部 index，因此原样拷贝完全安全
        mid_len = app_info - sp_end
        inserted = bytes(cur_raw[seg_start:seg_start + mid_len]) + el_bytes
        suffix = bytes(cur_raw[app_info:])
        out = bytearray(prefix + inserted + suffix)
        struct.pack_into("<I", out, 4, len(out))
        info["internet_added"] = True
        return bytes(out), info

    return bytes(cur_raw), info


def _manifest_has_internet(work_dir: Path) -> bool:
    """判断清单是否已声明 INTERNET 权限（支持文本 XML 与二进制 AXML）。"""
    raw = (work_dir / "AndroidManifest.xml").read_bytes()
    if raw[:2] == b"\x03\x00":
        events, _ = _parse_axml(raw)
        return any(
            name == "uses-permission" and attrs.get("name") == "android.permission.INTERNET"
            for _, name, attrs in events
        )
    return "android.permission.INTERNET" in raw.decode("utf-8", errors="ignore")


def ensure_internet_permission(work_dir: Path) -> bool:
    """确保清单声明 android.permission.INTERNET。

    Gadget listen 模式需要在应用进程内创建 TCP socket；缺少 INTERNET 权限的应用进程
    不会被加入 inet(3003) 附加组，内核会直接拒绝 socket 创建（EPERM: Operation not permitted）。
    """
    manifest = work_dir / "AndroidManifest.xml"
    raw = manifest.read_bytes()
    if raw[:2] == b"\x03\x00":
        raise RuntimeError("AndroidManifest.xml 仍为二进制 AXML，无法直接写入 INTERNET 权限")
    text = raw.decode("utf-8")
    if "android.permission.INTERNET" in text:
        return False
    tag = '<uses-permission android:name="android.permission.INTERNET" />\n    '
    if re.search(r"<application\b", text):
        new_text = re.sub(r"<application\b", tag + "<application", text, count=1)
    else:
        # 兜底：插在 <manifest ...> 开标签之后
        new_text = re.sub(r"(<manifest\b[^>]*>)", r"\1\n    " + tag.strip(), text, count=1)
    if new_text == text:
        raise RuntimeError("无法定位清单插入位置以写入 INTERNET 权限")
    manifest.write_text(new_text, encoding="utf-8")
    return True


def ensure_extract_native_libs(work_dir: Path) -> bool:
    """确保 AndroidManifest.xml 的 application 开启 extractNativeLibs=true（避免重打包 so 压缩/对齐问题）。"""
    manifest = work_dir / "AndroidManifest.xml"
    raw = manifest.read_bytes()
    if raw[:2] == b"\x03\x00":
        raise RuntimeError("AndroidManifest.xml 仍为二进制 AXML，无法直接写入 extractNativeLibs")
    text = raw.decode("utf-8", errors="ignore")
    changed = False
    if "extractNativeLibs" in text:
        new_text = re.sub(r'extractNativeLibs="[^"]*"', 'extractNativeLibs="true"', text)
    else:
        new_text = re.sub(r"<application\b", '<application android:extractNativeLibs="true"', text, count=1)
    if new_text != text:
        manifest.write_text(new_text, encoding="utf-8")
        changed = True
    return changed


def build_and_install_gadget(
    job_id: str,
    serial: str | None,
    package: str,
    abi: str | None = None,
    apk_path: str | None = None,
    on_load_wait: bool = True,
    uninstall_first: bool = True,
    grant_runtime_permissions: bool = False,
    custom_inject_class: str | None = None,
    gadget_port: int = 0,
) -> dict:
    """同步执行完整 Gadget 构建与安装流程，返回注入参数与输出 APK 信息。"""
    import frida

    _ensure_dirs()
    t0 = time.time()
    java_bin = find_java()
    _log(job_id, f"Java 环境：{java_bin}")
    apktool_jar = find_apktool_jar(job_id)
    ks = _ensure_keystore(job_id)
    apksigner_jar, zipalign_exe, _ = _find_sdk_jar_and_tools()
    if not apksigner_jar:
        _log(job_id, "未找到 Android SDK apksigner.jar，将回退使用 JDK jarsigner 做 v1 签名")
    else:
        _log(job_id, f"签名工具：{apksigner_jar}")

    # 设备 ABI 自动识别
    if not abi and serial:
        try:
            abi = _text(_run_adb(["shell", "getprop", "ro.product.cpu.abi"], serial=serial, timeout=6)).strip()
        except Exception:
            pass
    abi = abi or "arm64-v8a"
    _log(job_id, f"目标 ABI：{abi}")

    local_ver = getattr(frida, "__version__", "16.5.9")
    gadget_so = ensure_gadget_so(local_ver, abi, job_id)
    _log(job_id, f"frida-gadget 就绪（{local_ver}，{gadget_so.stat().st_size // 1024 // 1024}MB）")

    ts = time.strftime("%Y%m%d_%H%M%S")
    safe_pkg = re.sub(r"[^\w.]", "_", package or "pkg")
    work_dir = BUILDS_DIR / f"{safe_pkg}_{ts}_{job_id[:6]}"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. 获取源 APK
    if apk_path and Path(apk_path).is_file():
        src_apk = Path(apk_path)
        _log(job_id, f"使用上传/指定的 APK：{src_apk}")
    else:
        if not serial:
            raise RuntimeError("未指定 APK 文件也未连接设备，无法提取目标 APK")
        src_apk = pull_device_apk(serial, package, work_dir, abi, job_id)

    with zipfile.ZipFile(src_apk, "r") as zf:
        names = zf.namelist()
        if "AndroidManifest.xml" not in names or not any(n.startswith("classes") and n.endswith(".dex") for n in names):
            raise RuntimeError("源文件不是有效的标准安装 APK（缺少 AndroidManifest.xml 或 classes.dex）")

    # 2. apktool 反编译（-r 保留 resources.arsc 不解析，大幅提升回编译成功率）
    decomp_dir = work_dir / "decompiled"
    _log(job_id, "正在用 apktool 反编译 DEX 为 smali（保留原资源不解析）...")
    _run_proc([java_bin, "-jar", str(apktool_jar), "d", "-f", "-r", str(src_apk), "-o", str(decomp_dir)], timeout=300)

    # 3. 确定插入目标类
    mf_pkg, app_cls, launchers, app_attrs = parse_manifest_info(decomp_dir)
    raw_manifest = (decomp_dir / "AndroidManifest.xml").read_bytes()
    is_bin_manifest = raw_manifest[:2] == b"\x03\x00"
    if is_bin_manifest:
        need_enl_bin = str(app_attrs.get("extractNativeLibs", "true")).lower() == "false"
        has_inet_bin = _manifest_has_internet(decomp_dir)
        if need_enl_bin or not has_inet_bin:
            mpath = decomp_dir / "AndroidManifest.xml"
            new_bin, minfo = patch_binary_axml_manifest(raw_manifest, add_internet=not has_inet_bin, fix_enl=need_enl_bin)
            mpath.write_bytes(new_bin)
            if not _manifest_has_internet(decomp_dir):
                mpath.write_bytes(raw_manifest)
                raise RuntimeError("二进制清单补丁校验未通过（未检测到 INTERNET 权限），已回滚原清单")
            if minfo.get("internet_added"):
                _log(job_id, "已在二进制清单中直接补入 android.permission.INTERNET 权限（确保 Gadget 可监听本地端口）")
            if minfo.get("enl_fixed"):
                _log(job_id, "已在二进制清单中将 extractNativeLibs 修正为 true")
    if not package and mf_pkg:
        package = mf_pkg
    pkg_name = package or mf_pkg
    candidates = []
    if custom_inject_class:
        candidates.append(custom_inject_class)
    if app_cls:
        candidates.append(_full_class_name(pkg_name, app_cls))
    for lc in launchers[:4]:
        candidates.append(_full_class_name(pkg_name, lc))

    chosen_cls, smali_file = None, None
    for cls in candidates:
        if not cls:
            continue
        sf = find_smali_file(decomp_dir, cls)
        if sf:
            chosen_cls, smali_file = cls, sf
            break
    if not smali_file:
        raise RuntimeError(f"在 smali 中未找到 Application 或启动 Activity 类（尝试过：{candidates[:4]}）。可手动填写“自定义注入类名”重试")

    mode = inject_load_library_into_smali(smali_file)
    _log(job_id, f"已在 {chosen_cls} 注入 System.loadLibrary(\"frida-gadget\")（方式：{mode}）")

    # 4. 放置 libfrida-gadget.so 与配置文件（独立随机高位端口，避免多个 Gadget 包抢 27042 串包）
    chosen_port = pick_free_gadget_port(
        serial, preferred=int(gadget_port or 0) or None, log=lambda m: _log(job_id, m)
    )
    lib_dir = decomp_dir / "lib" / abi
    lib_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(gadget_so, lib_dir / "libfrida-gadget.so")
    gadget_cfg = {
        "interaction": {
            "type": "listen",
            "address": "127.0.0.1",
            "port": chosen_port,
            "on_load": "wait" if on_load_wait else "resume",
        }
    }
    (lib_dir / "libfrida-gadget.config.so").write_text(json.dumps(gadget_cfg, indent=2), encoding="utf-8")
    if not is_bin_manifest:
        ensure_extract_native_libs(decomp_dir)
        if ensure_internet_permission(decomp_dir):
            _log(job_id, "已自动为测试包补充 android.permission.INTERNET 权限（确保 Gadget 可监听本地端口）")
    _log(job_id, f"已写入原生库与配置（on_load={'wait 阻塞等连接' if on_load_wait else 'resume 直接运行'}，监听 127.0.0.1:{chosen_port}）")

    # 5. 回编译
    rebuilt = work_dir / "rebuilt_unsigned.apk"
    _log(job_id, "正在回编译 APK ...")
    _run_proc([java_bin, "-jar", str(apktool_jar), "b", "-f", str(decomp_dir), "-o", str(rebuilt)], timeout=300)
    if not rebuilt.is_file() or rebuilt.stat().st_size < 10240:
        raise RuntimeError("回编译产物无效或过小")

    # 6. zipalign（可选优化）+ apksigner 签名
    input_for_sign = rebuilt
    if zipalign_exe and zipalign_exe.is_file():
        aligned = work_dir / "rebuilt_aligned.apk"
        try:
            _run_proc([str(zipalign_exe), "-f", "-p", "4", str(rebuilt), str(aligned)], timeout=60)
            if aligned.is_file():
                input_for_sign = aligned
                _log(job_id, "已完成 zipalign 对齐")
        except Exception as e:
            _log(job_id, f"zipalign 跳过（不影响安装）：{e}")

    signed = work_dir / "camilleland_gadget_signed.apk"
    if apksigner_jar and apksigner_jar.is_file():
        _run_proc([
            java_bin, "-cp", str(apksigner_jar), "com.android.apksigner.ApkSignerTool", "sign",
            "--ks", str(ks), "--ks-pass", "pass:camilleland", "--key-pass", "pass:camilleland",
            "--v1-signing-enabled", "true", "--v2-signing-enabled", "true",
            "--out", str(signed), str(input_for_sign),
        ], timeout=120)
    else:
        shutil.copyfile(input_for_sign, signed)
        jarsigner = str(Path(find_java()).parent / ("jarsigner.exe" if os.name == "nt" else "jarsigner"))
        _run_proc([
            jarsigner, "-keystore", str(ks), "-storepass", "camilleland", "-keypass", "camilleland",
            "-sigalg", "SHA256withRSA", "-digestalg", "SHA-256", str(signed), "camilleland",
        ], timeout=120)
    _log(job_id, f"APK 重签名成功（{signed.stat().st_size // 1024 // 1024}MB）")

    # 7. 安装到设备（重签名包与原签名冲突，需先卸载原包）
    installed = False
    if serial and uninstall_first and pkg_name:
        ensure_package_uninstalled(serial, pkg_name, log=lambda msg: _log(job_id, msg))
        _log(job_id, "正在安装 Gadget 测试包...")
        _log(job_id, "提示：部分国产 ROM（如 ColorOS/OriginOS/MIUI）会拦截安装并弹出深度扫描或风险确认页，请在手机屏幕上手动完成扫描并点击「继续安装 / 仍然安装」")
        out = _run_proc(
            ["adb", "-s", serial, "install"] + (["-g"] if grant_runtime_permissions else []) + [str(signed)],
            timeout=600,
        )
        if "Success" not in out:
            raise RuntimeError(f"adb install 未返回 Success：{out[-500:]}")
        installed = True
    elif serial and not uninstall_first:
        _log(job_id, "正在尝试覆盖安装（若原签名冲突将报错，可勾选先卸载原应用）...")
        out = _run_proc(
            ["adb", "-s", serial, "install", "-r"] + (["-g"] if grant_runtime_permissions else []) + [str(signed)],
            timeout=300,
        )
        if "Success" not in out:
            raise RuntimeError(f"覆盖安装失败（可能存在原签名冲突）：{out[-500:]}")
        installed = True

    cost = round(time.time() - t0, 1)
    remember_gadget_port(serial, pkg_name, chosen_port)
    _log(job_id, f"全流程耗时 {cost}s 完成" + ("，准备连接 Gadget ..." if installed else "（未自动安装，可手动 adb install）"))
    return {
        "package": pkg_name,
        "abi": abi,
        "serial": serial,
        "injected_class": chosen_cls,
        "gadget_version": local_ver,
        "gadget_port": chosen_port,
        "on_load_wait": on_load_wait,
        "installed": installed,
        "signed_apk": str(signed),
        "work_dir": str(work_dir),
        "cost_sec": cost,
    }


def submit_gadget_job(params: dict, on_built=None) -> str:
    """后台线程执行构建；on_built(result) 可传入回调（如自动创建并启动 HookSession）。"""
    serial_key = params.get("serial") or ""
    with _JOBS_LOCK:
        for jid, j in GADGET_JOBS.items():
            # 设备串号一致（或都未指定串号）且仍有 running 任务时拒绝重复提交，避免并发互卸互装与互停会话
            if j.get("status") == "running":
                running_serial = str((j.get("params_summary") or {}).get("serial") or "")
                if running_serial == str(serial_key):
                    raise RuntimeError(f"该设备已有 Gadget 注入任务正在执行中（job_id={jid}），请调用 gadget_job_status 等待其完成")
        job_id = uuid.uuid4().hex[:12]
        GADGET_JOBS[job_id] = {
            "job_id": job_id,
            "status": "running",
            "logs": [],
            "result": None,
            "error": "",
            "session_id": "",
            "params_summary": {"serial": serial_key, "gadget_port": int(params.get("gadget_port") or 0)},
            "created_at": int(time.time() * 1000),
        }

    def _worker():
        try:
            result = build_and_install_gadget(
                job_id=job_id,
                serial=params.get("serial") or None,
                package=params.get("package") or "",
                abi=params.get("abi") or None,
                apk_path=params.get("apk_path") or None,
                on_load_wait=bool(params.get("on_load_wait", True)),
                uninstall_first=bool(params.get("uninstall_first", True)),
                grant_runtime_permissions=bool(params.get("grant_runtime_permissions", False)),
                custom_inject_class=params.get("custom_inject_class") or None,
                gadget_port=int(params.get("gadget_port") or 0),
            )
            with _JOBS_LOCK:
                GADGET_JOBS[job_id]["result"] = result
            if result.get("installed") and on_built is not None:
                _log(job_id, "正在连接 Gadget 并加载 Hook 模块...")
                sid = on_built(result)
                with _JOBS_LOCK:
                    GADGET_JOBS[job_id]["session_id"] = sid or ""
            with _JOBS_LOCK:
                GADGET_JOBS[job_id]["status"] = "done"
        except Exception as e:
            traceback.print_exc()
            with _JOBS_LOCK:
                GADGET_JOBS[job_id]["status"] = "error"
                GADGET_JOBS[job_id]["error"] = str(e)
            _log(job_id, f"失败：{e}")

    threading.Thread(target=_worker, daemon=True, name=f"gadget-build-{job_id}").start()
    return job_id
