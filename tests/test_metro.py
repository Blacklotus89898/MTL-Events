import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from mtl.metro import fetch_metro, parse_metro

NOW = 1_797_000_000


def _txt(en=None, fr=None):
    out = []
    if fr is not None:
        out.append({"language": "fr", "text": fr})
    if en is not None:
        out.append({"language": "en", "text": en})
    return out


def _alert(route="1", en=None, fr=None, start=NOW - 100, end=None, extra=()):
    ents = [{"route_short_name": route}, *extra]
    return {
        "active_periods": {"start": start, "end": end},
        "informed_entities": ents,
        "header_texts": [],
        "description_texts": _txt(en, fr),
    }


def _lines(res):
    return {x["id"]: x for x in res["lines"]}


def test_normal_and_unknown():
    res = parse_metro({"alerts": [_alert("1", fr="Service normal du métro")]}, NOW)
    assert [x["id"] for x in res["lines"]] == ["1", "2", "4", "5"]
    l = _lines(res)
    assert l["1"]["status"] == "normal" and l["1"]["message"] is None
    assert l["1"]["name"] == "Green" and l["1"]["color"] == "#00A650"
    assert l["5"]["status"] == "unknown" and l["5"]["message"] is None


def test_disruption_newest_wins_and_html_stripped():
    old = _alert("2", en="Old thing", start=NOW - 500)
    new = _alert(
        "2", en="<p>Service interrompu&nbsp;entre <a href=x>Lionel-Groulx</a></p>", start=NOW - 50
    )
    res = parse_metro({"alerts": [new, old]}, NOW)
    l = _lines(res)["2"]
    assert l["status"] == "disrupted"
    assert l["message"] == "Service interrompu entre Lionel-Groulx"


def test_return_to_normal_is_still_disrupted():
    res = parse_metro({"alerts": [_alert("4", en="Service will return to normal around 7 pm")]}, NOW)
    assert _lines(res)["4"]["status"] == "disrupted"


def test_skips_stop_code_future_and_expired():
    alerts = [
        _alert("1", en="a", extra=[{"stop_code": "51860"}]),
        _alert("2", en="b", start=NOW + 10),
        _alert("4", en="c", start=NOW - 100, end=NOW),
    ]
    res = parse_metro({"alerts": alerts}, NOW)
    assert all(x["status"] == "unknown" for x in res["lines"])


def test_malformed_items_skipped():
    alerts = [None, {"informed_entities": "x"}, {"active_periods": {"start": "abc"}}]
    res = parse_metro({"alerts": alerts}, NOW)
    assert all(x["status"] == "unknown" for x in res["lines"])


def test_not_a_list_raises():
    with pytest.raises(ValueError):
        parse_metro({"alerts": {}}, NOW)


def test_fixture_parses():
    data = json.loads((Path(__file__).parent / "fixtures" / "etatservice.json").read_text("utf-8"))
    l = _lines(parse_metro(data, NOW))
    assert l["1"]["status"] == "normal"
    assert l["2"]["status"] == "disrupted" and "Lionel-Groulx" in l["2"]["message"]
    assert l["4"]["status"] == "unknown"


def test_fetch_metro_sends_key_in_header_only():
    session = Mock()
    resp = Mock()
    resp.json.return_value = {"alerts": []}
    session.get.return_value = resp
    res = fetch_metro(session, "SECRET")
    args, kwargs = session.get.call_args
    assert "SECRET" not in args[0]
    assert kwargs["headers"] == {"accept": "application/json", "apiKey": "SECRET"}
    assert kwargs["timeout"] == 5
    assert kwargs["allow_redirects"] is False
    resp.raise_for_status.assert_called_once()
    assert len(res["lines"]) == 4
