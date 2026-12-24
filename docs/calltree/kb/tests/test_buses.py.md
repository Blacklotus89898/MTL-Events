---
generated_by: calltree
---
# MTL-Events · tests/test_buses.py

## _feed
MTL-Events · `tests/test_buses.py:6` · python
- Ambiguous: `tests/test_buses.py::Sess.get`??, `tests/test_events.py::S.get`??, `tests/test_tech.py::Session.get`??
- Tests: `test_fetch_buses_uses_header_key` (tests/test_buses.py:79), `test_id_falls_back_to_entity_id` (tests/test_buses.py:43), `test_non_ascii_digit_route_does_not_raise` (tests/test_buses.py:99), `test_parses_and_sorts` (tests/test_buses.py:28), `test_skips_bad_entities` (tests/test_buses.py:48)
- Libraries: google

## test_parses_and_sorts
MTL-Events · `tests/test_buses.py:28` · python
- Calls: `_feed`, `parse_vehicles` (mtl/buses.py:19)

## test_id_falls_back_to_entity_id
MTL-Events · `tests/test_buses.py:43` · python
- Calls: `_feed`, `parse_vehicles` (mtl/buses.py:19)

## test_skips_bad_entities
MTL-Events · `tests/test_buses.py:48` · python
- Calls: `_feed`, `parse_vehicles` (mtl/buses.py:19)

## test_in_montreal_bounds_inclusive
MTL-Events · `tests/test_buses.py:59` · python
- Calls: `in_montreal` (mtl/buses.py:10)

## test_filter_routes
MTL-Events · `tests/test_buses.py:64` · python
- Calls: `filter_routes` (mtl/buses.py:47)

## test_fetch_buses_uses_header_key
MTL-Events · `tests/test_buses.py:79` · python
- Calls: `_feed`, `fetch_buses` (mtl/buses.py:54)

## Resp.raise_for_status
MTL-Events · `tests/test_buses.py:83` · python

## Sess.get
MTL-Events · `tests/test_buses.py:87` · python
- Tests: `Session.get`?? (tests/test_tech.py:91), `_feed`?? (tests/test_buses.py:6)

## test_non_ascii_digit_route_does_not_raise
MTL-Events · `tests/test_buses.py:99` · python
- Calls: `_feed`, `parse_vehicles` (mtl/buses.py:19)
