---
generated_by: calltree
---
# MTL-Events · tests/test_server.py

## srv
MTL-Events · `tests/test_server.py:16` · python
- Calls: `State.__init__` (mtl/server.py:54), `make_server` (mtl/server.py:81)
- Libraries: threading

## get
MTL-Events · `tests/test_server.py:29` · python
- Tests: `test_bixi_endpoint` (tests/test_server.py:190), `test_buses_filter_and_events_window` (tests/test_server.py:78), `test_events_page_csp_and_assets` (tests/test_server.py:201), `test_handler_timeout_set` (tests/test_server.py:153), `test_health_and_unavailable` (tests/test_server.py:38), `test_jobs_api_filter_and_page` (tests/test_server.py:227), `test_map_and_static` (tests/test_server.py:58), `test_map_csp` (tests/test_server.py:167), `test_method_and_unknown` (tests/test_server.py:48), `test_metrics_names` (tests/test_server.py:90), `test_no_key_in_any_response` (tests/test_server.py:121), `test_query_validation` (tests/test_server.py:65), `test_server_header_hides_python_version_and_static_cache` (tests/test_server.py:179), `test_shapes_etag` (tests/test_server.py:109), `test_tech_api_page_and_csp` (tests/test_server.py:214), `test_trailing_newline_params_rejected` (tests/test_server.py:161)
- Libraries: urllib

## test_health_and_unavailable
MTL-Events · `tests/test_server.py:38` · python
- Calls: `get`
- Libraries: json

## test_method_and_unknown
MTL-Events · `tests/test_server.py:48` · python
- Calls: `get`

## test_map_and_static
MTL-Events · `tests/test_server.py:58` · python
- Calls: `get`

## test_query_validation
MTL-Events · `tests/test_server.py:65` · python
- Calls: `get`
- Libraries: json

## test_buses_filter_and_events_window
MTL-Events · `tests/test_server.py:78` · python
- Calls: `get`
- Guessed: `Snapshot.set`? (mtl/cache.py:18)
- Libraries: json

## test_metrics_names
MTL-Events · `tests/test_server.py:90` · python
- Calls: `get`
- Guessed: `Metrics.failure`? (mtl/metrics.py:25), `Metrics.success`? (mtl/metrics.py:20), `Snapshot.set`? (mtl/cache.py:18)

## test_shapes_etag
MTL-Events · `tests/test_server.py:109` · python
- Calls: `get`
- Guessed: `Snapshot.set`? (mtl/cache.py:18)
- Libraries: json

## test_no_key_in_any_response
MTL-Events · `tests/test_server.py:121` · python
- Calls: `get`
- Guessed: `Snapshot.set`? (mtl/cache.py:18)

## _raw
MTL-Events · `tests/test_server.py:130` · python
- Tests: `test_builtin_errors_are_fixed_json` (tests/test_server.py:142)
- Libraries: socket

## test_builtin_errors_are_fixed_json
MTL-Events · `tests/test_server.py:142` · python
- Calls: `_raw`
- Libraries: json

## test_handler_timeout_set
MTL-Events · `tests/test_server.py:153` · python
- Calls: `get`
- Libraries: inspect

## test_trailing_newline_params_rejected
MTL-Events · `tests/test_server.py:161` · python
- Calls: `get`

## test_map_csp
MTL-Events · `tests/test_server.py:167` · python
- Calls: `get`

## test_server_header_hides_python_version_and_static_cache
MTL-Events · `tests/test_server.py:179` · python
- Calls: `get`

## test_bixi_endpoint
MTL-Events · `tests/test_server.py:190` · python
- Calls: `get`
- Guessed: `Snapshot.set`? (mtl/cache.py:18)
- Libraries: json

## test_events_page_csp_and_assets
MTL-Events · `tests/test_server.py:201` · python
- Calls: `get`

## test_tech_api_page_and_csp
MTL-Events · `tests/test_server.py:214` · python
- Calls: `get`
- Guessed: `Snapshot.set`? (mtl/cache.py:18)
- Libraries: json

## test_jobs_api_filter_and_page
MTL-Events · `tests/test_server.py:227` · python
- Calls: `get`
- Guessed: `Snapshot.set`? (mtl/cache.py:18)
- Libraries: json
