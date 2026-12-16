import json
from datetime import date

import requests

from mtl.tech import DEV_EVENTS, TechFeed, confs_items, dev_events, discover_items, luma_items, meetup_items, merge

TODAY = date(2026, 12, 16)


def ics(*events, name="Group"):
    body = "".join("BEGIN:VEVENT\r\n" + "\r\n".join(e) + "\r\nEND:VEVENT\r\n" for e in events)
    return f"BEGIN:VCALENDAR\r\nX-WR-CALNAME:{name}\r\n{body}END:VCALENDAR\r\n"


def ld(name, start, city="Montreal", url="https://dev.events/conferences/x-1"):
    return '<script type="application/ld+json">' + json.dumps(
        {"name": name, "startDate": start, "url": url, "location": {"address": {"addressLocality": city}}}) + "</script>"


def test_luma_regions():
    def region(*extra, local=False):
        got = luma_items(ics(("SUMMARY:x", "DTSTART:20270120T230000Z", *extra)), "L", local)
        return got[0]["regions"] if got else None
    assert region("GEO:45.50;-73.57") == ["montreal"]
    assert region("GEO:43.65;-79.38") is None  # Toronto event of a global organizer
    assert region("LOCATION:https://luma.com/join/x") == ["remote"]
    assert region("LOCATION:3 Place Ville Marie\\, Montréal") == ["montreal"]
    assert region() is None
    assert region(local=True) == ["montreal"]
    assert region("GEO:45.50;-73.57", "STATUS:CANCELLED") is None


def test_luma_link_from_description():
    e = luma_items(ics(("SUMMARY:x", "DTSTART:20270120T230000Z",
                        "DESCRIPTION:Info at: https://luma.com/abc-1\\n\\nAddress")), "L", True)[0]
    assert e["url"] == "https://luma.com/abc-1"


def test_discover_page():
    data = {"props": [{"event": {"name": "Pitch", "start_at": "2027-01-27T00:00:00.000Z", "url": "pitch",
                                 "location_type": "offline"}}]}
    html = f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(data)}</script>'
    e = discover_items(html)[0]
    assert (e["start"], e["time"], e["url"], e["regions"]) == ("2027-01-26", "19:00", "https://luma.com/pitch", ["montreal"])


def test_dev_events_keeps_date_and_only_montreal():
    got = dev_events(ld("A", "2026-12-17T00:00:00.000+00:00") + ld("B", "2026-12-17T00:00:00.000+00:00", "Turin"))
    assert [(e["title"], e["start"], e["approx"]) for e in got] == [("A", "2026-12-17", True)]


def test_confs_regions_and_cfp():
    base = {"name": "C", "url": "https://c.example", "startDate": "2027-02-24", "endDate": "2027-02-26"}
    def r(**k):
        return confs_items([{**base, **k}], "general")[0]
    assert r(city="Montreal", country="Canada")["regions"] == ["montreal"]
    assert r(city="Berlin", online=True)["regions"] == ["elsewhere", "remote"]
    assert r(online=True)["regions"] == ["remote"]
    assert r(city="Berlin", cfpUrl="https://c.example/cfp", cfpEndDate="2026-12-31")["cfp_end"] == "2026-12-31"
    assert r(city="Berlin", cfpUrl="javascript:x", cfpEndDate="2026-12-31")["cfp_end"] is None
    assert confs_items([{"name": "no date"}, "junk"], "general") == []


def test_merge_dedupes_and_drops_past():
    exact = meetup_items(ics(("SUMMARY:🎊 JS-MONTREAL 🎊", "DTSTART;TZID=America/Toronto:20270112T190000",
                              "URL:https://www.meetup.com/js-montreal/events/9/")))
    late = dev_events(ld(" JS-MONTREAL ", "2027-01-13T00:00:00.000+00:00"))
    past = confs_items([{"name": "Old", "startDate": "2026-12-01", "city": "Paris"}], "general")
    running = confs_items([{"name": "Now", "startDate": "2026-12-15", "endDate": "2026-12-17", "city": "Paris"}], "general")
    out = merge(late + past + running + running + exact, TODAY)
    assert [(e["title"], e["start"]) for e in out] == [("Now", "2026-12-15"), ("🎊 JS-MONTREAL 🎊", "2027-01-12")]


class Resp:
    def __init__(self, body, status=200):
        self.content, self.status_code = body.encode(), status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(response=self)

    def json(self):
        return json.loads(self.content)


class Session:
    def __init__(self, pages):
        self.pages = pages

    def get(self, url, **_):
        return self.pages.get(url) or Resp("", 404)


def test_meetup_uses_exact_group_calendar():
    a, b = "https://dev.events/conferences/a-11", "https://dev.events/conferences/b-22"
    listing = ld("A", "2027-01-13", url=a) + ld("Gone", "2026-12-16", url=a.replace("a-11", "a-10")) + ld("B", "2027-01-20", url=b)
    pages = {
        DEV_EVENTS: Resp(listing),
        a: Resp('<a href="https://www.meetup.com/grp-a/events/11/">'),
        a.replace("a-11", "a-10"): Resp('<a href="https://www.meetup.com/grp-a/events/10/">'),
        b: Resp("no link here"),
        "https://www.meetup.com/grp-a/events/ical/": Resp(ics(
            ("SUMMARY:A", "DTSTART;TZID=America/Toronto:20270112T190000", "URL:https://www.meetup.com/grp-a/events/11/"))),
    }
    got = TechFeed(Session(pages))._meetup()
    assert [(e["title"], e["start"], e["approx"]) for e in got] == [("A", "2027-01-12", False), ("B", "2027-01-20", True)]


def test_feed_survives_broken_sources():
    from mtl.tech import CONFS
    conf = [{"name": "K", "url": "https://k.example", "startDate": "2027-02-01", "city": "Oslo"}]
    out = TechFeed(Session({CONFS.format(2027, "devops"): Resp(json.dumps(conf))})).fetch(TODAY)
    assert [e["title"] for e in out["events"]] == ["K"]
    assert {s["name"] for s in out["sources"] if s["ok"]} == {"confs.tech"}
