"""支持 python -m island 启动服务。"""

import argparse

import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(description="Camille Island Server")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址")
    parser.add_argument("--port", type=int, default=18765, help="监听端口")
    args = parser.parse_args()
    uvicorn.run("island.server.app:app", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
