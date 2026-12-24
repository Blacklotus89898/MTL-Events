---
generated_by: calltree
---
# MTL-Events · tests/test_ics.py

## cal
MTL-Events · `tests/test_ics.py:6` · python
- Tests: `one` (tests/test_ics.py:10), `test_bad_event_is_skipped_and_non_calendar_raises` (tests/test_ics.py:41), `test_folding_escapes_params_and_nested_alarm` (tests/test_ics.py:34)

## one
MTL-Events · `tests/test_ics.py:10` · python
- Calls: `cal`, `parse_ics` (mtl/ics.py:73)
- Tests: `test_all_day_end_is_exclusive` (tests/test_ics.py:25), `test_party_past_midnight_is_one_day` (tests/test_ics.py:30), `test_tzid_and_floating_times` (tests/test_ics.py:19), `test_utc_becomes_montreal_date` (tests/test_ics.py:14)

## test_utc_becomes_montreal_date
MTL-Events · `tests/test_ics.py:14` · python
- Calls: `one`

## test_tzid_and_floating_times
MTL-Events · `tests/test_ics.py:19` · python
- Calls: `one`

## test_all_day_end_is_exclusive
MTL-Events · `tests/test_ics.py:25` · python
- Calls: `one`

## test_party_past_midnight_is_one_day
MTL-Events · `tests/test_ics.py:30` · python
- Calls: `one`

## test_folding_escapes_params_and_nested_alarm
MTL-Events · `tests/test_ics.py:34` · python
- Calls: `cal`, `parse_ics` (mtl/ics.py:73)

## test_bad_event_is_skipped_and_non_calendar_raises
MTL-Events · `tests/test_ics.py:41` · python
- Calls: `cal`, `parse_ics` (mtl/ics.py:73)
- Libraries: pytest
