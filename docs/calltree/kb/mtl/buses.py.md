---
generated_by: calltree
---
# MTL-Events · mtl/buses.py

## in_montreal
MTL-Events · `mtl/buses.py:10` · python
- Called by: `_coords` (mtl/events.py:36), `_regions` (mtl/tech.py:69), `parse_bixi` (mtl/bixi.py:27), `parse_vehicles` (mtl/buses.py:19)
- Tests: `test_in_montreal_bounds_inclusive` (tests/test_buses.py:59)

## _sort_key
MTL-Events · `mtl/buses.py:14` · python

## parse_vehicles
MTL-Events · `mtl/buses.py:19` · python
- Called by: `fetch_buses` (mtl/buses.py:54)
- Calls: `in_montreal`
- Tests: `test_id_falls_back_to_entity_id` (tests/test_buses.py:43), `test_non_ascii_digit_route_does_not_raise` (tests/test_buses.py:99), `test_parses_and_sorts` (tests/test_buses.py:28), `test_skips_bad_entities` (tests/test_buses.py:48)
- Libraries: google

## filter_routes
MTL-Events · `mtl/buses.py:47` · python
- Called by: `Handler._route` (mtl/server.py:141)
- Tests: `test_filter_routes` (tests/test_buses.py:64)

## fetch_buses
MTL-Events · `mtl/buses.py:54` · python
- Calls: `parse_vehicles`
- Tests: `test_fetch_buses_uses_header_key` (tests/test_buses.py:79)
