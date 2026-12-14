"""Background thread that refreshes a Snapshot from a fetch function."""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from datetime import datetime

import requests

from mtl.cache import Snapshot
from mtl.config import TZ

logger = logging.getLogger("mtl")


class Poller(threading.Thread):
    def __init__(
        self,
        name: str,
        fetch: Callable[[], dict],
        snapshot: Snapshot,
        interval_s: float,
        retry_s: float | None = None,
        clock: Callable[[], datetime] = lambda: datetime.now(TZ),
        sleep: Callable[[float], None] = time.sleep,
        on_success: Callable[[str], None] | None = None,
        on_failure: Callable[[str], None] | None = None,
    ) -> None:
        super().__init__(name=f"poller-{name}", daemon=True)
        self.feed = name
        self._fetch = fetch
        self._snapshot = snapshot
        self._interval_s = interval_s
        self._retry_s = interval_s if retry_s is None else retry_s
        self._clock = clock
        self._sleep = sleep
        self._on_success = on_success
        self._on_failure = on_failure

    def poll_once(self) -> bool:
        try:
            value = self._fetch()
            self._snapshot.set(value, self._clock())
            self._hook(self._on_success)
            return True
        except Exception as exc:  # never let the loop die
            try:
                self._snapshot.fail(self._clock())
            except Exception:
                pass
            # Log only the type and status: exception text may contain the API key.
            line = f"feed={self.feed} error={type(exc).__name__}"
            if isinstance(exc, requests.HTTPError) and exc.response is not None:
                line += f" status={exc.response.status_code}"
            logger.warning(line)
            self._hook(self._on_failure)
            return False

    def _hook(self, fn: Callable[[str], None] | None) -> None:
        if fn is None:
            return
        try:
            fn(self.feed)
        except Exception:
            pass

    def run(self) -> None:
        while True:
            ok = self.poll_once()
            self._sleep(self._interval_s if ok else self._retry_s)
