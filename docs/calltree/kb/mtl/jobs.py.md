---
generated_by: calltree
---
# MTL-Events · mtl/jobs.py

## classify
MTL-Events · `mtl/jobs.py:73` · python
- Called by: `_item` (mtl/jobs.py:122)
- Tests: `test_classify` (tests/test_jobs.py:24)
- Libraries: re

## in_canada
MTL-Events · `mtl/jobs.py:91` · python
- Called by: `_reachable` (mtl/jobs.py:161)

## regions
MTL-Events · `mtl/jobs.py:95` · python
- Called by: `_item` (mtl/jobs.py:122)
- Tests: `test_regions` (tests/test_jobs.py:44)
- Libraries: re

## _day
MTL-Events · `mtl/jobs.py:113` · python
- Called by: `ashby_items` (mtl/jobs.py:150), `greenhouse_items` (mtl/jobs.py:141), `simplify_items` (mtl/jobs.py:132)
- Libraries: datetime

## _item
MTL-Events · `mtl/jobs.py:122` · python
- Called by: `ashby_items` (mtl/jobs.py:150), `greenhouse_items` (mtl/jobs.py:141), `simplify_items` (mtl/jobs.py:132)
- Calls: `classify`, `regions`, `safe_https` (mtl/sources.py:18)

## simplify_items
MTL-Events · `mtl/jobs.py:132` · python
- Called by: `JobsFeed.__init__` (mtl/jobs.py:194)
- Calls: `_day`, `_item`
- Tests: `test_merge_one_job_from_two_sources_newest_first` (tests/test_jobs.py:76), `test_simplify_keeps_only_open_and_safe` (tests/test_jobs.py:53)

## greenhouse_items
MTL-Events · `mtl/jobs.py:141` · python
- Calls: `_day`, `_item`, `_reachable`
- Tests: `test_boards_keep_only_jobs_open_to_canada` (tests/test_jobs.py:61), `test_merge_one_job_from_two_sources_newest_first` (tests/test_jobs.py:76)
- Libraries: re

## ashby_items
MTL-Events · `mtl/jobs.py:150` · python
- Calls: `_day`, `_item`, `_reachable`
- Tests: `test_boards_keep_only_jobs_open_to_canada` (tests/test_jobs.py:61)

## _reachable
MTL-Events · `mtl/jobs.py:161` · python
- Called by: `ashby_items` (mtl/jobs.py:150), `greenhouse_items` (mtl/jobs.py:141)
- Calls: `in_canada`

## _job_id
MTL-Events · `mtl/jobs.py:165` · python
- Called by: `merge` (mtl/jobs.py:170)
- Libraries: re

## merge
MTL-Events · `mtl/jobs.py:170` · python
- Called by: `JobsFeed.fetch` (mtl/jobs.py:211)
- Calls: `_job_id`, `norm` (mtl/sources.py:35)
- Tests: `test_merge_one_job_from_two_sources_newest_first` (tests/test_jobs.py:76)

## default_view
MTL-Events · `mtl/jobs.py:186` · python
- Called by: `Handler._route` (mtl/server.py:141)
- Tests: `test_default_view_passes_unavailable_through` (tests/test_jobs.py:89)

## JobsFeed.__init__
MTL-Events · `mtl/jobs.py:194` · python
- Called by: `build_pollers` (mtl/__main__.py:33)
- Calls: `Collector.__init__` (mtl/sources.py:45), `JobsFeed._json`, `simplify_items`
- Libraries: functools

## JobsFeed._json
MTL-Events · `mtl/jobs.py:202` · python
- Called by: `JobsFeed.__init__` (mtl/jobs.py:194), `JobsFeed._board` (mtl/jobs.py:207)

## JobsFeed._board
MTL-Events · `mtl/jobs.py:207` · python
- Calls: `JobsFeed._json`

## JobsFeed.fetch
MTL-Events · `mtl/jobs.py:211` · python
- Calls: `merge`
- Guessed: `Collector.collect`? (mtl/sources.py:49)
