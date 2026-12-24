---
generated_by: calltree
---
# MTL-Events · mtl/bixi.py

## _stations
MTL-Events · `mtl/bixi.py:14` · python
- Called by: `parse_bixi` (mtl/bixi.py:27)

## _num
MTL-Events · `mtl/bixi.py:22` · python
- Called by: `parse_bixi` (mtl/bixi.py:27)
- Libraries: math

## parse_bixi
MTL-Events · `mtl/bixi.py:27` · python
- Called by: `fetch_bixi` (mtl/bixi.py:62)
- Calls: `_num`, `_stations`, `in_montreal` (mtl/buses.py:10)
- Tests: `test_join_and_sort` (tests/test_bixi.py:23), `test_non_finite_and_huge_numbers_skipped` (tests/test_bixi.py:44), `test_skips_bad_items` (tests/test_bixi.py:32), `test_value_error` (tests/test_bixi.py:51)

## fetch_bixi
MTL-Events · `mtl/bixi.py:62` · python
- Calls: `parse_bixi`
