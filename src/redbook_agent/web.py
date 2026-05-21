from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .agents import RedBookAgentSystem
from .config import ROOT_DIR, get_config
from .llm import LLMClient, LLMError


PUBLIC_DIR = ROOT_DIR / "web"


class RedBookHandler(BaseHTTPRequestHandler):
    server_version = "RedBookAgent/1.0"

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/":
            self._send_file(PUBLIC_DIR / "index.html", "text/html; charset=utf-8")
            return
        if path == "/app.css":
            self._send_file(PUBLIC_DIR / "app.css", "text/css; charset=utf-8")
            return
        if path == "/app.js":
            self._send_file(PUBLIC_DIR / "app.js", "application/javascript; charset=utf-8")
            return
        self.send_error(404, "Not found")

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/generate":
            self.send_error(404, "Not found")
            return

        try:
            payload = self._read_json()
            book_name = str(payload.get("book_name", "")).strip()
            if not book_name:
                self._send_json({"error": "请输入书名。"}, status=400)
                return

            config = get_config()
            llm = LLMClient(api_key=str(config["api_key"]), model=str(config["model"]))
            result = RedBookAgentSystem(llm).run(book_name)
            self._send_json({"research": result.research, "script": result.script})
        except LLMError as exc:
            self._send_json({"error": str(exc)}, status=502)
        except json.JSONDecodeError:
            self._send_json({"error": "请求格式错误。"}, status=400)
        except Exception as exc:
            self._send_json({"error": f"服务异常：{exc}"}, status=500)

    def _read_json(self) -> dict[str, object]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def _send_file(self, path: Path, content_type: str) -> None:
        if not path.exists():
            self.send_error(404, "Not found")
            return
        content = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, payload: dict[str, object], status: int = 200) -> None:
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format: str, *args: object) -> None:
        return


def run() -> None:
    config = get_config()
    host = str(config["host"])
    port = int(config["port"])
    server = ThreadingHTTPServer((host, port), RedBookHandler)
    print(f"RedBook Agent running at http://{host}:{port}")
    server.serve_forever()
