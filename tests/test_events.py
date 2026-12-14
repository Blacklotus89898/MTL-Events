from datetime import date
from urllib.parse import parse_qs, urlparse

import pytest

from mtl.events import events_url, fetch_events, parse_events, window


def _rec(**kw):
    base = {
        "_id": 1, "titre": "T", "url_fiche": "https://montreal.ca/evenements/x",
        "date_debut": "2026-12-20", "date_fin": "2026-12-20", "type_evenement": "Jeux",
        "emplacement": "En salle", "cout": "Gratuit", "arrondissement": "Outremont",
        "titre_adresse": "nan", "lat": "45.5085", "long": "-73.5683",
    }
    base.update(kw)
    return base


def _payload(*recs):
    return {"success": True, "result": {"records": list(recs)}}


def test_events_url_is_fixed_sql():
    url = events_url(date(2026, 12, 13), date(2027, 1, 13))
    sql = parse_qs(urlparse(url).query)["sql"][0]
    assert sql == (
        'SELECT * FROM "6decf611-6f11-4f34-bb36-324d804c9bad" '
        "WHERE date_fin >= '2026-12-13' AND date_debut <= '2027-01-13' "
        "ORDER BY date_debut LIMIT 1000"
    )


def test_parse_nan_box_url():
    ev = parse_events(_payload(_rec(lat="0", long="0", url_fiche="http://evil.example")))["events"][0]
    assert ev["place"] == "En salle"
    assert ev["lat"] is None and ev["lon"] is None
    assert ev["url"] is None
    assert ev["start"] == "2026-12-20"
    assert ev["borough"] == "Outremont" and ev["cost"] == "Gratuit" and ev["type"] == "Jeux"
    ok = parse_events(_payload(_rec(titre_adresse="Salle X")))["events"][0]
    assert ok["url"] == "https://montreal.ca/evenements/x"
    assert ok["place"] == "Salle X"
    assert ok["lat"] == 45.5085 and ok["lon"] == -73.5683


@pytest.mark.parametrize("u", [
    "https://montreal.ca.evil.com/x", "https://evil.com@montreal.ca.evil.com/",
    "https://montreal.ca@evil.com/", "ftp://montreal.ca/x", "https://notmontreal.ca/x", "nan",
    "https://evil.com\\.montreal.ca/", "https://evil.com%5C.montreal.ca/",
    "https://montreal.ca/a b", "https://montreal.ca/\tx", " https://evil.com\t.montreal.ca/",
])
def test_bad_urls(u):
    assert parse_events(_payload(_rec(url_fiche=u)))["events"][0]["url"] is None


def test_subdomain_url_ok():
    u = "https://www.montreal.ca/x"
    assert parse_events(_payload(_rec(url_fiche=u)))["events"][0]["url"] == u


def test_skips_missing_title_or_start():
    out = parse_events(_payload(_rec(titre="nan"), _rec(date_debut=""), _rec(titre="ok")))
    assert [e["title"] for e in out["events"]] == ["ok"]


def test_sort_start_then_distance():
    out = parse_events(_payload(
        _rec(titre="none", lat="nan", long="nan"),
        _rec(titre="far", lat="45.48", long="-73.87"),
        _rec(titre="near"),
        _rec(titre="earlier", date_debut="2026-12-19"),
    ))
    assert [e["title"] for e in out["events"]] == ["earlier", "near", "far", "none"]


@pytest.mark.parametrize("bad", [{}, {"success": False}, {"success": True, "result": {}},
                                 {"success": True, "result": {"records": "x"}}])
def test_bad_payload(bad):
    with pytest.raises(ValueError):
        parse_events(bad)


def test_window():
    today = date(2026, 12, 13)
    ev = lambda s, e: {"title": "t", "start": s, "end": e}  # noqa: E731
    view = {"events": [
        ev("2026-12-13", "2026-12-13"), ev("2026-12-26", "2026-12-26"),
        ev("2026-12-27", "2026-12-27"), ev("2026-12-12", "2026-12-12"),
        ev("2026-12-10", "2026-12-14"), ev("2026-12-14", None),
    ]}
    snapshot = list(view["events"])
    out = window(view, today, 14)
    assert [e["start"] for e in out["events"]] == [
        "2026-12-13", "2026-12-26", "2026-12-10", "2026-12-14"]
    assert view["events"] == snapshot
    assert window({"available": False}, today, 14) == {"available": False}


def test_fetch_events():
    class R:
        def raise_for_status(self): pass
        def json(self): return _payload(_rec())

    class S:
        def get(self, url, timeout):
            self.url, self.timeout = url, timeout
            return R()

    s = S()
    out = fetch_events(s, today=date(2026, 12, 13))
    assert len(out["events"]) == 1 and s.timeout == 5
    assert "2027-01-13" in s.url
