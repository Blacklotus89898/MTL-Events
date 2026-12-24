---
generated_by: calltree
---
# MTL-Events · tests/test_metro.py

## _txt
MTL-Events · `tests/test_metro.py:12` · python
- Tests: `_alert` (tests/test_metro.py:21)

## _alert
MTL-Events · `tests/test_metro.py:21` · python
- Calls: `_txt`
- Tests: `test_disruption_newest_wins_and_html_stripped` (tests/test_metro.py:44), `test_normal_and_unknown` (tests/test_metro.py:35), `test_return_to_normal_is_still_disrupted` (tests/test_metro.py:55), `test_skips_stop_code_future_and_expired` (tests/test_metro.py:60)

## _lines
MTL-Events · `tests/test_metro.py:31` · python
- Tests: `test_disruption_newest_wins_and_html_stripped` (tests/test_metro.py:44), `test_fixture_parses` (tests/test_metro.py:81), `test_normal_and_unknown` (tests/test_metro.py:35), `test_return_to_normal_is_still_disrupted` (tests/test_metro.py:55)

## test_normal_and_unknown
MTL-Events · `tests/test_metro.py:35` · python
- Calls: `_alert`, `_lines`, `parse_metro` (mtl/metro.py:50)

## test_disruption_newest_wins_and_html_stripped
MTL-Events · `tests/test_metro.py:44` · python
- Calls: `_alert`, `_lines`, `parse_metro` (mtl/metro.py:50)

## test_return_to_normal_is_still_disrupted
MTL-Events · `tests/test_metro.py:55` · python
- Calls: `_alert`, `_lines`, `parse_metro` (mtl/metro.py:50)

## test_skips_stop_code_future_and_expired
MTL-Events · `tests/test_metro.py:60` · python
- Calls: `_alert`, `parse_metro` (mtl/metro.py:50)

## test_malformed_items_skipped
MTL-Events · `tests/test_metro.py:70` · python
- Calls: `parse_metro` (mtl/metro.py:50)

## test_not_a_list_raises
MTL-Events · `tests/test_metro.py:76` · python
- Calls: `parse_metro` (mtl/metro.py:50)
- Libraries: pytest

## test_fixture_parses
MTL-Events · `tests/test_metro.py:81` · python
- Calls: `_lines`, `parse_metro` (mtl/metro.py:50)
- Libraries: json, pathlib

## test_fetch_metro_sends_key_in_header_only
MTL-Events · `tests/test_metro.py:89` · python
- Calls: `fetch_metro` (mtl/metro.py:88)
- Libraries: unittest
