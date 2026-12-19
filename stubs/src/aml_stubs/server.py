"""Local server for the stubs and the case system web app.

    uv run aml-stubs --port 8100

Serves /case-system, /core-banking, /customer-kyc and /screening, and the built web app (stubs/case-system/web/dist)
at /. Binds to localhost only. For local use; the sandbox runs the same handlers in Lambda behind API Gateway.
"""

import argparse
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlsplit

from aml_stubs.app import PREFIXES, Bank, make_bank
from aml_stubs.http import Request

WEB = Path(__file__).resolve().parents[2] / "case-system" / "web" / "dist"


def handler_for(bank: Bank) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body: Any, ctype: str = "application/json") -> None:
            data = body if isinstance(body, bytes) else (b"" if body is None else json.dumps(body).encode())
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Access-Control-Allow-Origin", "http://localhost:5173")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-On-Behalf-Of")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, OPTIONS")
            self.end_headers()
            self.wfile.write(data)

        def do_OPTIONS(self) -> None:  # noqa: N802
            self._send(204, None)

        def _api(self, method: str) -> None:
            url = urlsplit(self.path)
            if url.path.lstrip("/").split("/", 1)[0] not in PREFIXES:
                return self._static(url.path)
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length)) if length else None
            req = Request(method, url.path, dict(parse_qsl(url.query)), dict(self.headers.items()), body)
            res = bank(req)
            self._send(res.status, res.body)

        def _static(self, path: str) -> None:
            target = (WEB / path.lstrip("/")).resolve()
            if not str(target).startswith(str(WEB.resolve())) or not target.is_file():
                target = WEB / "index.html"
            if not target.exists():
                return self._send(404, {"error": "web app not built: cd stubs/case-system/web && npm run build"})
            self._send(200, target.read_bytes(), mimetypes.guess_type(target.name)[0] or "application/octet-stream")

        def do_GET(self) -> None:  # noqa: N802
            self._api("GET")

        def do_POST(self) -> None:  # noqa: N802
            self._api("POST")

        def do_PUT(self) -> None:  # noqa: N802
            self._api("PUT")

    return Handler


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=8100)
    a = p.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", a.port), handler_for(make_bank()))
    print(f"stubs on http://127.0.0.1:{a.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
