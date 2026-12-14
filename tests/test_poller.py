import logging
from datetime import datetime
from unittest.mock import Mock

import requests

from mtl.cache import Snapshot
from mtl.config import TZ
from mtl.poller import Poller


def _now():
    return datetime(2026, 12, 13, 12, 0, tzinfo=TZ)


def test_poller_failure_log_has_no_key(caplog):
    def fetch():
        resp = requests.Response()
        resp.status_code = 401
        raise requests.HTTPError("401 for url https://x?apiKey=sekret", response=resp)

    snap = Snapshot()
    p = Poller("buses", fetch, snap, 1, clock=_now, sleep=lambda s: None)
    with caplog.at_level(logging.DEBUG, logger="mtl"):
        p.poll_once()
    assert "feed=buses error=HTTPError status=401" in caplog.text
    assert "sekret" not in caplog.text
    assert snap.failure_total == 1


def test_poller_sleeps_retry_after_failure_and_interval_after_success():
    import pytest

    class Stop(Exception):
        pass

    sleeps, results = [], iter([False, True])

    def fetch():
        if not next(results):
            raise ValueError("x")
        return {}

    def sleep(s):
        sleeps.append(s)
        if len(sleeps) == 2:
            raise Stop

    p = Poller("f", fetch, Snapshot(), 100, retry_s=7, clock=_now, sleep=sleep)
    with pytest.raises(Stop):
        p.run()
    assert sleeps == [7, 100]
    assert Poller("f", fetch, Snapshot(), 9)._retry_s == 9


def test_poller_success_sets_snapshot():
    snap = Snapshot()
    Poller("m", lambda: {"a": 2}, snap, 1, clock=_now).poll_once()
    assert snap.view(_now())["a"] == 2


def test_poller_hooks_called_with_feed_name():
    ok, bad = [], []

    def boom():
        raise ValueError("x")

    Poller("m", lambda: {}, Snapshot(), 1, clock=_now, on_success=ok.append, on_failure=bad.append).poll_once()
    Poller("b", boom, Snapshot(), 1, clock=_now, on_success=ok.append, on_failure=bad.append).poll_once()
    assert ok == ["m"] and bad == ["b"]
