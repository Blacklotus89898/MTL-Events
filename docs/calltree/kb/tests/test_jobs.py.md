---
generated_by: calltree
---
# MTL-Events · tests/test_jobs.py

## test_classify
MTL-Events · `tests/test_jobs.py:24` · python
- Calls: `classify` (mtl/jobs.py:73)

## test_regions
MTL-Events · `tests/test_jobs.py:44` · python
- Calls: `regions` (mtl/jobs.py:95)

## simp
MTL-Events · `tests/test_jobs.py:48` · python
- Tests: `test_merge_one_job_from_two_sources_newest_first` (tests/test_jobs.py:76), `test_simplify_keeps_only_open_and_safe` (tests/test_jobs.py:53)

## test_simplify_keeps_only_open_and_safe
MTL-Events · `tests/test_jobs.py:53` · python
- Calls: `simp`, `simplify_items` (mtl/jobs.py:132)
- Libraries: pytest

## test_boards_keep_only_jobs_open_to_canada
MTL-Events · `tests/test_jobs.py:61` · python
- Calls: `ab`, `ashby_items` (mtl/jobs.py:150), `gh`, `greenhouse_items` (mtl/jobs.py:141)

## gh
MTL-Events · `tests/test_jobs.py:62` · python
- Tests: `test_boards_keep_only_jobs_open_to_canada` (tests/test_jobs.py:61)

## ab
MTL-Events · `tests/test_jobs.py:68` · python
- Tests: `test_boards_keep_only_jobs_open_to_canada` (tests/test_jobs.py:61)

## test_merge_one_job_from_two_sources_newest_first
MTL-Events · `tests/test_jobs.py:76` · python
- Calls: `greenhouse_items` (mtl/jobs.py:141), `merge` (mtl/jobs.py:170), `simp`, `simplify_items` (mtl/jobs.py:132)

## test_default_view_passes_unavailable_through
MTL-Events · `tests/test_jobs.py:89` · python
- Calls: `default_view` (mtl/jobs.py:186)
