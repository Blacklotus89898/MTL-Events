"""Metro line status from the STM i3 service-status API (port of Martlet ADR 0074)."""

from __future__ import annotations

import math
import re
import time

STM_STATUS_URL = "https://api.stm.info/pub/od/i3/v2/messages/etatservice"

# route_short_name -> (id, name, color); display order is 1, 2, 4, 5.
LINES = {
    "1": ("Green", "#00A650"),
    "2": ("Orange", "#F08123"),
    "4": ("Yellow", "#FFD200"),
    "5": ("Blue", "#0083CA"),
}
NORMAL_FR = re.compile(r"^service normal du m[ée]tro\.?$", re.I)
NORMAL_EN = re.compile(r"^normal m[ée]tro service\.?$", re.I)


def _rec(v) -> dict:
    return v if isinstance(v, dict) else {}


def _arr(v) -> list:
    return v if isinstance(v, list) else []


def _num(v) -> float | None:
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return v


def plain_text(s: str) -> str:
    s = re.sub(r"<[^>]*>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", s).strip()


def _text(items, lang: str) -> str | None:
    for x in map(_rec, _arr(items)):
        if x.get("language") == lang:
            t = x.get("text")
            return plain_text(t) if isinstance(t, str) and t.strip() else None
    return None


def parse_metro(data, now_s: float) -> dict:
    alerts = _rec(data).get("alerts")
    if not isinstance(alerts, list):
        raise ValueError("alerts is not a list")
    best: dict[str, tuple[float, bool, str | None]] = {}
    for a in map(_rec, alerts):
        entities = [_rec(e) for e in _arr(a.get("informed_entities"))]
        if any("stop_code" in e for e in entities):
            continue
        lines = [str(e["route_short_name"]) for e in entities if "route_short_name" in e]
        lines = [x for x in lines if x in LINES]
        if not lines:
            continue
        period = _rec(a.get("active_periods"))
        start = _num(period.get("start")) or 0
        end = _num(period.get("end"))
        if start > now_s or (end is not None and end <= now_s):
            continue
        en = _text(a.get("description_texts"), "en")
        fr = _text(a.get("description_texts"), "fr")
        normal = bool(NORMAL_FR.match(fr or "") or NORMAL_EN.match(en or ""))
        for line in lines:
            prev = best.get(line)
            if prev is None or start > prev[0]:
                best[line] = (start, normal, en or fr)
    out = []
    for lid, (name, color) in LINES.items():
        b = best.get(lid)
        if b is None:
            status, msg = "unknown", None
        elif b[1]:
            status, msg = "normal", None
        else:
            status, msg = "disrupted", b[2]
        out.append({"id": lid, "name": name, "color": color, "status": status, "message": msg})
    return {"lines": out}


def fetch_metro(session, key: str) -> dict:
    resp = session.get(
        STM_STATUS_URL,
        headers={"accept": "application/json", "apiKey": key},
        timeout=5,
        allow_redirects=False,
    )
    resp.raise_for_status()
    return parse_metro(resp.json(), time.time())
