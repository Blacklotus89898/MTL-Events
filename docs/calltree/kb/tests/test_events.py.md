---
generated_by: calltree
---
# MTL-Events · tests/test_events.py

## _rec
MTL-Events · `tests/test_events.py:9` · python
- Tests: `R.json` (tests/test_events.py:103), `test_bad_urls` (tests/test_events.py:53), `test_parse_nan_box_url` (tests/test_events.py:34), `test_skips_missing_title_or_start` (tests/test_events.py:62), `test_sort_start_then_distance` (tests/test_events.py:67), `test_subdomain_url_ok` (tests/test_events.py:57)

## _payload
MTL-Events · `tests/test_events.py:20` · python
- Tests: `R.json` (tests/test_events.py:103), `test_bad_urls` (tests/test_events.py:53), `test_parse_nan_box_url` (tests/test_events.py:34), `test_skips_missing_title_or_start` (tests/test_events.py:62), `test_sort_start_then_distance` (tests/test_events.py:67), `test_subdomain_url_ok` (tests/test_events.py:57)

## test_events_url_is_fixed_sql
MTL-Events · `tests/test_events.py:24` · python
- Calls: `events_url` (mtl/events.py:20)
- Libraries: datetime, urllib

## test_parse_nan_box_url
MTL-Events · `tests/test_events.py:34` · python
- Calls: `_payload`, `_rec`, `parse_events` (mtl/events.py:68)

## test_bad_urls
MTL-Events · `tests/test_events.py:53` · python
- Calls: `_payload`, `_rec`, `parse_events` (mtl/events.py:68)

## test_subdomain_url_ok
MTL-Events · `tests/test_events.py:57` · python
- Calls: `_payload`, `_rec`, `parse_events` (mtl/events.py:68)

## test_skips_missing_title_or_start
MTL-Events · `tests/test_events.py:62` · python
- Calls: `_payload`, `_rec`, `parse_events` (mtl/events.py:68)

## test_sort_start_then_distance
MTL-Events · `tests/test_events.py:67` · python
- Calls: `_payload`, `_rec`, `parse_events` (mtl/events.py:68)

## test_bad_payload
MTL-Events · `tests/test_events.py:79` · python
- Calls: `parse_events` (mtl/events.py:68)
- Libraries: pytest

## test_window
MTL-Events · `tests/test_events.py:84` · python
- Calls: `window` (mtl/events.py:103)
- Libraries: datetime

## test_fetch_events
MTL-Events · `tests/test_events.py:100` · python
- Calls: `fetch_events` (mtl/events.py:96)
- Libraries: datetime

## R.raise_for_status
MTL-Events · `tests/test_events.py:102` · python

## R.json
MTL-Events · `tests/test_events.py:103` · python
- Calls: `_payload`, `_rec`

## S.get
MTL-Events · `tests/test_events.py:106` · python
- Tests: `Session.get`?? (tests/test_tech.py:91), `_feed`?? (tests/test_buses.py:6)
