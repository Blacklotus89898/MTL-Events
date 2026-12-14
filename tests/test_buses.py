from google.transit import gtfs_realtime_pb2

from mtl.buses import fetch_buses, filter_routes, in_montreal, parse_vehicles


def _feed(*specs) -> bytes:
    msg = gtfs_realtime_pb2.FeedMessage()
    msg.header.gtfs_realtime_version = "2.0"
    for s in specs:
        e = msg.entity.add()
        e.id = s.get("eid", "e")
        if s.get("no_vehicle"):
            continue
        v = e.vehicle
        if "route" in s:
            v.trip.route_id = s["route"]
        v.position.latitude = s.get("lat", 45.5)
        v.position.longitude = s.get("lon", -73.6)
        if "bearing" in s:
            v.position.bearing = s["bearing"]
        if "ts" in s:
            v.timestamp = s["ts"]
        if "vid" in s:
            v.vehicle.id = s["vid"]
    return msg.SerializeToString()


def test_parses_and_sorts():
    data = _feed(
        {"route": "80", "vid": "2", "bearing": 90, "ts": 1797222421},
        {"route": "24", "vid": "1"},
        {"route": "195", "vid": "3"},
    )
    out = parse_vehicles(data)["vehicles"]
    assert [v["route"] for v in out] == ["24", "80", "195"]
    by = {v["route"]: v for v in out}
    assert by["80"]["bearing"] == 90 and by["80"]["ts"] == 1797222421
    assert by["24"]["bearing"] is None and by["24"]["ts"] is None
    assert by["80"]["id"] == "2"
    assert isinstance(by["80"]["lat"], float)


def test_id_falls_back_to_entity_id():
    out = parse_vehicles(_feed({"route": "24", "eid": "ent9"}))["vehicles"]
    assert out[0]["id"] == "ent9"


def test_skips_bad_entities():
    data = _feed(
        {"no_vehicle": True},
        {"vid": "x"},  # no route_id
        {"route": "24", "lat": 0.0, "lon": 0.0},
        {"route": "24", "vid": "ok"},
    )
    out = parse_vehicles(data)["vehicles"]
    assert [v["id"] for v in out] == ["ok"]


def test_in_montreal_bounds_inclusive():
    assert in_montreal(45.3, -74.1) and in_montreal(45.8, -73.3)
    assert not in_montreal(45.29, -73.6) and not in_montreal(45.5, -73.29)


def test_filter_routes():
    view = {
        "available": True,
        "updated": 5,
        "vehicles": [{"route": "24"}, {"route": "80"}],
    }
    got = filter_routes(view, {"24"})
    assert got["vehicles"] == [{"route": "24"}]
    assert got["available"] is True and got["updated"] == 5
    assert len(view["vehicles"]) == 2
    assert len(filter_routes(view, set())["vehicles"]) == 2
    unavailable = {"available": False}
    assert filter_routes(unavailable, {"24"}) == {"available": False}


def test_fetch_buses_uses_header_key():
    class Resp:
        content = _feed({"route": "24", "vid": "1"})

        def raise_for_status(self):
            pass

    class Sess:
        def get(self, url, **kw):
            self.url, self.kw = url, kw
            return Resp()

    s = Sess()
    out = fetch_buses(s, "K")
    assert s.kw["headers"] == {"apiKey": "K"} and s.kw["timeout"] == 5
    assert s.kw["allow_redirects"] is False
    assert "K" not in s.url
    assert len(out["vehicles"]) == 1


def test_non_ascii_digit_route_does_not_raise():
    data = _feed({"route": "\u00b2", "vid": "a"}, {"route": "24", "vid": "b"})
    out = parse_vehicles(data)["vehicles"]
    assert [v["route"] for v in out] == ["24", "\u00b2"]
