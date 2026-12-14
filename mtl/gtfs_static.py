"""Route shapes from the STM static GTFS feed, as simplified GeoJSON."""

from __future__ import annotations

import csv
import io
import math
import re
import zipfile
from collections import Counter
from pathlib import Path

GTFS_URL = "https://www.stm.info/sites/default/files/gtfs/gtfs_stm.zip"
TOLERANCE = 0.0001  # degrees, ~10 m
CHUNK = 1024 * 1024
_HEX6 = re.compile(r"^[0-9A-Fa-f]{6}$")


def download(session, dest: Path) -> Path:
    dest = Path(dest)
    tmp = dest.with_name(dest.name + ".part")
    try:
        with session.get(GTFS_URL, stream=True, timeout=(5, 60), allow_redirects=True) as resp:
            resp.raise_for_status()
            with open(tmp, "wb") as f:
                for chunk in resp.iter_content(chunk_size=CHUNK):
                    if chunk:
                        f.write(chunk)
        tmp.replace(dest)
    finally:
        tmp.unlink(missing_ok=True)
    return dest


def fetch_shapes(session, tmp_dir: Path) -> dict:
    Path(tmp_dir).mkdir(parents=True, exist_ok=True)
    zp = Path(tmp_dir) / "gtfs_stm.zip"
    try:
        download(session, zp)
        return load_shapes(zp)
    finally:
        zp.unlink(missing_ok=True)


def _rows(zf: zipfile.ZipFile, name: str):
    with zf.open(name) as raw:
        yield from csv.DictReader(io.TextIOWrapper(raw, "utf-8-sig"))


def _perp(p, a, b) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    return abs(dx * (ay - py) - (ax - px) * dy) / math.hypot(dx, dy)


def simplify(pts: list[tuple[float, float]], tol: float = TOLERANCE) -> list[tuple[float, float]]:
    """Douglas-Peucker (iterative); endpoints always kept."""
    n = len(pts)
    if n < 3:
        return list(pts)
    keep = [False] * n
    keep[0] = keep[-1] = True
    stack = [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        far, idx = -1.0, -1
        for k in range(i + 1, j):
            d = _perp(pts[k], pts[i], pts[j])
            if d > far:
                far, idx = d, k
        if idx != -1 and far > tol:
            keep[idx] = True
            stack.append((i, idx))
            stack.append((idx, j))
    return [p for p, k in zip(pts, keep) if k]


def _route_sort_key(item):
    route_id, kind, direction = item
    if kind == "metro":
        return (0, 0, route_id, direction if direction is not None else -1)
    if route_id.isascii() and route_id.isdigit():
        return (1, int(route_id), route_id, direction if direction is not None else -1)
    return (2, 0, route_id, direction if direction is not None else -1)


def load_shapes(zip_path: Path) -> dict:
    with zipfile.ZipFile(zip_path) as zf:
        routes = {}
        for r in _rows(zf, "routes.txt"):
            rid = (r.get("route_id") or "").strip()
            if not rid:
                continue
            color = (r.get("route_color") or "").strip()
            routes[rid] = {
                "name": (r.get("route_short_name") or "").strip(),
                "long_name": (r.get("route_long_name") or "").strip(),
                "color": "#" + color.upper() if _HEX6.match(color) else "#888888",
                "kind": "metro" if (r.get("route_type") or "").strip() == "1" else "bus",
            }

        counts: Counter = Counter()
        for t in _rows(zf, "trips.txt"):
            rid = (t.get("route_id") or "").strip()
            sid = (t.get("shape_id") or "").strip()
            if rid not in routes or not sid:
                continue
            d = (t.get("direction_id") or "").strip()
            counts[(rid, d if d in ("0", "1") else "", sid)] += 1

        best: dict[tuple[str, str], tuple[int, str]] = {}
        for (rid, d, sid), c in counts.items():
            cur = best.get((rid, d))
            if cur is None or c > cur[0] or (c == cur[0] and sid < cur[1]):
                best[(rid, d)] = (c, sid)
        wanted = {sid for _, sid in best.values()}

        raw: dict[str, list[tuple[int, float, float]]] = {}
        for s in _rows(zf, "shapes.txt"):
            sid = (s.get("shape_id") or "").strip()
            if sid not in wanted:
                continue
            try:
                seq = int(s["shape_pt_sequence"])
                lat = float(s["shape_pt_lat"])
                lon = float(s["shape_pt_lon"])
            except (KeyError, TypeError, ValueError):
                continue
            if not (math.isfinite(lat) and math.isfinite(lon)):
                continue
            raw.setdefault(sid, []).append((seq, lon, lat))

    simplified: dict[str, list[list[float]]] = {}
    for sid, pts in raw.items():
        pts.sort(key=lambda p: p[0])
        line = simplify([(lon, lat) for _, lon, lat in pts])
        if len(line) >= 2:
            simplified[sid] = [[round(x, 5), round(y, 5)] for x, y in line]

    items = []
    for (rid, d), (_, sid) in best.items():
        if sid in simplified:
            items.append((rid, routes[rid]["kind"], int(d) if d else None, sid))
    items.sort(key=lambda it: _route_sort_key(it[:3]))
    features = [
        {
            "type": "Feature",
            "properties": {
                "route": rid,
                "name": routes[rid]["name"],
                "long_name": routes[rid]["long_name"],
                "color": routes[rid]["color"],
                "kind": kind,
                "direction": d,
            },
            "geometry": {"type": "LineString", "coordinates": simplified[sid]},
        }
        for rid, kind, d, sid in items
    ]
    return {"type": "FeatureCollection", "features": features}
