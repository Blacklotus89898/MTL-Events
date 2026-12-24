---
generated_by: calltree
---
# MTL-Events · mtl/sources.py

## safe_https
MTL-Events · `mtl/sources.py:18` · python
- Called by: `_item` (mtl/jobs.py:122), `_item` (mtl/tech.py:60), `confs_items` (mtl/tech.py:153)
- Tests: `test_safe_https` (tests/test_sources.py:6)
- Libraries: urllib

## norm
MTL-Events · `mtl/sources.py:35` · python
- Called by: `merge` (mtl/jobs.py:170), `merge` (mtl/tech.py:171)
- Tests: `test_norm_ignores_emoji_accents_case` (tests/test_sources.py:12)
- Libraries: re, unicodedata

## Collector.__init__
MTL-Events · `mtl/sources.py:45` · python
- Called by: `JobsFeed.__init__` (mtl/jobs.py:194), `TechFeed.__init__` (mtl/tech.py:191)
- Tests: `test_all_sources_failing_raises` (tests/test_sources.py:32), `test_failed_source_keeps_last_good_items` (tests/test_sources.py:16)

## Collector.collect
MTL-Events · `mtl/sources.py:49` · python
- Called by: `JobsFeed.fetch`? (mtl/jobs.py:211), `TechFeed.fetch`? (mtl/tech.py:249)
- Tests: `test_failed_source_keeps_last_good_items`? (tests/test_sources.py:16)
