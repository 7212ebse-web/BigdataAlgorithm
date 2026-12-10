"""site01 미리보기 서버: uv run python main.py → http://localhost:8080"""

import functools
import http.server
from pathlib import Path

PORT = 8080


def main() -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(Path(__file__).parent))
    with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler) as server:
        print(f"Local AI Lab: http://localhost:{PORT}  (Ctrl+C로 종료)")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
