"""Live STM bus positions from the GTFS-RT vehiclePositions feed."""

from __future__ import annotations

from google.transit import gtfs_realtime_pb2

STM_VEHICLES_URL = "https://api.stm.info/pub/od/gtfs-rt/ic/v2/vehiclePositions"


def in_montreal(lat: float, lon: float) -> bool:
    return 45.3 <= lat <= 45.8 and -74.1 <= lon <= -73.3


def _sort_key(v: dict):
    r = v["route"]
    return (0, int(r), r, v["id"]) if r.isascii() and r.isdigit() else (1, 0, r, v["id"])


def parse_vehicles(content: bytes) -> dict:
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(content)
    out = []
    for ent in feed.entity:
        if not ent.HasField("vehicle"):
            continue
        veh = ent.vehicle
        route = veh.trip.route_id
        if not route or not veh.HasField("position"):
            continue
        pos = veh.position
        if not in_montreal(pos.latitude, pos.longitude):
            continue
        out.append(
            {
                "id": veh.vehicle.id or ent.id,
                "route": route,
                "lat": float(pos.latitude),
                "lon": float(pos.longitude),
                "bearing": int(pos.bearing) if pos.HasField("bearing") else None,
                "ts": int(veh.timestamp) if veh.HasField("timestamp") else None,
            }
        )
    out.sort(key=_sort_key)
    return {"vehicles": out}


def filter_routes(view: dict, routes: set[str]) -> dict:
    vehicles = view.get("vehicles")
    if vehicles is None or not routes:
        return dict(view)
    return {**view, "vehicles": [v for v in vehicles if v["route"] in routes]}


def fetch_buses(session, key: str) -> dict:
    resp = session.get(STM_VEHICLES_URL, headers={"apiKey": key}, timeout=5, allow_redirects=False)
    resp.raise_for_status()
    return parse_vehicles(resp.content)
