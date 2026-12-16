"""Entry point: python -m mtl."""

from __future__ import annotations

import logging
import os
import signal
import tempfile
import threading
from functools import partial
from pathlib import Path

import requests

from mtl.bixi import fetch_bixi
from mtl.buses import fetch_buses
from mtl.config import load_config
from mtl.events import fetch_events
from mtl.gtfs_static import fetch_shapes
from mtl.jobs import JobsFeed
from mtl.metro import fetch_metro
from mtl.poller import Poller
from mtl.server import State, make_server
from mtl.tech import TechFeed

logger = logging.getLogger("mtl")


def _no_key():
    raise RuntimeError("STM_API_KEY unset")


def build_pollers(cfg, state, tmp_dir: Path) -> list[Poller]:
    m = state.metrics
    key = cfg.stm_api_key
    hooks = {"on_success": m.success, "on_failure": m.failure}

    def session_fetch(fn, *args):
        s = requests.Session()  # one Session per poller
        return partial(fn, s, *args)

    if key:
        metro = session_fetch(fetch_metro, key)
        buses = session_fetch(fetch_buses, key)
    else:
        metro = buses = _no_key
    return [
        Poller("metro", metro, state.metro, 120, **hooks),
        Poller("buses", buses, state.buses, 30, **hooks),
        Poller("events", session_fetch(fetch_events), state.events, 3600, retry_s=300, **hooks),
        Poller("shapes", session_fetch(fetch_shapes, tmp_dir), state.shapes, 86400, retry_s=600, **hooks),
        Poller("bixi", session_fetch(fetch_bixi), state.bixi, 60, **hooks),
        Poller("tech", TechFeed(requests.Session()).fetch, state.tech, 21600, retry_s=900, **hooks),
        Poller("jobs", JobsFeed(requests.Session()).fetch, state.jobs, 21600, retry_s=900, **hooks),
    ]


def main() -> int:
    logging.basicConfig(level=logging.INFO)
    cfg = load_config(os.environ)
    logger.info("start %r", cfg)
    state = State()
    key = cfg.stm_api_key

    pollers = build_pollers(cfg, state, Path(tempfile.gettempdir()) / "mtl")
    if not key:
        logger.warning("STM_API_KEY unset")

    server = make_server(cfg, state)
    for p in pollers:
        p.start()

    def stop(signum, frame):
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    server.serve_forever()
    server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
