from datetime import datetime, timedelta

from mtl.cache import Snapshot
from mtl.config import TZ


def test_snapshot_before_and_after_failure():
    s = Snapshot()
    t0 = datetime(2026, 12, 13, 12, 0, tzinfo=TZ)
    assert s.view(t0) == {"available": False}
    s.set({"x": 1}, t0)
    s.fail(t0 + timedelta(seconds=60))
    v = s.view(t0 + timedelta(seconds=90))
    assert v["available"] is True
    assert v["x"] == 1
    assert v["age_s"] == 90
    assert v["updated"] == t0.isoformat()
    assert s.failure_total == 1
    assert s.success_total == 1
    assert s.last_success_ts == t0.timestamp()
