"""CamilleLand 一键启动入口（自动检测前端构建、后端 API 与静态托管）。

用法: python start_island.py [--host 127.0.0.1] [--port 18765] [--open]
"""
import argparse
import os
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def ensure_frontend_built() -> None:
    """若 web/dist 未构建且本机存在 npm，则自动安装依赖并构建前端。"""
    dist_index = ROOT / "web" / "dist" / "index.html"
    if dist_index.is_file():
        return
    web_dir = ROOT / "web"
    if not (web_dir / "package.json").is_file():
        return
    npm = shutil.which("npm")
    if not npm:
        print("[WARN] 未检测到 npm，前端未构建：将仅提供后端 API（安装 Node.js 后可执行 cd web && npm install && npm run build）", flush=True)
        return

    env = dict(os.environ)
    for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):
        env.pop(k, None)
    env["npm_config_registry"] = os.environ.get("CAMILLE_NPM_REGISTRY", "https://registry.npmmirror.com")

    print("[..] 首次运行未检测到 web/dist，正在自动构建前端（npm install + npm run build）...", flush=True)
    try:
        subprocess.run([npm, "install", "--no-audit", "--no-fund"], cwd=str(web_dir), env=env, check=True, timeout=300)
        subprocess.run([npm, "run", "build"], cwd=str(web_dir), env=env, check=True, timeout=180)
        print("[OK] 前端构建完成", flush=True)
    except Exception as e:
        print(f"[WARN] 自动构建前端失败：{e}\n可手动执行：cd web && npm install && npm run build", flush=True)


def main() -> None:
    import uvicorn

    parser = argparse.ArgumentParser(description="CamilleLand 可视化隐私合规检测中岛工作台")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址（默认 127.0.0.1）")
    parser.add_argument("--port", type=int, default=int(os.environ.get("CAMILLE_PORT", "18765")), help="监听端口（默认 18765）")
    parser.add_argument("--open", action="store_true", help="启动后自动用默认浏览器打开页面")
    parser.add_argument("--auto-frida-server", action="store_true", help="启动后后台自动检测并拉起已连接设备的 frida-server")
    parser.add_argument("--build-web", action="store_true", help="强制重新构建前端后再启动")
    args = parser.parse_args()

    if args.build_web:
        dist_index = ROOT / "web" / "dist" / "index.html"
        if dist_index.is_file():
            dist_index.unlink()
    ensure_frontend_built()

    def _bootstrap_frida_server():
        try:
            from island.core.device import list_devices, start_frida_server
            for d in list_devices():
                if not d.get("frida_ok"):
                    res = start_frida_server(d["id"])
                    print(f"[CamilleLand] auto frida-server on {d['id']}: {res.get('message')}", flush=True)
        except Exception as e:
            print(f"[CamilleLand] auto frida-server skip: {e}", flush=True)

    if args.auto_frida_server:
        threading.Timer(3.0, _bootstrap_frida_server).start()
    if args.open:
        url = f"http://{args.host}:{args.port}"
        threading.Timer(2.5, lambda: webbrowser.open(url)).start()
    uvicorn.run("island.server.app:app", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
