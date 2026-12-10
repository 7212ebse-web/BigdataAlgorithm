"""SPA 테트리스 로컬 서버.

실행: uv run tetris --host 127.0.0.1 --port 8000
static/index.html 한 파일에 HTML·CSS·JS가 모두 들어 있는 SPA를 서빙한다.
"""

from __future__ import annotations

import argparse
import functools
import http.server
from pathlib import Path

STATIC_DIR = Path(__file__).parent / "static"


class SPAHandler(http.server.SimpleHTTPRequestHandler):
    """모든 경로를 index.html로 돌려주는 SPA용 핸들러."""

    def do_GET(self) -> None:  # noqa: N802
        target = STATIC_DIR / self.path.lstrip("/").split("?")[0]
        if self.path in ("", "/") or not target.is_file():
            self.path = "/index.html"
        super().do_GET()

    def log_message(self, fmt: str, *args) -> None:
        print(f"[tetris] {self.address_string()} - {fmt % args}")


def make_server(host: str = "127.0.0.1", port: int = 8000) -> http.server.ThreadingHTTPServer:
    handler = functools.partial(SPAHandler, directory=str(STATIC_DIR))
    return http.server.ThreadingHTTPServer((host, port), handler)


def main() -> None:
    parser = argparse.ArgumentParser(description="SPA 웹 테트리스 서버")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = make_server(args.host, args.port)
    print(f"Tetris SPA: http://{args.host}:{args.port}  (Ctrl+C로 종료)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n서버 종료")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
