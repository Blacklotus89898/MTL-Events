"""Small iCalendar reader: the VEVENT fields Luma and Meetup publish."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from mtl.config import TZ

_ESC = re.compile(r"\\([\\;,nN])")


def _text(v: str) -> str:
    return _ESC.sub(lambda m: "\n" if m[1] in "nN" else m[1], v).strip()


def _when(params: str, v: str) -> tuple[date, str | None]:
    """Montréal date and HH:MM. Date-only values are not shifted."""
    v = v.strip()
    if "T" not in v:
        return datetime.strptime(v, "%Y%m%d").date(), None
    dt = datetime.strptime(v.rstrip("Z"), "%Y%m%dT%H%M%S")
    if v.endswith("Z"):
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        m = re.search(r"TZID=\"?([^;:\"]+)", params)
        try:
            dt = dt.replace(tzinfo=ZoneInfo(m[1]) if m else TZ)
        except (KeyError, ValueError, OSError):
            dt = dt.replace(tzinfo=TZ)
    dt = dt.astimezone(TZ)
    return dt.date(), dt.strftime("%H:%M")


def _event(raw: dict[str, tuple[str, str]]) -> dict | None:
    if "SUMMARY" not in raw or "DTSTART" not in raw:
        return None
    try:
        start, time = _when(*raw["DTSTART"])
        end = start
        if "DTEND" in raw:
            end, end_time = _when(*raw["DTEND"])
            # DTEND is exclusive: all-day ends, and parties past midnight, stay on the day before.
            if end > start and (end_time is None or end_time <= "06:00"):
                end -= timedelta(days=1)
    except ValueError:
        return None
    geo = None
    try:
        lat, lon = raw["GEO"][1].split(";")
        geo = (float(lat), float(lon))
    except (KeyError, ValueError):
        pass

    def get(k: str) -> str:
        return _text(raw[k][1]) if k in raw else ""

    return {
        "uid": get("UID"),
        "summary": get("SUMMARY"),
        "start": start.isoformat(),
        "time": time,
        "end": max(start, end).isoformat(),
        "location": get("LOCATION"),
        "description": get("DESCRIPTION"),
        "geo": geo,
        "url": get("URL"),
        "status": get("STATUS").upper(),
    }


def parse_ics(text: str) -> list[dict]:
    if "BEGIN:VCALENDAR" not in text:
        raise ValueError("not a calendar")
    lines = re.sub(r"\r?\n[ \t]", "", text).splitlines()
    out: list[dict] = []
    raw: dict[str, tuple[str, str]] | None = None
    depth = 0  # VALARM and friends inside the event
    for line in lines:
        if line == "BEGIN:VEVENT":
            raw, depth = {}, 0
        elif line == "END:VEVENT":
            ev = _event(raw) if raw is not None else None
            if ev:
                out.append(ev)
            raw = None
        elif raw is not None and line.startswith("BEGIN:"):
            depth += 1
        elif raw is not None and line.startswith("END:"):
            depth -= 1
        elif raw is not None and not depth:
            m = re.match(r'([A-Za-z-]+)((?:;[^=:;]+=(?:"[^"]*"|[^;:]*))*):(.*)', line)
            if m:
                raw.setdefault(m[1].upper(), (m[2], m[3]))
    return out
