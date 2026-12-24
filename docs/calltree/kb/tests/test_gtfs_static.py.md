---
generated_by: calltree
---
# MTL-Events · tests/test_gtfs_static.py

## _build_zip
MTL-Events · `tests/test_gtfs_static.py:10` · python
- Tests: `fake_download` (tests/test_gtfs_static.py:80), `fake_download` (tests/test_gtfs_static.py:93), `test_static_gtfs_streams_and_simplifies` (tests/test_gtfs_static.py:36)
- Libraries: zipfile

## test_static_gtfs_streams_and_simplifies
MTL-Events · `tests/test_gtfs_static.py:36` · python
- Calls: `_build_zip`, `load_shapes` (mtl/gtfs_static.py:89)

## boom
MTL-Events · `tests/test_gtfs_static.py:39` · python

## test_download_streams_to_dest
MTL-Events · `tests/test_gtfs_static.py:62` · python
- Calls: `download` (mtl/gtfs_static.py:19)
- Libraries: unittest

## test_fetch_shapes_deletes_zip
MTL-Events · `tests/test_gtfs_static.py:77` · python
- Calls: `fetch_shapes` (mtl/gtfs_static.py:35)
- Libraries: unittest

## fake_download
MTL-Events · `tests/test_gtfs_static.py:80` · python
- Calls: `_build_zip`

## test_fetch_shapes_creates_tmp_dir
MTL-Events · `tests/test_gtfs_static.py:90` · python
- Calls: `fetch_shapes` (mtl/gtfs_static.py:35)
- Libraries: unittest

## fake_download
MTL-Events · `tests/test_gtfs_static.py:93` · python
- Calls: `_build_zip`

## test_fetch_shapes_deletes_zip_on_error
MTL-Events · `tests/test_gtfs_static.py:101` · python
- Calls: `fetch_shapes` (mtl/gtfs_static.py:35)
- Libraries: pytest, unittest

## fake_download
MTL-Events · `tests/test_gtfs_static.py:104` · python
