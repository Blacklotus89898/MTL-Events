---
generated_by: calltree
---
# MTL-Events · mtl/cache.py

## Snapshot.__init__
MTL-Events · `mtl/cache.py:10` · python
- Called by: `State.__init__` (mtl/server.py:54)
- Tests: `test_poller_failure_log_has_no_key` (tests/test_poller.py:16), `test_poller_hooks_called_with_feed_name` (tests/test_poller.py:62), `test_poller_sleeps_retry_after_failure_and_interval_after_success` (tests/test_poller.py:31), `test_poller_success_sets_snapshot` (tests/test_poller.py:56), `test_snapshot_before_and_after_failure` (tests/test_cache.py:7)
- Libraries: threading

## Snapshot.set
MTL-Events · `mtl/cache.py:18` · python
- Called by: `Poller.poll_once`? (mtl/poller.py:43)
- Tests: `test_bixi_endpoint`? (tests/test_server.py:190), `test_buses_filter_and_events_window`? (tests/test_server.py:78), `test_jobs_api_filter_and_page`? (tests/test_server.py:227), `test_metrics_names`? (tests/test_server.py:90), `test_no_key_in_any_response`? (tests/test_server.py:121), `test_shapes_etag`? (tests/test_server.py:109), `test_snapshot_before_and_after_failure`? (tests/test_cache.py:7), `test_tech_api_page_and_csp`? (tests/test_server.py:214)

## Snapshot.fail
MTL-Events · `mtl/cache.py:25` · python
- Called by: `Poller.poll_once`? (mtl/poller.py:43)
- Tests: `test_snapshot_before_and_after_failure`? (tests/test_cache.py:7)

## Snapshot.view
MTL-Events · `mtl/cache.py:29` · python
- Called by: `Handler._route`? (mtl/server.py:141), `State.shapes_body`? (mtl/server.py:67)
- Tests: `test_poller_success_sets_snapshot`? (tests/test_poller.py:56), `test_snapshot_before_and_after_failure`? (tests/test_cache.py:7)
