---
generated_by: calltree
---
# MTL-Events · mtl/poller.py

## Poller.__init__
MTL-Events · `mtl/poller.py:20` · python
- Called by: `build_pollers` (mtl/__main__.py:33)
- Tests: `test_poller_failure_log_has_no_key` (tests/test_poller.py:16), `test_poller_hooks_called_with_feed_name` (tests/test_poller.py:62), `test_poller_sleeps_retry_after_failure_and_interval_after_success` (tests/test_poller.py:31), `test_poller_success_sets_snapshot` (tests/test_poller.py:56)

## Poller.poll_once
MTL-Events · `mtl/poller.py:43` · python
- Called by: `Poller.run` (mtl/poller.py:70)
- Calls: `Poller._hook`
- Guessed: `Snapshot.fail`? (mtl/cache.py:25), `Snapshot.set`? (mtl/cache.py:18)
- Tests: `test_poller_failure_log_has_no_key`? (tests/test_poller.py:16)

## Poller._hook
MTL-Events · `mtl/poller.py:62` · python
- Called by: `Poller.poll_once` (mtl/poller.py:43)

## Poller.run
MTL-Events · `mtl/poller.py:70` · python
- Calls: `Poller.poll_once`
- Tests: `test_poller_sleeps_retry_after_failure_and_interval_after_success`? (tests/test_poller.py:31)
