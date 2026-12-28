"""ADB 与 Frida 设备/包/进程查询工具。"""

import lzma
import re
import shlex
import shutil
import subprocess
import threading
import time
from pathlib import Path

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
SCREENSHOT_LOCK = threading.Lock()

_ABI_TO_FRIDA = {
    "arm64-v8a": "arm64",
    "armeabi-v7a": "arm",
    "armeabi": "arm",
    "x86_64": "x86_64",
    "x86": "x86",
}


def _frida_cache_dir() -> Path:
    d = Path(r"D:\tools\frida-server")
    try:
        d.mkdir(parents=True, exist_ok=True)
        return d
    except Exception:
        from .models import DATA_DIR
        d2 = DATA_DIR / "frida-server"
        d2.mkdir(parents=True, exist_ok=True)
        return d2


def _ensure_local_frida_server(arch_name: str, version: str) -> Path:
    """下载并解压指定架构与版本的官方 frida-server 到本地持久缓存（自动走 7890 代理，失败回退直连）。"""
    import requests

    target = _frida_cache_dir() / f"frida-server-{version}-android-{arch_name}"
    if target.is_file() and target.stat().st_size > 1024 * 1024:
        with open(target, "rb") as f:
            if f.read(4) == b"\x7fELF":
                return target

    url = f"https://github.com/frida/frida/releases/download/{version}/frida-server-{version}-android-{arch_name}.xz"
    xz_tmp = target.with_suffix(".xz.download")
    last_err = ""
    for label, proxies in (
        ("proxy7890", {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}),
        ("direct", {}),
    ):
        try:
            sess = requests.Session()
            sess.trust_env = False
            with sess.get(url, stream=True, timeout=(10, 120), proxies=proxies or None) as r:
                if r.status_code != 200:
                    raise RuntimeError(f"HTTP {r.status_code}")
                with open(xz_tmp, "wb") as out:
                    for chunk in r.iter_content(chunk_size=256 * 1024):
                        if chunk:
                            out.write(chunk)
            break
        except Exception as e:
            last_err = f"{label}: {e}"
            xz_tmp.unlink(missing_ok=True)
    if not xz_tmp.is_file():
        raise RuntimeError(f"下载 frida-server 失败（{last_err}），请检查网络或代理 127.0.0.1:7890")

    elf_tmp = target.with_suffix(".elf.tmp")
    try:
        with lzma.open(xz_tmp, "rb") as fin, open(elf_tmp, "wb") as fout:
            shutil.copyfileobj(fin, fout, length=512 * 1024)
        with open(elf_tmp, "rb") as f:
            magic = f.read(4)
        if magic != b"\x7fELF":
            raise RuntimeError("下载内容不是有效的 ELF 可执行文件（可能版本号不存在）")
        elf_tmp.replace(target)
    finally:
        xz_tmp.unlink(missing_ok=True)
        elf_tmp.unlink(missing_ok=True)
    return target


def _is_transient_adb_err(text: str) -> bool:
    t = text.lower()
    return any(k in t for k in ("offline", "not found", "daemon not running", "closed", "still connecting", "cannot connect"))


def _run_adb_retry(args: list[str], serial: str | None = None, timeout: float = 8.0, retries: int = 4) -> bytes:
    """带瞬时掉线（offline / not found）自动重连重试的 adb 调用。"""
    last_err = ""
    for attempt in range(max(1, retries)):
        try:
            return _run_adb(args, serial=serial, timeout=timeout)
        except Exception as e:
            last_err = str(e)
            if _is_transient_adb_err(last_err) and attempt < retries - 1:
                try:
                    subprocess.run(["adb", "reconnect"], capture_output=True, timeout=5, creationflags=CREATE_NO_WINDOW)
                except Exception:
                    pass
                time.sleep(0.9)
                continue
            raise
    raise RuntimeError(last_err)


_SU_MODE_CACHE = {}


def _run_su(serial: str | None, inner_cmd: str, timeout: float = 8.0) -> str:
    """以 root 执行 shell 脚本：兼容 Magisk su 与 adb root（shell 本身即 uid=0）两种环境，抗闪断。"""
    key = serial or "__default__"
    mode = _SU_MODE_CACHE.get(key)
    if mode is None:
        try:
            plain_id = _text(_run_adb(["shell", "id"], serial=serial, timeout=4))
            mode = "plain" if "uid=0" in plain_id else "su"
        except Exception:
            mode = "su"
        _SU_MODE_CACHE[key] = mode

    if mode == "plain":
        try:
            out = _run_adb_retry(["shell", "sh -c " + shlex.quote(inner_cmd)], serial=serial, timeout=timeout)
            return _text(out)
        except Exception:
            # 状态可能已变化，回退 su 模式再试
            out = _run_adb_retry(["shell", "su -c " + shlex.quote(inner_cmd)], serial=serial, timeout=timeout)
            _SU_MODE_CACHE[key] = "su"
            return _text(out)
    return _text(_run_adb_retry(["shell", "su -c " + shlex.quote(inner_cmd)], serial=serial, timeout=timeout))


def check_device_readiness(serial: str | None = None, try_adb_root: bool = False) -> dict:
    """只读环境体检（可选尝试 adb root）：检查 ADB、架构、系统版本、Root、SELinux、server 现状。"""
    import frida

    checks = []

    def add(key, name, status, detail, advice=""):
        checks.append({"key": key, "name": name, "status": status, "detail": detail, "advice": advice})

    def build_report(ready, summary):
        return {"ready": ready, "serial": serial or "", "summary": summary, "checks": checks}

    local_ver = getattr(frida, "__version__", "16.5.9")
    if not serial:
        try:
            out_dev = _text(_run_adb(["devices"], timeout=4))
            serials = [ln.split()[0] for ln in out_dev.splitlines()[1:] if len(ln.split()) == 2 and ln.split()[1] == "device"]
        except Exception:
            serials = []
    else:
        serials = [serial]
    summary = {
        "abi": "", "android": "", "root": False, "selinux": "",
        "server_installed": False, "server_version": "", "server_running": False,
        "local_frida_version": local_ver,
    }

    try:
        st_bytes = _run_adb_retry(["get-state"] if not serials else ["-s", serials[0], "get-state"], timeout=6, retries=3)
        st_txt = _text(st_bytes).strip()
        if st_txt == "device":
            add("adb", "ADB 设备连接", "pass", f"在线（{serials[0] if serials else '默认设备'}）")
        else:
            add("adb", "ADB 设备连接", "fail", f"设备状态异常：{st_txt}", "请确认模拟器/手机已开机并开启 USB 调试")
            return build_report(False, summary)
    except Exception as e:
        add("adb", "ADB 设备连接", "fail", f"ADB 连接未就绪：{e}", "请确认模拟器/手机已开机连接；若频繁掉线请检查数据线/USB 接口")
        return build_report(False, summary)

    active_serial = serial or (serials[0] if serials else None)
    if active_serial and not serial:
        summary["serial_resolved"] = active_serial

    # 合并一次 adb 调用拿 ABI/系统版本/SDK/SELinux，减少多轮 adb 往返遇瞬时断连概率
    abi = ""
    rel = ""
    sdk = ""
    se = ""
    try:
        props = _run_adb_retry(
            ["shell", "getprop ro.product.cpu.abi; echo SEP; getprop ro.build.version.release; echo SEP; getprop ro.build.version.sdk; echo SEP; getenforce"],
            serial=active_serial,
            timeout=6,
        ).decode("utf-8", "ignore")
        parts = [p.strip() for p in props.split("SEP")]
        abi = parts[0].strip() if len(parts) > 0 else ""
        rel = parts[1].strip() if len(parts) > 1 else ""
        sdk = parts[2].strip() if len(parts) > 2 else ""
        se = parts[3].strip() if len(parts) > 3 else ""
        summary["abi"] = abi
        summary["android"] = f"Android {rel} (API {sdk})"
    except Exception as e:
        add("arch", "CPU 架构检测", "fail", f"读取系统属性失败：{e}", "ADB 连接不稳定，请重试")

    if "arch" not in [c["key"] for c in checks]:
        arch_name = _ABI_TO_FRIDA.get(abi)
        if arch_name:
            add("arch", "CPU 架构适配", "pass", f"{abi} → 官方 android-{arch_name} 版本包可用")
        else:
            add("arch", "CPU 架构适配", "fail", f"暂不支持的 CPU 架构：{abi or '未知'}", "当前自动部署仅支持 arm64-v8a / armeabi-v7a / x86_64 / x86；请手动寻找对应架构 frida-server")

    add("android", "Android 系统版本", "pass", summary["android"] or "已识别")

    def _is_root_now() -> bool:
        try:
            out = _run_su(active_serial, "id", timeout=6)
            return "uid=0" in out
        except Exception:
            return False

    root_ok = _is_root_now()
    if not root_ok and try_adb_root:
        # 对 userdebug/eng 模拟器尝试开启 adb root
        try:
            subprocess.run(["adb"] + (["-s", active_serial] if active_serial else []) + ["root"], capture_output=True, timeout=8, creationflags=CREATE_NO_WINDOW)
            time.sleep(2.5)
            _SU_MODE_CACHE.pop(active_serial or "__default__", None)
            root_ok = _is_root_now()
            if root_ok:
                summary["root_via"] = "adb_root"
        except Exception:
            pass
    summary["root"] = root_ok
    if root_ok:
        add("root", "Root 权限", "pass", "已具备 Root 权限（可运行全局 frida-server）")
    else:
        add(
            "root", "Root 权限", "fail", "未获取 Root 权限（su 与 adb root 均不可用）",
            "无 root 无法运行全局 frida-server。可选方案：① 模拟器设置中开启 Root（或安装 Magisk 面具）后重启模拟器；② 真机解锁 BL 并刷入 Magisk；③ 非 root 环境需改用 frida-gadget 重打包 APK 注入"
        )

    try:
        summary["selinux"] = se
        if se.lower() == "enforcing":
            add("selinux", "SELinux 策略", "warn", "Enforcing（强制模式）", "部分 Android 13/14/16 设备 Enforcing 下可能限制注入；若 hook 异常可尝试临时执行 `adb shell su -c setenforce 0`")
        elif se:
            add("selinux", "SELinux 策略", "pass", se)
        else:
            add("selinux", "SELinux 策略", "warn", "未读取到状态（不影响预检）")
    except Exception:
        add("selinux", "SELinux 策略", "warn", "读取失败（不影响主流程）")

    bin_path = "/data/local/tmp/frida-server"
    try:
        chk = _run_su(
            active_serial,
            f"if [ -f {bin_path} ]; then echo INSTALLED; {bin_path} --version 2>/dev/null; fi; pidof frida-server 2>/dev/null",
            timeout=8,
        )
        installed = "INSTALLED" in chk
        m = re.search(r"\d+\.\d+\.\d+", chk)
        ver = m.group(0) if m else ""
        running = bool(re.search(r"(?m)^\d+(\s+\d+)*$", chk.splitlines()[-1].strip() if chk.strip() else "")) and any(
            tok.isdigit() for tok in chk.split()
        )
        # 更精确：在合并脚本里直接输出 RUNNING=pid 标记，避免数字混淆（下一版简化，此处用精确标记覆盖）
        chk2 = _run_su(active_serial, f"pidof frida-server || true", timeout=5).strip()
        running = bool(chk2 and all(t.isdigit() for t in chk2.split()))
        summary["server_installed"] = installed
        summary["server_version"] = ver
        summary["server_running"] = running
        if not root_ok:
            add("server", "设备 frida-server 现状", "warn", "未检查（需先获取 Root）")
        elif not installed:
            add("server", "设备 frida-server 现状", "warn", "未安装，预检通过后将自动下载部署 16.5.9 官方包")
        elif ver != local_ver:
            add("server", "设备 frida-server 现状", "warn", f"已安装版本 {ver or '未知'} 与本机 {local_ver} 不一致，拉起时将自动替换对齐")
        else:
            add("server", "设备 frida-server 现状", "pass", f"已安装 {ver}" + (f"，当前正在运行（PID {chk2.strip()}）" if running else "，当前未运行（拉起即可启动）"))
    except Exception as e:
        add("server", "设备 frida-server 现状", "warn", f"读取状态异常：{str(e)[:60]}")

    ready = all(c["status"] != "fail" for c in checks)
    return build_report(ready, summary)


def _run_adb(args: list[str], serial: str | None = None, timeout: float = 5.0) -> bytes:
    cmd = ["adb"]
    if serial:
        cmd += ["-s", str(serial)]
    cmd += list(args)
    is_screencap = "screencap" in args
    for attempt in range(3 if is_screencap else 1):
        if is_screencap:
            SCREENSHOT_LOCK.acquire()
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                timeout=timeout,
                shell=False,
                creationflags=CREATE_NO_WINDOW,
            )
        finally:
            if is_screencap:
                SCREENSHOT_LOCK.release()
        if not is_screencap or (proc.returncode == 0 and proc.stdout and proc.stdout[:4] == b"\x89PNG"):
            break
        time.sleep(0.2)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.decode("utf-8", errors="replace").strip() or "adb failed")
    return proc.stdout or b""


def _text(data: bytes) -> str:
    return (data or b"").decode("utf-8", errors="replace")


def check_frida_server(serial: str | None = None) -> bool:
    """通过真正的 frida-server RPC 验证握手且 access 级别为 full（排除非 root 的 jailed ADB fallback）。"""
    try:
        import frida
        if serial:
            dev = frida.get_device(str(serial), timeout=2)
        else:
            dev = frida.get_usb_device(timeout=2)
        params = dev.query_system_parameters() or {}
        # Frida 原生字段：无 root server 的 ADB fallback 模式返回 'jailed'，真正的 root server 返回 'full'
        access = params.get("access")
        if access is not None:
            return access == "full"
        return True
    except Exception:
        return False


_fs_status_cache = {}
_fs_status_lock = threading.Lock()


def frida_server_status(serial: str | None = None) -> dict:
    """轻量查询指定设备 frida-server 是否真实可用（3 秒缓存，避免频繁 RPC）。"""
    import time

    key = serial or "__default__"
    now = time.time()
    with _fs_status_lock:
        c = _fs_status_cache.get(key)
        if c and now - c[0] < 3.0:
            return c[1]

    t0 = time.time()
    ok = False
    access = ""
    try:
        import frida
        if serial:
            dev = frida.get_device(str(serial), timeout=2)
        else:
            dev = frida.get_usb_device(timeout=2)
        params = dev.query_system_parameters() or {}
        access = str(params.get("access") or "")
        ok = (access == "full") if access else True
    except Exception:
        ok = False
    res = {
        "serial": serial or "",
        "frida_ok": bool(ok),
        "access": access,
        "latency_ms": int((time.time() - t0) * 1000),
        "local_frida_version": __import__("frida").__version__,
    }
    with _fs_status_lock:
        _fs_status_cache[key] = (now, res)
    return res


def start_frida_server(serial: str | None = None, port: int = 27042) -> dict:
    """在已 root 的设备上启动 /data/local/tmp/frida-server 并校验版本与握手。"""
    import time
    import frida

    # 1. 先做环境预检（含尝试 adb root），非 root / 架构不适配直接拦截，不下载也不 push
    report = check_device_readiness(serial, try_adb_root=True)
    if not report["ready"]:
        fails = [f"{c['name']}：{c['detail']}" for c in report["checks"] if c["status"] == "fail"]
        msg = "环境预检未通过 — " + "；".join(fails)
        return {"ok": False, "precheck_blocked": True, "precheck": report, "message": msg}

    summary = report.get("summary", {})
    serial = serial or summary.get("serial_resolved") or None
    bin_path = "/data/local/tmp/frida-server"
    local_ver = getattr(frida, "__version__", "")
    srv_ver = summary.get("server_version") or ""
    abi = summary.get("abi") or ""

    deploy_msg = ""
    if not summary.get("server_installed"):
        deploy_msg = "设备原无 frida-server，已自动下载官方包部署"
    elif srv_ver != local_ver:
        deploy_msg = f"原设备版本({srv_ver or '未知'})与本机不一致，已自动替换为匹配版本"

    if deploy_msg:
        try:
            arch_name = _ABI_TO_FRIDA.get(abi)
            if not arch_name:
                return {"ok": False, "precheck": report, "message": f"暂不支持的设备 CPU 架构：{abi}，请手动下载对应 frida-server push"}
            local_bin = _ensure_local_frida_server(arch_name, local_ver)
            _run_adb(["push", str(local_bin), "/data/local/tmp/frida-server.new"], serial=serial, timeout=90)
            _run_su(serial, f"mv -f /data/local/tmp/frida-server.new {bin_path} && chmod 755 {bin_path}", timeout=15)
        except Exception as e:
            return {"ok": False, "precheck": report, "message": f"自动下载部署 frida-server 失败：{e}"}

    inner = (
        f"pkill frida-server 2>/dev/null; killall frida-server 2>/dev/null; sleep 0.5; "
        f"chmod 755 {bin_path}; "
        f"{bin_path} -D -l 0.0.0.0:{int(port)} >/data/local/tmp/frida.log 2>&1 </dev/null"
    )
    try:
        _run_su(serial, inner, timeout=12)
    except Exception as e:
        # 管道 fd 已内部重定向到文件与 /dev/null，即便 adb 会话偶发等待超时也继续检查握手
        pass

    for _ in range(8):
        time.sleep(0.6)
        if check_frida_server(serial):
            prefix = f"{deploy_msg}：" if deploy_msg else ""
            return {"ok": True, "message": f"{prefix}frida-server {local_ver} 已启动并通过握手", "version": local_ver, "deployed": bool(deploy_msg), "precheck": report}
    return {"ok": False, "precheck": report, "message": f"启动命令已执行但未通过 Frida 握手，请查看设备 /data/local/tmp/frida.log"}


def stop_frida_server(serial: str | None = None) -> dict:
    try:
        _run_su(serial, "pkill -x frida-server", timeout=5)
        return {"ok": True, "message": "已停止设备上的 frida-server"}
    except Exception as e:
        return {"ok": False, "message": f"停止失败：{e}"}


def list_devices() -> list[dict]:
    result = []
    seen = set()
    try:
        out = _text(_run_adb(["devices"], timeout=3))
        for line in out.splitlines()[1:]:
            parts = line.strip().split()
            if len(parts) >= 2 and parts[1] == "device" and parts[0] not in seen:
                seen.add(parts[0])
                result.append({"id": parts[0], "name": parts[0], "type": "usb", "frida_ok": False})
    except Exception:
        pass

    try:
        import frida
        for d in frida.get_device_manager().enumerate_devices():
            if not d.id or str(d.id).startswith("local"):
                continue
            if getattr(d, "type", None) not in ("usb", "remote", "local"):
                continue
            found = next((r for r in result if r["id"] == d.id), None)
            ok = check_frida_server(d.id)
            if found:
                found["frida_ok"] = ok
                found["name"] = d.name or found["name"]
            elif d.type == "usb" or str(d.id).startswith("127.0.0.1") or ":" in str(d.id):
                seen.add(d.id)
                result.append({
                    "id": d.id, "name": d.name or d.id,
                    "type": "usb" if d.type == "usb" else d.type, "frida_ok": ok,
                })
    except Exception:
        pass
    return result


def list_packages(serial: str | None = None) -> list[dict]:
    try:
        out = _text(_run_adb(["shell", "pm", "list", "packages", "-3"], serial=serial, timeout=10))
        pkgs = sorted({line.strip().replace("package:", "", 1) for line in out.splitlines() if line.strip().startswith("package:")})
        return [{"package": p, "pid": None} for p in pkgs if p]
    except Exception:
        return []


def list_processes(serial: str | None = None) -> list[dict]:
    out = None
    try:
        out = _text(_run_adb(["shell", "ps", "-A", "-o", "PID,NAME"], serial=serial, timeout=8))
    except Exception:
        try:
            out = _text(_run_adb(["shell", "ps"], serial=serial, timeout=8))
        except Exception:
            return []
    res = []
    for line in (out or "").splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and parts[0].isdigit():
            name = parts[1].strip()
            if name.upper() == "NAME":
                continue
            res.append({"pid": int(parts[0]), "name": name})
    return res


def check_env(serial: str | None = None, host: str | None = None) -> dict:
    adb_ok = False
    try:
        _run_adb(["version"], timeout=3)
        adb_ok = True
    except Exception:
        adb_ok = False

    devices = list_devices() if adb_ok else []
    frida_version = ""
    frida_ok = False
    try:
        import frida
        frida_version = getattr(frida, "__version__", "")
        if host:
            dev = frida.get_device_manager().add_remote_device(host)
            dev.enumerate_processes()
            frida_ok = True
        else:
            frida.get_device_manager().enumerate_devices()
            frida_ok = True
    except Exception:
        frida_ok = False

    abi = ""
    if serial or devices:
        try:
            abi = _text(_run_adb(["shell", "getprop", "ro.product.cpu.abi"], serial=serial, timeout=3)).strip()
        except Exception:
            abi = ""

    if devices and frida_ok:
        msg = f"环境就绪：检测到 {len(devices)} 台设备，Frida {frida_version} 可用"
    elif adb_ok and not devices:
        msg = "ADB 可用但未检测到已连接设备（可尝试演示模式）"
    else:
        msg = "未检测到 ADB 或环境异常，请检查 adb 与驱动"
    return {
        "adb": adb_ok,
        "device_count": len(devices),
        "frida_version": frida_version or "16.5.9",
        "abi": abi,
        "frida_ok": frida_ok,
        "message": msg,
    }
