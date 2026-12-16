"""Prometheus text exposition for feed health and request counts."""

from __future__ import annotations

import threading
import time
from collections import Counter

FEEDS = ("metro", "buses", "events", "shapes", "bixi", "tech", "jobs")


class Metrics:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._ok: Counter[str] = Counter()
        self._bad: Counter[str] = Counter()
        self._last: dict[str, float] = {}
        self._req: Counter[str] = Counter()

    def success(self, feed: str) -> None:
        with self._lock:
            self._ok[feed] += 1
            self._last[feed] = time.time()

    def failure(self, feed: str) -> None:
        with self._lock:
            self._bad[feed] += 1

    def request(self, path: str) -> None:
        with self._lock:
            self._req[path] += 1

    def render(self, vehicles: int) -> str:
        with self._lock:
            out = ["# TYPE mtl_feed_success_total counter"]
            out += [f'mtl_feed_success_total{{feed="{f}"}} {self._ok[f]}' for f in FEEDS]
            out.append("# TYPE mtl_feed_failure_total counter")
            out += [f'mtl_feed_failure_total{{feed="{f}"}} {self._bad[f]}' for f in FEEDS]
            out.append("# TYPE mtl_feed_last_success_timestamp_seconds gauge")
            out += [
                f'mtl_feed_last_success_timestamp_seconds{{feed="{f}"}} {self._last.get(f, 0):.0f}'
                for f in FEEDS
            ]
            out += ["# TYPE mtl_vehicles gauge", f"mtl_vehicles {vehicles}"]
            out.append("# TYPE mtl_http_requests_total counter")
            out += [f'mtl_http_requests_total{{path="{p}"}} {n}' for p, n in sorted(self._req.items())]
        return "\n".join(out) + "\n"
