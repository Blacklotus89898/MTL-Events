---
generated_by: calltree
---
# MTL-Events · mtl/metro.py

## _rec
MTL-Events · `mtl/metro.py:22` · python
- Called by: `parse_metro` (mtl/metro.py:50)

## _arr
MTL-Events · `mtl/metro.py:26` · python
- Called by: `_text` (mtl/metro.py:42), `parse_metro` (mtl/metro.py:50)

## _num
MTL-Events · `mtl/metro.py:30` · python
- Called by: `parse_metro` (mtl/metro.py:50)
- Libraries: math

## plain_text
MTL-Events · `mtl/metro.py:36` · python
- Called by: `_text` (mtl/metro.py:42)
- Libraries: re

## _text
MTL-Events · `mtl/metro.py:42` · python
- Called by: `parse_metro` (mtl/metro.py:50)
- Calls: `_arr`, `plain_text`

## parse_metro
MTL-Events · `mtl/metro.py:50` · python
- Called by: `fetch_metro` (mtl/metro.py:88)
- Calls: `_arr`, `_num`, `_rec`, `_text`
- Tests: `test_disruption_newest_wins_and_html_stripped` (tests/test_metro.py:44), `test_fixture_parses` (tests/test_metro.py:81), `test_malformed_items_skipped` (tests/test_metro.py:70), `test_normal_and_unknown` (tests/test_metro.py:35), `test_not_a_list_raises` (tests/test_metro.py:76), `test_return_to_normal_is_still_disrupted` (tests/test_metro.py:55), `test_skips_stop_code_future_and_expired` (tests/test_metro.py:60)

## fetch_metro
MTL-Events · `mtl/metro.py:88` · python
- Calls: `parse_metro`
- Tests: `test_fetch_metro_sends_key_in_header_only` (tests/test_metro.py:89)
- Libraries: time
