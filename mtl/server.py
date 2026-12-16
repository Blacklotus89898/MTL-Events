"""Stdlib HTTP server exposing the cached feeds."""

from __future__ import annotations

import hashlib
import json
import logging
import re
import threading
from collections.abc import Callable
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from mtl.buses import filter_routes
from mtl.cache import Snapshot
from mtl.config import TZ, Config
from mtl.events import window
from mtl.jobs import default_view
from mtl.metrics import Metrics

logger = logging.getLogger("mtl")

STATIC_DIR = Path(__file__).parent / "static"
STATIC_TYPES = {
    "map.html": "text/html; charset=utf-8",
    "map.js": "text/javascript; charset=utf-8",
    "map.css": "text/css; charset=utf-8",
    "maplibre-gl.js": "text/javascript; charset=utf-8",
    "maplibre-gl.css": "text/css; charset=utf-8",
    "events.html": "text/html; charset=utf-8",
    "events.js": "text/javascript; charset=utf-8",
    "events.css": "text/css; charset=utf-8",
    "tech.html": "text/html; charset=utf-8",
    "jobs.html": "text/html; charset=utf-8",
    "board.js": "text/javascript; charset=utf-8",
    "board.css": "text/css; charset=utf-8",
}
KNOWN_PATHS = {"/health", "/metrics", "/api/metro", "/api/events", "/api/buses", "/api/shapes", "/api/bixi", "/api/tech", "/api/jobs",
               "/map", "/events", "/tech", "/jobs"}
ROUTE_RE = re.compile(r"[0-9A-Za-z]{1,5}")
DAYS_RE = re.compile(r"[0-9]{1,2}")
MAX_ROUTES = 50
CSP = (
    "default-src 'self'; img-src 'self' data: blob: https://tiles.openfreemap.org; "
    "connect-src 'self' https://tiles.openfreemap.org; worker-src blob:; "
    "style-src 'self' 'unsafe-inline'"
)
PAGE_CSP = "default-src 'self'"


class State:
    def __init__(self, clock: Callable[[], datetime] = lambda: datetime.now(TZ)) -> None:
        self.clock = clock
        self.metro = Snapshot()
        self.buses = Snapshot()
        self.events = Snapshot()
        self.shapes = Snapshot()
        self.bixi = Snapshot()
        self.tech = Snapshot()
        self.jobs = Snapshot()
        self.metrics = Metrics()
        self._shapes_lock = threading.Lock()
        self._shapes_cache: tuple[str, bytes, str] | None = None

    def shapes_body(self) -> tuple[bytes, str] | None:
        """Serialized shapes + ETag, computed once per snapshot `updated` value."""
        view = self.shapes.view(self.clock())
        if not view.get("available"):
            return None
        with self._shapes_lock:
            if self._shapes_cache is None or self._shapes_cache[0] != view["updated"]:
                stable = {k: v for k, v in view.items() if k != "age_s"}
                body = json.dumps(stable, ensure_ascii=False).encode("utf-8")
                etag = '"' + hashlib.sha256(body).hexdigest()[:16] + '"'
                self._shapes_cache = (view["updated"], body, etag)
            return self._shapes_cache[1], self._shapes_cache[2]


def make_server(cfg: Config, state: State, static_dir: Path | None = None) -> ThreadingHTTPServer:
    sdir = static_dir if static_dir is not None else STATIC_DIR

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        server_version = "mtl"
        sys_version = ""
        timeout = 10  # idle keep-alive clients must not hold threads forever

        def send_error(self, code, message=None, explain=None):
            # Fixed bodies only: never echo client-supplied request text.
            words = {400: "bad request", 414: "uri too long", 431: "headers too large", 501: "not implemented"}
            body = json.dumps({"error": words.get(code, "bad request")}).encode()
            self.send_response(code, "Error")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            if self.command != "HEAD":
                self.wfile.write(body)

        def log_message(self, format, *args):  # access log off
            pass

        def _send(self, status: int, body: bytes, ctype: str, extra: dict | None = None) -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, status: int, obj: dict) -> None:
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self._send(status, body, "application/json; charset=utf-8", {"Cache-Control": "no-store"})

        def _method_not_allowed(self) -> None:
            self._send(
                405,
                json.dumps({"error": "method not allowed"}).encode(),
                "application/json; charset=utf-8",
                {"Allow": "GET", "Cache-Control": "no-store"},
            )

        do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _method_not_allowed

        def do_GET(self) -> None:
            try:
                self._route()
            except Exception as exc:
                logger.error("handler error=%s", type(exc).__name__)
                try:
                    self._json(500, {"error": "internal"})
                except Exception:
                    pass

        def _route(self) -> None:
            parts = urlsplit(self.path)
            path = parts.path
            state.metrics.request(path if path in KNOWN_PATHS else "other")
            now = state.clock()
            if path == "/health":
                self._json(200, {"ok": True})
            elif path == "/metrics":
                vehicles = len(state.buses.view(now).get("vehicles") or [])
                body = state.metrics.render(vehicles).encode()
                self._send(200, body, "text/plain; version=0.0.4; charset=utf-8", {"Cache-Control": "no-store"})
            elif path == "/api/metro":
                self._json(200, state.metro.view(now))
            elif path == "/api/events":
                q = parse_qs(parts.query)
                raw = q.get("days", ["14"])[0]
                if not DAYS_RE.fullmatch(raw) or not 1 <= int(raw) <= 31:
                    return self._json(400, {"error": "bad days"})
                self._json(200, window(state.events.view(now), now.date(), int(raw)))
            elif path == "/api/buses":
                q = parse_qs(parts.query)
                raw = q.get("routes", [""])[0]
                items = [r for r in raw.split(",")] if raw else []
                if len(items) > MAX_ROUTES or not all(ROUTE_RE.fullmatch(r) for r in items):
                    return self._json(400, {"error": "bad routes"})
                self._json(200, filter_routes(state.buses.view(now), set(items)))
            elif path == "/api/bixi":
                self._json(200, state.bixi.view(now))
            elif path == "/api/tech":
                self._json(200, state.tech.view(now))
            elif path == "/api/jobs":
                view = state.jobs.view(now)
                self._json(200, view if parse_qs(parts.query).get("all") == ["1"] else default_view(view))
            elif path == "/api/shapes":
                got = state.shapes_body()
                if got is None:
                    return self._json(200, {"available": False})
                body, etag = got
                cc = {"ETag": etag, "Cache-Control": "public, max-age=3600"}
                if self.headers.get("If-None-Match") == etag:
                    self.send_response(304)
                    for k, v in cc.items():
                        self.send_header(k, v)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                else:
                    self._send(200, body, "application/json; charset=utf-8", cc)
            elif path == "/map":
                self._static("map.html")
            elif path == "/events":
                self._static("events.html")
            elif path == "/tech":
                self._static("tech.html")
            elif path == "/jobs":
                self._static("jobs.html")
            elif path.startswith("/static/"):
                self._static(path[len("/static/"):])
            else:
                self._json(404, {"error": "not found"})

        def _static(self, name: str) -> None:
            ctype = STATIC_TYPES.get(name)
            if ctype is None:
                return self._json(404, {"error": "not found"})
            try:
                body = (sdir / name).read_bytes()
            except OSError:
                return self._json(404, {"error": "not found"})
            extra = {"Cache-Control": "public, max-age=86400" if name.startswith("maplibre-gl.") else "no-cache"}
            if name == "map.html":
                extra["Content-Security-Policy"] = CSP
            elif name.endswith(".html"):
                extra["Content-Security-Policy"] = PAGE_CSP
            self._send(200, body, ctype, extra)

    server = ThreadingHTTPServer((cfg.addr, cfg.port), Handler)
    server.daemon_threads = True
    return server
