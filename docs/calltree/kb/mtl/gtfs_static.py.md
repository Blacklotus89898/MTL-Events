---
generated_by: calltree
---
# MTL-Events · mtl/gtfs_static.py

## download
MTL-Events · `mtl/gtfs_static.py:19` · python
- Called by: `fetch_shapes` (mtl/gtfs_static.py:35)
- Tests: `test_download_streams_to_dest` (tests/test_gtfs_static.py:62)
- Libraries: pathlib

## fetch_shapes
MTL-Events · `mtl/gtfs_static.py:35` · python
- Calls: `download`, `load_shapes`
- Tests: `test_fetch_shapes_creates_tmp_dir` (tests/test_gtfs_static.py:90), `test_fetch_shapes_deletes_zip_on_error` (tests/test_gtfs_static.py:101), `test_fetch_shapes_deletes_zip` (tests/test_gtfs_static.py:77)
- Libraries: pathlib

## _rows
MTL-Events · `mtl/gtfs_static.py:45` · python
- Called by: `load_shapes` (mtl/gtfs_static.py:89)
- Libraries: csv, io

## _perp
MTL-Events · `mtl/gtfs_static.py:50` · python
- Called by: `simplify` (mtl/gtfs_static.py:58)
- Libraries: math

## simplify
MTL-Events · `mtl/gtfs_static.py:58` · python
- Called by: `load_shapes` (mtl/gtfs_static.py:89)
- Calls: `_perp`

## _route_sort_key
MTL-Events · `mtl/gtfs_static.py:80` · python
- Called by: `load_shapes` (mtl/gtfs_static.py:89)

## load_shapes
MTL-Events · `mtl/gtfs_static.py:89` · python
- Called by: `fetch_shapes` (mtl/gtfs_static.py:35)
- Calls: `_route_sort_key`, `_rows`, `simplify`
- Tests: `test_static_gtfs_streams_and_simplifies` (tests/test_gtfs_static.py:36)
- Libraries: collections, math, zipfile
