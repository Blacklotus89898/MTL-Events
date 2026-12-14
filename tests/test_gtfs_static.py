import zipfile
from pathlib import Path
from unittest.mock import Mock

import pytest

from mtl.gtfs_static import download, fetch_shapes, load_shapes


def _build_zip(path: Path) -> Path:
    routes = (
        "\ufeffroute_id,route_short_name,route_long_name,route_type,route_color\n"
        "1,1,Ligne verte,1,00A650\n"
        "24,24,Sherbrooke,3,\n"
    )
    trips = (
        "route_id,trip_id,direction_id,shape_id\n"
        "24,t1,0,A\n24,t2,0,A\n24,t3,0,A\n24,t4,0,B\n"
        "1,m1,0,M\n"
    )
    pts = [(45.0 + i * 0.001, -73.0 + i * 0.001) for i in range(50)]
    pts.append((pts[-1][0], pts[-1][1] + 0.01))  # corner
    shapes = ["shape_id,shape_pt_lat,shape_pt_lon,shape_pt_sequence"]
    for i, (la, lo) in enumerate(reversed(pts)):
        shapes.append(f"A,{la},{lo},{len(pts) - i}")
    shapes.append("A,bad,x,99")
    shapes += ["B,46.0,-74.0,1", "B,46.1,-74.1,2"]
    shapes += ["M,45.5,-73.5,1", "M,45.6,-73.6,2"]
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("routes.txt", routes)
        zf.writestr("trips.txt", trips)
        zf.writestr("shapes.txt", "\n".join(shapes) + "\n")
    return path


def test_static_gtfs_streams_and_simplifies(tmp_path, monkeypatch):
    zp = _build_zip(tmp_path / "g.zip")

    def boom(*a, **k):
        raise AssertionError("ZipFile.read must not be used")

    monkeypatch.setattr(zipfile.ZipFile, "read", boom)
    fc = load_shapes(zp)
    assert fc["type"] == "FeatureCollection"
    assert len(fc["features"]) == 2
    metro, bus = fc["features"]
    assert metro["properties"] == {
        "route": "1", "name": "1", "long_name": "Ligne verte",
        "color": "#00A650", "kind": "metro", "direction": 0,
    }
    assert bus["properties"]["route"] == "24"
    assert bus["properties"]["kind"] == "bus"
    assert bus["properties"]["color"] == "#888888"
    assert bus["properties"]["direction"] == 0
    assert metro["geometry"]["type"] == "LineString"
    coords = bus["geometry"]["coordinates"]
    assert len(coords) == 3  # shape A, not B; simplified
    assert coords[0] == [-73.0, 45.0]
    assert coords[-1] == [-72.941, 45.049]


def test_download_streams_to_dest(tmp_path):
    from unittest.mock import MagicMock

    session = MagicMock()
    resp = session.get.return_value.__enter__.return_value
    resp.iter_content.return_value = [b"ab", b"cd"]
    dest = tmp_path / "gtfs_stm.zip"
    assert download(session, dest) == dest
    assert dest.read_bytes() == b"abcd"
    kw = session.get.call_args.kwargs
    assert kw["stream"] is True and kw["timeout"] == (5, 60)
    resp.raise_for_status.assert_called_once()
    assert not list(tmp_path.glob("*.part"))


def test_fetch_shapes_deletes_zip(tmp_path, monkeypatch):
    import mtl.gtfs_static as g

    def fake_download(session, dest):
        _build_zip(dest)
        return dest

    monkeypatch.setattr(g, "download", fake_download)
    fc = fetch_shapes(Mock(), tmp_path)
    assert len(fc["features"]) == 2
    assert not (tmp_path / "gtfs_stm.zip").exists()


def test_fetch_shapes_creates_tmp_dir(tmp_path, monkeypatch):
    import mtl.gtfs_static as g

    def fake_download(session, dest):
        _build_zip(dest)
        return dest

    monkeypatch.setattr(g, "download", fake_download)
    assert fetch_shapes(Mock(), tmp_path / "new" / "mtl")["features"]


def test_fetch_shapes_deletes_zip_on_error(tmp_path, monkeypatch):
    import mtl.gtfs_static as g

    def fake_download(session, dest):
        dest.write_bytes(b"not a zip")
        return dest

    monkeypatch.setattr(g, "download", fake_download)
    with pytest.raises(zipfile.BadZipFile):
        fetch_shapes(Mock(), tmp_path)
    assert not (tmp_path / "gtfs_stm.zip").exists()
