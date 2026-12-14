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
        clock: Callable[[], datetime] = lambda: datetime.now(TZ),
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        super().__init__(name=f"poller-{name}", daemon=True)
        self.feed = name
        self._fetch = fetch
        self._snapshot = snapshot
        self._interval_s = interval_s
        self._clock = clock
        self._sleep = sleep

    def poll_once(self) -> None:
        try:
            value = self._fetch()
            self._snapshot.set(value, self._clock())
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

    def run(self) -> None:
        while True:
            self.poll_once()
            self._sleep(self._interval_s)
