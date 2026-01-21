"""Minimal local web UI (stdlib-only) for the 5-agent Research Assistant.

Run:
  python web_server.py

Then open:
  http://127.0.0.1:8000
"""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from orchestrator import ResearchAssistantOrchestrator


WEB_DIR = Path(__file__).parent / "web"


class Handler(BaseHTTPRequestHandler):
    orchestrator = ResearchAssistantOrchestrator()

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: dict) -> None:
        self._send(status, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8"))

    def _serve_file(self, file_path: Path) -> None:
        if not file_path.exists() or not file_path.is_file():
            self._send(404, "text/plain; charset=utf-8", b"Not found")
            return

        ext = file_path.suffix.lower()
        content_type = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".svg": "image/svg+xml; charset=utf-8",
        }.get(ext, "application/octet-stream")

        self._send(200, content_type, file_path.read_bytes())

    def do_GET(self) -> None:  # noqa: N802 (stdlib naming)
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "":
            return self._serve_file(WEB_DIR / "index.html")

        # Static assets under /web/
        if path.startswith("/web/"):
            rel = path.removeprefix("/web/").lstrip("/")
            # Basic path traversal protection
            target = (WEB_DIR / rel).resolve()
            if not str(target).startswith(str(WEB_DIR.resolve())):
                return self._send(400, "text/plain; charset=utf-8", b"Bad request")
            return self._serve_file(target)

        if path == "/health":
            return self._send_json(200, {"ok": True})

        return self._send(404, "text/plain; charset=utf-8", b"Not found")

    def do_POST(self) -> None:  # noqa: N802 (stdlib naming)
        parsed = urlparse(self.path)
        if parsed.path != "/api/query":
            return self._send_json(404, {"error": "Not found"})

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            return self._send_json(400, {"error": "Invalid JSON body"})

        query = (data.get("query") or "").strip()
        user_id = (data.get("user_id") or "web").strip()
        include_flow = bool(data.get("include_flow", True))

        if not query:
            return self._send_json(400, {"error": "Query must be a non-empty string"})

        # Fresh orchestrator per request to avoid message_log accumulation
        orchestrator = ResearchAssistantOrchestrator()
        result = orchestrator.process_query(query, user_id=user_id, verbose=False)

        payload = {
            "query": result.get("query"),
            "answer": result.get("answer"),
            "metadata": result.get("metadata"),
            "gaps": result.get("gaps"),
            "sources": result.get("sources"),
        }
        if include_flow:
            payload["message_flow"] = result.get("message_flow")

        return self._send_json(200, payload)

    def log_message(self, fmt: str, *args) -> None:  # noqa: A003
        # Keep console clean; uncomment if you want request logs.
        # super().log_message(fmt, *args)
        return


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Web UI running on http://{host}:{port}")
    print("POST /api/query with JSON: { query: string }")
    server.serve_forever()


if __name__ == "__main__":
    run()


