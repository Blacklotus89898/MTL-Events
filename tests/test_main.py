import mtl.__main__ as m
from mtl.config import Config
from mtl.server import State


def test_each_poller_has_own_session_and_no_key_pollers_fail(monkeypatch, tmp_path):
    seen = []
    monkeypatch.setattr(m.requests, "Session", lambda: seen.append(object()) or seen[-1])
    pollers = m.build_pollers(Config("", "127.0.0.1", 0), State(), tmp_path)
    assert {p.feed: p._interval_s for p in pollers} == {
        "metro": 120, "buses": 30, "events": 3600, "shapes": 86400, "bixi": 60, "tech": 21600, "jobs": 21600}
    assert {p.feed: p._retry_s for p in pollers}["shapes"] == 600
    assert {p.feed: p._retry_s for p in pollers}["events"] == 300
    assert len(seen) == 5  # events, shapes, bixi, tech, jobs: one Session each, none shared
    for p in pollers:
        if p.feed in ("metro", "buses"):
            try:
                p._fetch()
            except RuntimeError:
                pass
            else:
                raise AssertionError("expected RuntimeError")


def test_sessions_distinct_with_key(monkeypatch, tmp_path):
    sessions = []
    monkeypatch.setattr(m.requests, "Session", lambda: sessions.append(object()) or sessions[-1])
    seen = []
    for name in ("fetch_metro", "fetch_buses"):
        monkeypatch.setattr(m, name, lambda s, k, _n=name: seen.append(s))
    monkeypatch.setattr(m, "fetch_events", lambda s: seen.append(s) or {})
    monkeypatch.setattr(m, "fetch_shapes", lambda s, d: seen.append(s) or {})
    monkeypatch.setattr(m, "fetch_bixi", lambda s: seen.append(s) or {})
    for feed in (m.TechFeed, m.JobsFeed):
        monkeypatch.setattr(feed, "fetch", lambda self: seen.append(self._s) or {})
    for p in m.build_pollers(Config("k", "127.0.0.1", 0), State(), tmp_path):
        p._fetch()
    assert len(seen) == 7 and len({id(x) for x in seen}) == 7
