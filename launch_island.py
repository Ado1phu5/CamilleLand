"""CamilleLand 智能一键启动器：已在运行则直接开网页，否则拉起服务并自动就绪后开页。"""
import os
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
HOST = "127.0.0.1"
PORT = int(os.environ.get("CAMILLE_PORT", "18765"))
URL = f"http://{HOST}:{PORT}"

# 清理代理，防止本地回环请求被全局代理拦截
for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):
    os.environ.pop(k, None)
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def is_up() -> bool:
    try:
        with OPENER.open(f"{URL}/api/health", timeout=10) as r:
            return r.status == 200
    except Exception:
        return False


def open_page() -> None:
    if os.environ.get("CAMILLE_NO_BROWSER") != "1":
        webbrowser.open(URL)


def main() -> int:
    if is_up():
        print("[OK] CamilleLand 已在运行，正在打开页面...")
        open_page()
        time.sleep(1.5)
        return 0

    print(f"[..] 正在启动 CamilleLand 服务（{URL}）...")
    cmd = [PY, "start_island.py", "--port", str(PORT), "--auto-frida-server"]
    startupinfo = None
    flags = 0
    if os.name == "nt":
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 7  # SW_SHOWMINIMIZED：服务窗口最小化到任务栏
        flags = subprocess.CREATE_NEW_CONSOLE

    subprocess.Popen(cmd, cwd=str(ROOT), startupinfo=startupinfo, creationflags=flags)

    deadline = time.time() + 90
    while time.time() < deadline:
        if is_up():
            print("[OK] 服务已就绪，正在打开浏览器...")
            open_page()
            time.sleep(1.5)
            print("提示：停止服务请直接关闭任务栏上的 CamilleLand 命令行窗口。")
            time.sleep(2)
            return 0
        time.sleep(1.0)

    print("[WARN] 服务启动超时，请查看任务栏上的服务窗口日志（首次自动构建前端可能需要 1-2 分钟）。")
    time.sleep(6)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
