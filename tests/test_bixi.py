import pytest

from mtl.bixi import parse_bixi


def info(*stations):
    return {"data": {"stations": list(stations)}}


def st(i, **kw):
    d = {"station_id": i, "name": "S" + i, "lat": 45.51, "lon": -73.56, "capacity": 19}
    d.update(kw)
    return d


def stat(i, **kw):
    d = {"station_id": i, "num_bikes_available": 5, "num_ebikes_available": 1,
         "num_docks_available": 14, "is_installed": 1, "is_renting": 1}
    d.update(kw)
    return d


def test_join_and_sort():
    out = parse_bixi(info(st("3"), st("10")), {"data": {"stations": [stat("10"), stat("3", is_renting=0)]}})
    assert [s["id"] for s in out["stations"]] == ["10", "3"]
    s3 = out["stations"][1]
    assert s3 == {"id": "3", "name": "S3", "lat": 45.51, "lon": -73.56, "bikes": 5, "ebikes": 1,
                  "docks": 14, "capacity": 19, "renting": False}
    assert out["stations"][0]["renting"] is True


def test_skips_bad_items():
    bad_info = [
        "junk", None, {"station_id": "x"}, st("4", lat="n"), st("5", lat=10.0, lon=10.0),
        st("6"),  # no status
        st("7", name=None),
    ]
    status = {"data": {"stations": [stat("4"), stat("5"), stat("7"), "junk", {"station_id": "8"},
                                    stat("9", num_bikes_available="x")]}}
    out = parse_bixi(info(*bad_info, st("9"), st("8")), status)
    assert out["stations"] == []


def test_non_finite_and_huge_numbers_skipped():
    s = info(st("1", lat=float("inf")), st("2"), st("3"))
    t = {"data": {"stations": [stat("1"), stat("2", num_bikes_available=float("inf")),
                               stat("3", num_docks_available=float("nan"))]}}
    assert parse_bixi(s, t)["stations"] == []


def test_value_error():
    ok = {"data": {"stations": []}}
    for a, b in [({"data": {"stations": {}}}, ok), (ok, {"data": {}}), ({}, ok), (ok, [])]:
        with pytest.raises(ValueError):
            parse_bixi(a, b)
