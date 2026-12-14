"""Entry point: python -m mtl."""

from __future__ import annotations

import logging
import os
import signal
import tempfile
import threading
from pathlib import Path

import requests

from mtl.bixi import fetch_bixi
from mtl.buses import fetch_buses
from mtl.config import load_config
from mtl.events import fetch_events
from mtl.gtfs_static import fetch_shapes
from mtl.metro import fetch_metro
from mtl.poller import Poller
from mtl.server import State, make_server

logger = logging.getLogger("mtl")


def main() -> int:
    logging.basicConfig(level=logging.INFO)
    cfg = load_config(os.environ)
    logger.info("start %r", cfg)
    state = State()
    m = state.metrics
    key = cfg.stm_api_key
    hooks = {"on_success": m.success, "on_failure": m.failure}

    tmp_dir = Path(tempfile.gettempdir()) / "mtl"
    tmp_dir.mkdir(exist_ok=True)
    pollers = []
    if key:
        s = requests.Session()
        pollers.append(Poller("metro", lambda: fetch_metro(s, key), state.metro, 60, **hooks))
        s = requests.Session()
        pollers.append(Poller("buses", lambda: fetch_buses(s, key), state.buses, 30, **hooks))
    else:
        logger.warning("STM_API_KEY unset")
    s = requests.Session()
    pollers.append(Poller("events", lambda: fetch_events(s), state.events, 3600, **hooks))
    s = requests.Session()
    pollers.append(Poller("shapes", lambda: fetch_shapes(s, tmp_dir), state.shapes, 86400, **hooks))

    s = requests.Session()
    pollers.append(Poller("bixi", lambda: fetch_bixi(s), state.bixi, 60, **hooks))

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
