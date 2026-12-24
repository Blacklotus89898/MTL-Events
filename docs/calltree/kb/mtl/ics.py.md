---
generated_by: calltree
---
# MTL-Events · mtl/ics.py

## _text
MTL-Events · `mtl/ics.py:14` · python
- Called by: `get` (mtl/ics.py:56)

## _when
MTL-Events · `mtl/ics.py:18` · python
- Called by: `_event` (mtl/ics.py:36)
- Libraries: datetime, re, zoneinfo

## _event
MTL-Events · `mtl/ics.py:36` · python
- Called by: `parse_ics` (mtl/ics.py:73)
- Calls: `_when`, `get`
- Libraries: datetime

## get
MTL-Events · `mtl/ics.py:56` · python
- Called by: `_event` (mtl/ics.py:36)
- Calls: `_text`

## parse_ics
MTL-Events · `mtl/ics.py:73` · python
- Called by: `luma_items` (mtl/tech.py:79), `meetup_items` (mtl/tech.py:122)
- Calls: `_event`
- Tests: `one` (tests/test_ics.py:10), `test_bad_event_is_skipped_and_non_calendar_raises` (tests/test_ics.py:41), `test_folding_escapes_params_and_nested_alarm` (tests/test_ics.py:34)
- Libraries: re
