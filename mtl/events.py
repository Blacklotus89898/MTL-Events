"""Montréal city events from Données Québec (CKAN datastore, no key)."""

from __future__ import annotations

import math
import re
from datetime import date, datetime, timedelta
from urllib.parse import urlencode, urlparse

from mtl.buses import in_montreal
from mtl.config import TZ

CKAN_URL = "https://www.donneesquebec.ca/recherche/api/3/action/datastore_search_sql"
RESOURCE_ID = "6decf611-6f11-4f34-bb36-324d804c9bad"
_BAD_CHARS = re.compile(r"[\\\s\x00-\x1f\x7f]")
_HOST_RE = re.compile(r"^([a-z0-9-]+\.)*montreal\.ca$", re.I)
PLACE_DES_ARTS = (45.5085, -73.5683)


def events_url(day_from: date, day_to: date) -> str:
    sql = (
        f'SELECT * FROM "{RESOURCE_ID}" '
        f"WHERE date_fin >= '{day_from.isoformat()}' AND date_debut <= '{day_to.isoformat()}' "
        "ORDER BY date_debut LIMIT 1000"
    )
    return f"{CKAN_URL}?{urlencode({'sql': sql})}"


def _s(v) -> str | None:
    if v is None:
        return None
    s = str(v).strip()
    return None if not s or s.lower() == "nan" else s


def _coords(rec: dict) -> tuple[float | None, float | None]:
    try:
        lat, lon = float(rec.get("lat")), float(rec.get("long"))
    except (TypeError, ValueError):
        return None, None
    if not (math.isfinite(lat) and math.isfinite(lon)) or not in_montreal(lat, lon):
        return None, None
    return lat, lon


def _safe_url(u) -> str | None:
    u = _s(u)
    if not u or _BAD_CHARS.search(u):
        return None
    try:
        p = urlparse(u)
        host = p.hostname
    except ValueError:
        return None
    if p.scheme != "https" or p.username is not None or p.password is not None or not host:
        return None
    return u if _HOST_RE.match(host) else None


def _dist(ev: dict) -> float:
    if ev["lat"] is None:
        return math.inf
    dy = ev["lat"] - PLACE_DES_ARTS[0]
    dx = (ev["lon"] - PLACE_DES_ARTS[1]) * math.cos(math.radians(PLACE_DES_ARTS[0]))
    return dy * dy + dx * dx


def parse_events(data: dict) -> dict:
    records = (data.get("result") or {}).get("records") if isinstance(data, dict) else None
    if not isinstance(data, dict) or data.get("success") is not True or not isinstance(records, list):
        raise ValueError("unexpected CKAN response")
    events = []
    for r in records:
        if not isinstance(r, dict):
            continue
        title, start = _s(r.get("titre")), _s(r.get("date_debut"))
        if not title or not start:
            continue
        lat, lon = _coords(r)
        events.append({
            "title": title,
            "start": start,
            "end": _s(r.get("date_fin")),
            "place": _s(r.get("titre_adresse")) or _s(r.get("emplacement")),
            "borough": _s(r.get("arrondissement")),
            "type": _s(r.get("type_evenement")),
            "cost": _s(r.get("cout")),
            "lat": lat,
            "lon": lon,
            "url": _safe_url(r.get("url_fiche")),
        })
    events.sort(key=lambda e: (e["start"], _dist(e)))
    return {"events": events}


def fetch_events(session, today: date | None = None) -> dict:
    today = today or datetime.now(TZ).date()
    resp = session.get(events_url(today, today + timedelta(days=31)), timeout=5)
    resp.raise_for_status()
    return parse_events(resp.json())


def window(view: dict, today: date, days: int) -> dict:
    if "events" not in view:
        return view
    first, last = today.isoformat(), (today + timedelta(days=days - 1)).isoformat()
    kept = [e for e in view["events"] if e["start"] <= last and (e.get("end") or e["start"]) >= first]
    return {**view, "events": kept}
