"""Thread-safe last-good snapshot of one feed."""

from __future__ import annotations

import threading
from datetime import datetime


class Snapshot:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._value: dict | None = None
        self._last_success: datetime | None = None
        self.success_total = 0
        self.failure_total = 0
        self.last_success_ts = 0.0

    def set(self, value: dict, now: datetime) -> None:
        with self._lock:
            self._value = value
            self._last_success = now
            self.success_total += 1
            self.last_success_ts = now.timestamp()

    def fail(self, now: datetime) -> None:
        with self._lock:
            self.failure_total += 1

    def view(self, now: datetime) -> dict:
        with self._lock:
            if self._value is None or self._last_success is None:
                return {"available": False}
            return {
                "available": True,
                "updated": self._last_success.isoformat(),
                "age_s": int((now - self._last_success).total_seconds()),
                **self._value,
            }
