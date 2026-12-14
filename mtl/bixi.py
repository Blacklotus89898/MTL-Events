"""BIXI bike-share station availability from the public GBFS feed."""

from __future__ import annotations

import math

from mtl.buses import in_montreal

BASE = "https://gbfs.velobixi.com/gbfs/en/"
INFO_URL = BASE + "station_information.json"
STATUS_URL = BASE + "station_status.json"


def _stations(payload) -> list:
    data = payload.get("data") if isinstance(payload, dict) else None
    items = data.get("stations") if isinstance(data, dict) else None
    if not isinstance(items, list):
        raise ValueError("bad GBFS payload")
    return items


def _num(v):
    ok = isinstance(v, (int, float)) and not isinstance(v, bool)
    return v if ok and math.isfinite(v) else None


def parse_bixi(info: dict, status: dict) -> dict:
    by_id = {}
    for s in _stations(status):
        if isinstance(s, dict) and s.get("station_id") is not None:
            by_id[str(s["station_id"])] = s
    out = []
    for s in _stations(info):
        try:
            if not isinstance(s, dict) or s.get("station_id") is None:
                continue
            sid = str(s["station_id"])
            st = by_id.get(sid)
            lat, lon = _num(s.get("lat")), _num(s.get("lon"))
            name = s.get("name")
            if st is None or lat is None or lon is None or not isinstance(name, str):
                continue
            if not in_montreal(lat, lon):
                continue
            bikes, docks = _num(st.get("num_bikes_available")), _num(st.get("num_docks_available"))
            if bikes is None or docks is None:
                continue
            ebikes = _num(st.get("num_ebikes_available")) or 0
            cap = _num(s.get("capacity"))
            out.append({
                "id": sid, "name": name, "lat": float(lat), "lon": float(lon),
                "bikes": int(bikes), "ebikes": int(ebikes), "docks": int(docks),
                "capacity": int(cap) if cap is not None else None,
                "renting": bool(st.get("is_installed") and st.get("is_renting")),
            })
        except (TypeError, ValueError, OverflowError):
            continue
    out.sort(key=lambda x: x["id"])
    return {"stations": out}


def fetch_bixi(session) -> dict:
    info = session.get(INFO_URL, timeout=5)
    info.raise_for_status()
    status = session.get(STATUS_URL, timeout=5)
    status.raise_for_status()
    return parse_bixi(info.json(), status.json())
