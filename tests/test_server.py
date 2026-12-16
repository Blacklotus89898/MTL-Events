import json
import threading
import urllib.error
import urllib.request
from datetime import date, datetime

import pytest

from mtl.config import TZ, Config
from mtl.server import State, make_server

NOW = datetime(2026, 12, 13, 12, 0, tzinfo=TZ)


@pytest.fixture
def srv(tmp_path):
    state = State(clock=lambda: NOW)
    cfg = Config("sekret", "127.0.0.1", 0)
    (tmp_path / "map.html").write_text("<html>ok</html>", encoding="utf-8")
    server = make_server(cfg, state, static_dir=tmp_path)
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    yield base, state
    server.shutdown()
    server.server_close()


def get(base, path, headers=None, method="GET"):
    req = urllib.request.Request(base + path, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def test_health_and_unavailable(srv):
    base, _ = srv
    st, h, body = get(base, "/health")
    assert st == 200 and json.loads(body) == {"ok": True}
    assert h["Content-Type"] == "application/json; charset=utf-8"
    assert h["Cache-Control"] == "no-store"
    st, _, body = get(base, "/api/metro")
    assert st == 200 and json.loads(body) == {"available": False}


def test_method_and_unknown(srv):
    base, _ = srv
    assert get(base, "/health", method="POST")[0] == 405
    st, _, body = get(base, "/nope?x=secretq")
    assert st == 404 and "secretq" not in body.decode() and "nope" not in body.decode()
    assert get(base, "/static/../x")[0] == 404
    assert get(base, "/static/evil.js")[0] == 404
    assert get(base, "/static/map.js")[0] == 404  # allowed name, file missing


def test_map_and_static(srv):
    base, _ = srv
    st, h, body = get(base, "/map")
    assert st == 200 and body == b"<html>ok</html>"
    assert h["Content-Type"] == "text/html; charset=utf-8"


def test_query_validation(srv):
    base, _ = srv
    many = ",".join(str(i) for i in range(51))
    for q in ["/api/buses?routes=24,abc!", "/api/buses?routes=toolong", f"/api/buses?routes={many}",
              "/api/events?days=0", "/api/events?days=32", "/api/events?days=x", "/api/events?days=-1"]:
        st, _, body = get(base, q)
        assert st == 400, q
        assert json.loads(body)["error"] in ("bad routes", "bad days")
    assert json.loads(get(base, "/api/buses?routes=a!")[2]) == {"error": "bad routes"}
    assert json.loads(get(base, "/api/events?days=x")[2]) == {"error": "bad days"}
    assert get(base, "/api/buses?routes=")[0] == 200


def test_buses_filter_and_events_window(srv):
    base, state = srv
    state.buses.set({"vehicles": [{"route": "24"}, {"route": "55"}]}, NOW)
    st, _, body = get(base, "/api/buses?routes=24")
    assert [v["route"] for v in json.loads(body)["vehicles"]] == ["24"]
    assert len(json.loads(get(base, "/api/buses")[2])["vehicles"]) == 2
    ev = lambda d: {"title": d, "start": d, "end": d}
    state.events.set({"events": [ev("2026-12-14"), ev("2027-03-01")]}, NOW)
    out = json.loads(get(base, "/api/events?days=14")[2])
    assert len(out["events"]) == 1


def test_metrics_names(srv):
    base, state = srv
    state.buses.set({"vehicles": [{"route": "24"}]}, NOW)
    state.metrics.success("metro")
    state.metrics.failure("metro")
    get(base, "/health")
    get(base, "/zzz")
    st, h, body = get(base, "/metrics")
    text = body.decode()
    assert st == 200 and h["Content-Type"].startswith("text/plain")
    for name in ["mtl_feed_success_total", "mtl_feed_failure_total",
                 "mtl_feed_last_success_timestamp_seconds"]:
        assert f'{name}{{feed="metro"}}' in text
    assert "mtl_vehicles 1" in text
    assert 'mtl_http_requests_total{path="/health"} 1' in text
    assert 'mtl_http_requests_total{path="other"} 1' in text
    assert "zzz" not in text


def test_shapes_etag(srv):
    base, state = srv
    assert json.loads(get(base, "/api/shapes")[2]) == {"available": False}
    state.shapes.set({"type": "FeatureCollection", "features": []}, NOW)
    st, h, body = get(base, "/api/shapes")
    assert st == 200 and h["Cache-Control"] == "public, max-age=3600"
    etag = h["ETag"]
    assert etag.startswith('"') and etag.endswith('"')
    st, h2, body = get(base, "/api/shapes", {"If-None-Match": etag})
    assert st == 304 and body == b""


def test_no_key_in_any_response(srv):
    base, state = srv
    state.metro.set({"lines": []}, NOW)
    for p in ["/health", "/metrics", "/api/metro", "/api/events", "/api/buses", "/api/shapes",
              "/map", "/nope", "/api/buses?routes=!"]:
        st, h, body = get(base, p)
        assert "sekret" not in body.decode() + str(h)


def _raw(base, data):
    import socket

    host, port = base[len("http://"):].split(":")
    with socket.create_connection((host, int(port)), timeout=5) as s:
        s.sendall(data)
        buf = b""
        while chunk := s.recv(4096):
            buf += chunk
    return buf


def test_builtin_errors_are_fixed_json(srv):
    base, _ = srv
    for data, marker in [(b"FOO / HTTP/1.1\r\n\r\n", b"FOO"), (b"MARKERXYZ\x01garbage\r\n\r\n", b"MARKERXYZ")]:
        resp = _raw(base, data)
        head, _, body = resp.partition(b"\r\n\r\n")
        assert marker not in resp
        assert b"application/json; charset=utf-8" in head and b"no-store" in head
        assert b"Connection: close" in head
        assert "error" in json.loads(body)


def test_handler_timeout_set(srv):
    base, _ = srv
    assert get(base, "/health")[0] == 200
    import mtl.server as m
    import inspect
    assert "timeout = 10" in inspect.getsource(m.make_server)


def test_trailing_newline_params_rejected(srv):
    base, _ = srv
    assert get(base, "/api/events?days=5%0A")[0] == 400
    assert get(base, "/api/buses?routes=24%0A")[0] == 400


def test_map_csp(srv):
    base, _ = srv
    st, h, _ = get(base, "/map")
    assert st == 200 and h["Content-Type"] == "text/html; charset=utf-8"
    assert h["Content-Security-Policy"] == (
        "default-src 'self'; img-src 'self' data: blob: https://tiles.openfreemap.org; "
        "connect-src 'self' https://tiles.openfreemap.org; worker-src blob:; "
        "style-src 'self' 'unsafe-inline'"
    )
    assert get(base, "/static/../mtl/config.py")[0] == 404


def test_server_header_hides_python_version_and_static_cache(srv, tmp_path):
    base, _ = srv
    h = get(base, "/health")[1]
    assert h["Server"].strip() == "mtl"
    assert "Python" not in str(h)
    (tmp_path / "maplibre-gl.js").write_text("x", encoding="utf-8")
    (tmp_path / "map.js").write_text("y", encoding="utf-8")
    assert get(base, "/static/maplibre-gl.js")[1]["Cache-Control"] == "public, max-age=86400"
    assert get(base, "/static/map.js")[1]["Cache-Control"] == "no-cache"


def test_bixi_endpoint(srv):
    base, state = srv
    assert json.loads(get(base, "/api/bixi")[2]) == {"available": False}
    state.bixi.set({"stations": [{"id": "3"}]}, NOW)
    st, h, body = get(base, "/api/bixi")
    assert st == 200 and h["Cache-Control"] == "no-store"
    assert json.loads(body)["stations"] == [{"id": "3"}]
    assert 'mtl_http_requests_total{path="/api/bixi"} 2' in get(base, "/metrics")[2].decode()
    assert 'feed="bixi"' in get(base, "/metrics")[2].decode()


def test_events_page_csp_and_assets(srv, tmp_path):
    base, _ = srv
    assert get(base, "/events")[0] == 404  # allowed name, file missing
    (tmp_path / "events.html").write_text("<html>cal</html>", encoding="utf-8")
    (tmp_path / "events.js").write_text("x", encoding="utf-8")
    st, h, body = get(base, "/events")
    assert st == 200 and h["Content-Type"] == "text/html; charset=utf-8"
    assert h["Content-Security-Policy"] == "default-src 'self'"
    assert b"cal" in body
    st, h, _ = get(base, "/static/events.js")
    assert st == 200 and h["Cache-Control"] == "no-cache" and "Content-Security-Policy" not in h


def test_tech_api_page_and_csp(srv, tmp_path):
    base, state = srv
    assert json.loads(get(base, "/api/tech")[2]) == {"available": False}
    state.tech.set({"events": [{"title": "Démo"}], "sources": []}, NOW)
    assert json.loads(get(base, "/api/tech")[2])["events"] == [{"title": "Démo"}]
    assert get(base, "/tech")[0] == 404  # allowed name, file missing
    (tmp_path / "tech.html").write_text("<html>tech</html>", encoding="utf-8")
    st, h, _ = get(base, "/tech")
    assert st == 200 and h["Content-Security-Policy"] == "default-src 'self'"
    metrics = get(base, "/metrics")[2].decode()
    assert 'path="/api/tech"' in metrics and 'feed="tech"' in metrics


def test_jobs_api_filter_and_page(srv, tmp_path):
    base, state = srv
    assert json.loads(get(base, "/api/jobs")[2]) == {"available": False}
    jobs = [{"title": t, "role": r, "level": lv} for t, r, lv in
            [("a", "software", "entry-mid"), ("b", "software", "senior"), ("c", "other", "entry-mid")]]
    state.jobs.set({"jobs": jobs, "sources": []}, NOW)
    assert [j["title"] for j in json.loads(get(base, "/api/jobs")[2])["jobs"]] == ["a"]
    assert len(json.loads(get(base, "/api/jobs?all=1")[2])["jobs"]) == 3
    (tmp_path / "jobs.html").write_text("x", encoding="utf-8")
    st, h, _ = get(base, "/jobs")
    assert st == 200 and h["Content-Security-Policy"] == "default-src 'self'"
