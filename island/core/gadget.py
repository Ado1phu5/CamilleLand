"""非 Root 真机 frida-gadget 一键注入、重签名与安装模块。"""

from __future__ import annotations

import json
import lzma
import os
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


def ensure_gadget_so(version: str, abi: str, job_id: str | None = None) -> Path:
    """确保本地有匹配 frida 版本与设备 ABI 的 libfrida-gadget.so（ELF 架构严格校验）。"""
    _ensure_dirs()
    arch_name = _ABI_TO_FRIDA.get(abi)
    if not arch_name:
        raise RuntimeError(f"暂不支持为设备 ABI {abi} 准备 frida-gadget（支持 arm64-v8a / armeabi-v7a / x86_64 / x86）")
    target = TOOLS_CACHE_DIR / f"frida-gadget-{version}-android-{arch_name}.so"
    expected_machine = {"arm64-v8a": 183, "armeabi-v7a": 40, "x86_64": 62, "x86": 3}[abi]

    def _valid_so(p: Path) -> bool:
        if not p.is_file() or p.stat().st_size < 1024 * 1024:
            return False
        with open(p, "rb") as f:
            head = f.read(20)
        if head[:4] != b"\x7fELF":
            return False
        machine = struct.unpack("<H", head[18:20])[0]
        return machine == expected_machine

    if _valid_so(target):
        if job_id:
            _log(job_id, f"复用缓存的 frida-gadget {version}（{arch_name}）")
        return target

    # 兼容本机已下载的 D:/tools/frida-gadget/ 中同版本二进制
    local_legacy = Path("D:/tools/frida-gadget")
    for cand in (local_legacy / f"frida-gadget-{version}-android-{arch_name}.so", local_legacy / "libfrida-gadget.so"):
        if _valid_so(cand):
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(cand, target)
            if job_id:
                _log(job_id, f"复用本机已有 frida-gadget 二进制：{cand}")
            return target

    xz_cache = TOOLS_CACHE_DIR / f"frida-gadget-{version}-android-{arch_name}.so.xz"
    if not xz_cache.is_file():
        url = f"https://github.com/frida/frida/releases/download/{version}/frida-gadget-{version}-android-{arch_name}.so.xz"
        if job_id:
            _log(job_id, f"正在下载官方 frida-gadget {version}（{arch_name}）...")
        _download_file(url, xz_cache, timeout=180)

    tmp = target.with_suffix(".tmp")
    try:
        with lzma.open(xz_cache, "rb") as fin, open(tmp, "wb") as fout:
            shutil.copyfileobj(fin, fout, length=512 * 1024)
        tmp.replace(target)
    finally:
        tmp.unlink(missing_ok=True)
    if not _valid_so(target):
        raise RuntimeError("解压后的 frida-gadget 不是有效 ELF 或 CPU 架构不匹配")
    return target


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


def ensure_extract_native_libs(work_dir: Path) -> bool:
    """确保 AndroidManifest.xml 的 application 开启 extractNativeLibs=true（避免重打包 so 压缩/对齐问题）。"""
    manifest = work_dir / "AndroidManifest.xml"
    text = manifest.read_text(encoding="utf-8", errors="ignore")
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
    if is_bin_manifest and str(app_attrs.get("extractNativeLibs", "true")).lower() == "false":
        _log(job_id, "检测到原包 extractNativeLibs=false 且清单为二进制，切换全量资源模式重新反编译以保证原生库正常释放")
        _run_proc([java_bin, "-jar", str(apktool_jar), "d", "-f", str(src_apk), "-o", str(decomp_dir)], timeout=300)
        mf_pkg, app_cls, launchers, app_attrs = parse_manifest_info(decomp_dir)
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

    # 4. 放置 libfrida-gadget.so 与配置文件
    lib_dir = decomp_dir / "lib" / abi
    lib_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(gadget_so, lib_dir / "libfrida-gadget.so")
    gadget_cfg = {
        "interaction": {
            "type": "listen",
            "address": "127.0.0.1",
            "port": 27042,
            "on_load": "wait" if on_load_wait else "resume",
        }
    }
    (lib_dir / "libfrida-gadget.config.so").write_text(json.dumps(gadget_cfg, indent=2), encoding="utf-8")
    ensure_extract_native_libs(decomp_dir)
    _log(job_id, f"已写入原生库与配置（on_load={'wait 阻塞等连接' if on_load_wait else 'resume 直接运行'}，监听 127.0.0.1:27042）")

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
        _log(job_id, f"正在卸载原签名应用 {pkg_name}（将清空其本地数据）...")
        _run_adb(["shell", "pm", "uninstall", pkg_name], serial=serial, timeout=60)
        _log(job_id, "正在安装 Gadget 测试包...")
        out = _run_proc(
            ["adb", "-s", serial, "install"] + (["-g"] if grant_runtime_permissions else []) + [str(signed)],
            timeout=300,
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
    _log(job_id, f"全流程耗时 {cost}s 完成" + ("，准备连接 Gadget ..." if installed else "（未自动安装，可手动 adb install）"))
    return {
        "package": pkg_name,
        "abi": abi,
        "serial": serial,
        "injected_class": chosen_cls,
        "gadget_version": local_ver,
        "on_load_wait": on_load_wait,
        "installed": installed,
        "signed_apk": str(signed),
        "work_dir": str(work_dir),
        "cost_sec": cost,
    }


def submit_gadget_job(params: dict, on_built=None) -> str:
    """后台线程执行构建；on_built(result) 可传入回调（如自动创建并启动 HookSession）。"""
    job_id = uuid.uuid4().hex[:12]
    with _JOBS_LOCK:
        GADGET_JOBS[job_id] = {
            "job_id": job_id,
            "status": "running",
            "logs": [],
            "result": None,
            "error": "",
            "session_id": "",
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
