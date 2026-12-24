---
generated_by: calltree
---
# MTL-Events · mtl/events.py

## events_url
MTL-Events · `mtl/events.py:20` · python
- Called by: `fetch_events` (mtl/events.py:96)
- Tests: `test_events_url_is_fixed_sql` (tests/test_events.py:24)
- Libraries: urllib

## _s
MTL-Events · `mtl/events.py:29` · python
- Called by: `_safe_url` (mtl/events.py:46), `parse_events` (mtl/events.py:68)

## _coords
MTL-Events · `mtl/events.py:36` · python
- Called by: `parse_events` (mtl/events.py:68)
- Calls: `in_montreal` (mtl/buses.py:10)
- Libraries: math

## _safe_url
MTL-Events · `mtl/events.py:46` · python
- Called by: `parse_events` (mtl/events.py:68)
- Calls: `_s`
- Libraries: urllib

## _dist
MTL-Events · `mtl/events.py:60` · python
- Called by: `parse_events` (mtl/events.py:68)
- Libraries: math

## parse_events
MTL-Events · `mtl/events.py:68` · python
- Called by: `fetch_events` (mtl/events.py:96)
- Calls: `_coords`, `_dist`, `_s`, `_safe_url`
- Tests: `test_bad_payload` (tests/test_events.py:79), `test_bad_urls` (tests/test_events.py:53), `test_parse_nan_box_url` (tests/test_events.py:34), `test_skips_missing_title_or_start` (tests/test_events.py:62), `test_sort_start_then_distance` (tests/test_events.py:67), `test_subdomain_url_ok` (tests/test_events.py:57)

## fetch_events
MTL-Events · `mtl/events.py:96` · python
- Calls: `events_url`, `parse_events`
- Tests: `test_fetch_events` (tests/test_events.py:100)
- Libraries: datetime

## window
MTL-Events · `mtl/events.py:103` · python
- Called by: `Handler._route` (mtl/server.py:141)
- Tests: `test_window` (tests/test_events.py:84)
- Libraries: datetime
