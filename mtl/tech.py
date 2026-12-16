"""Tech and startup events: Montréal organizers, remote, and conferences elsewhere."""

from __future__ import annotations

import json
import re
from datetime import date, datetime, timedelta
from functools import partial

from mtl.buses import in_montreal
from mtl.config import TZ
from mtl.ics import parse_ics
from mtl.sources import MONTREAL_RE, UA, Collector, norm, safe_https

HORIZON_DAYS = 365
TIMEOUT = 20

# Luma organizer calendars. Only their Montréal and online events are kept.
# True: a Montréal-only organizer, so an event with no address is in Montréal.
LUMA = {
    "AI Safety Montréal": ("cal-6mC5Rknn9qtVgom", True),
    "AI Geeks": ("cal-zv7zBLCBskexD9q", True),
    "Civic Tech Montréal": ("cal-ufE11n3n8vnRubz", True),
    "Table Ronde": ("cal-x2BorVBHD25Pydq", True),
    "Ascent Valley": ("cal-EGketBV0F9ykq1j", False),
    "Poka": ("cal-CQeWMdmbGHYTMQJ", True),
    "TechTO Montréal": ("cal-FJSeNZVq5zyDyWc", True),
    "Montréal Lovable": ("cal-uVypmMjC3QgexqV", True),
    "AI Salon": ("cal-xfRCBuSHDpIoEmp", False),
}
LUMA_ICS = "https://api.lu.ma/ics/get?entity=calendar&id="
LUMA_DISCOVER = ("https://luma.com/discover/montreal/tech", "https://luma.com/discover/montreal/ai")

# Meetup groups always checked; dev.events adds any other group with an upcoming event.
MEETUP = ("js-montreal", "montreal-python", "meetup-devops-montreal", "ai-tinkerers-montreal",
          "agile-montreal", "aws-montreal", "gdg-montreal", "rust-montreal", "kubernetes-montreal")
DEV_EVENTS = "https://dev.events/meetups/NA/CA/Montreal"
MAX_DETAILS = 40

CONFS = "https://raw.githubusercontent.com/tech-conferences/conference-data/main/conferences/{}/{}.json"
TOPICS = ("general", "data", "devops", "sre", "security", "networking", "opensource", "python", "rust",
          "golang", "java", "javascript", "typescript", "api", "iot", "leadership", "product", "testing")

_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_LUMA_URL = re.compile(r"https://(?:luma\.com|lu\.ma)/[\w./?=&%-]+")
_MEETUP_URL = re.compile(r"https://www\.meetup\.com/([A-Za-z0-9_-]+)/events/(\w+)")
_LD_JSON = re.compile(r"<script[^>]*application/ld\+json[^>]*>(.*?)</script>", re.S)
_NEXT_DATA = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)


def _day(v) -> str | None:
    """The date part of an ISO string, never shifted by time zone."""
    m = _DATE_RE.match(v) if isinstance(v, str) else None
    try:
        return date.fromisoformat(m[0]).isoformat() if m else None
    except ValueError:
        return None


def _item(title, start, end, regions, source, url, *, time=None, place=None, approx=False,
          cfp_end=None, cfp_url=None) -> dict:
    return {
        "title": " ".join(str(title).split()), "start": start, "end": max(start, end or start), "time": time,
        "place": place or None, "regions": regions, "source": source, "url": safe_https(url),
        "approx": approx, "cfp_end": cfp_end, "cfp_url": cfp_url if cfp_end else None,
    }


def _regions(location: str, geo, local: bool) -> list[str]:
    if geo:
        return ["montreal"] if in_montreal(*geo) else ["elsewhere"]
    if MONTREAL_RE.search(location):
        return ["montreal"]
    if location.startswith("http") or re.search(r"\b(online|virtual|zoom)\b", location, re.I):
        return ["remote"]
    return ["montreal"] if local else ["elsewhere"]


def luma_items(text: str, name: str, local: bool) -> list[dict]:
    out = []
    for e in parse_ics(text):
        if e["status"] == "CANCELLED":
            continue
        regions = _regions(e["location"], e["geo"], local)
        if regions == ["elsewhere"]:
            continue
        link = _LUMA_URL.search(e["description"]) or _LUMA_URL.search(e["location"])
        place = None if e["location"].startswith("http") else e["location"].split(",")[0]
        out.append(_item(e["summary"], e["start"], e["end"], regions, name, link[0] if link else None,
                         time=e["time"], place=place))
    return out


def discover_items(html: str) -> list[dict]:
    """Events on Luma's Montréal category page; catches organizers not listed above."""
    m = _NEXT_DATA.search(html)
    if not m:
        raise ValueError("no page data")
    out: dict[str, dict] = {}

    def walk(o) -> None:
        if isinstance(o, dict):
            if isinstance(o.get("start_at"), str) and isinstance(o.get("name"), str) and o.get("url"):
                try:
                    start = datetime.fromisoformat(o["start_at"]).astimezone(TZ)
                except ValueError:
                    return
                slug = str(o["url"])
                online = o.get("location_type") not in (None, "offline")
                out[slug] = _item(o["name"], start.date().isoformat(), None, ["remote" if online else "montreal"],
                                  "Luma", f"https://luma.com/{slug}", time=start.strftime("%H:%M"))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(json.loads(m[1]))
    return list(out.values())


def meetup_items(text: str) -> list[dict]:
    out = []
    name = re.search(r"^X-WR-CALNAME:(.*)$", re.sub(r"\r?\n[ \t]", "", text), re.M)
    for e in parse_ics(text):
        if e["status"] == "CANCELLED":
            continue
        regions = _regions(e["location"], None, True)
        place = None if regions == ["remote"] else e["location"].split("(")[0].split(",")[0].strip()
        out.append(_item(e["summary"], e["start"], e["end"], regions, name[1].strip() if name else "Meetup",
                         e["url"], time=e["time"], place=place))
    return out


def dev_events(html: str) -> list[dict]:
    """JSON-LD events in Montréal. Dates come from UTC, so an evening event can be a day late."""
    out, blocks = [], _LD_JSON.findall(html)
    if not blocks:
        raise ValueError("no JSON-LD")
    for b in blocks:
        try:
            e = json.loads(b, strict=False)
        except ValueError:
            continue
        if not isinstance(e, dict) or not e.get("name") or not _day(e.get("startDate")):
            continue
        if not MONTREAL_RE.search(json.dumps(e.get("location"), ensure_ascii=False) or ""):
            continue
        out.append(_item(e["name"], _day(e["startDate"]), None, ["montreal"], "dev.events", e.get("url"), approx=True))
    return out


def confs_items(records: list, topic: str) -> list[dict]:
    out = []
    for r in records if isinstance(records, list) else []:
        if not isinstance(r, dict) or not r.get("name") or not _day(r.get("startDate")):
            continue
        city = r.get("city") or ""
        regions = []
        if city:
            regions.append("montreal" if MONTREAL_RE.search(city) else "elsewhere")
        if r.get("online") or not city:
            regions.append("remote")
        place = ", ".join(x for x in (city, r.get("country")) if x)
        cfp = safe_https(r.get("cfpUrl"))
        out.append(_item(r["name"], _day(r["startDate"]), _day(r.get("endDate")), regions, f"confs.tech · {topic}",
                         r.get("url"), place=place, cfp_end=_day(r.get("cfpEndDate")) if cfp else None, cfp_url=cfp))
    return out


def merge(items: list[dict], today: date) -> list[dict]:
    """Upcoming events, one per title and day; the first source wins, regions are joined."""
    first, last = today.isoformat(), (today + timedelta(days=HORIZON_DAYS)).isoformat()
    seen: dict[tuple[str, str], dict] = {}
    for e in sorted(items, key=lambda e: e["approx"]):
        if e["end"] < first or e["start"] > last:
            continue
        key = norm(e["title"]) or e["title"]
        hit = seen.get((key, e["start"]))
        if hit is None and e["approx"]:
            before = (date.fromisoformat(e["start"]) - timedelta(days=1)).isoformat()
            hit = seen.get((key, before))
        if hit is not None:
            hit["regions"] += [r for r in e["regions"] if r not in hit["regions"]]
            continue
        seen[(key, e["start"])] = {**e, "regions": list(e["regions"])}
    return sorted(seen.values(), key=lambda e: (e["start"], e["time"] or "", e["title"]))


class TechFeed:
    def __init__(self, session) -> None:
        self._s = session
        self._groups: dict[str, str | None] = {}  # dev.events URL -> Meetup group
        self._year = 0
        self._collector = Collector({
            **{name: partial(self._luma, name, cid, local) for name, (cid, local) in LUMA.items()},
            "Luma Montréal": self._discover,
            "Meetup": self._meetup,
            "confs.tech": self._confs,
        })

    def _text(self, url: str) -> str:
        r = self._s.get(url, timeout=TIMEOUT, headers=UA)
        r.raise_for_status()
        return r.content.decode("utf-8", "replace")

    def _luma(self, name: str, cid: str, local: bool) -> list[dict]:
        return luma_items(self._text(LUMA_ICS + cid), name, local)

    def _discover(self) -> list[dict]:
        return [e for u in LUMA_DISCOVER for e in discover_items(self._text(u))]

    def _meetup(self) -> list[dict]:
        """dev.events says which groups are active; Meetup's own calendars have the exact times."""
        listed = dev_events(self._text(DEV_EVENTS))
        for url in [e["url"] for e in listed if e["url"] and e["url"] not in self._groups][:MAX_DETAILS]:
            try:
                m = _MEETUP_URL.search(self._text(url))
            except Exception:
                continue  # retried at the next poll; the approximate date is used meanwhile
            self._groups[url] = m[1].lower() if m else None
        self._groups = {e["url"]: self._groups[e["url"]] for e in listed if e["url"] in self._groups}
        exact: list[dict] = []
        loaded = set()
        for group in dict.fromkeys([*MEETUP, *(g for g in self._groups.values() if g)]):
            try:
                exact += meetup_items(self._text(f"https://www.meetup.com/{group}/events/ical/"))
                loaded.add(group)
            except Exception:
                continue
        if not loaded:
            raise RuntimeError("no Meetup calendar")
        # A group calendar that loaded is the truth: what it no longer lists is over or cancelled.
        return exact + [e for e in listed if self._groups.get(e["url"]) not in loaded]

    def _confs(self) -> list[dict]:
        out = []
        for year in (self._year, self._year + 1):
            for topic in TOPICS:
                r = self._s.get(CONFS.format(year, topic), timeout=TIMEOUT, headers=UA)
                if r.status_code == 404:  # topic not started for that year
                    continue
                r.raise_for_status()
                out += confs_items(r.json(), topic)
        if not out:
            raise ValueError("no conferences")
        return out

    def fetch(self, today: date | None = None) -> dict:
        today = today or datetime.now(TZ).date()
        self._year = today.year
        items, status = self._collector.collect()
        return {"events": merge(items, today), "sources": status}
