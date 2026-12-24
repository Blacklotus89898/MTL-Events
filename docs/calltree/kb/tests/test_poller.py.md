---
generated_by: calltree
---
# MTL-Events · tests/test_poller.py

## _now
MTL-Events · `tests/test_poller.py:12` · python
- Tests: `test_poller_success_sets_snapshot` (tests/test_poller.py:56)
- Libraries: datetime

## test_poller_failure_log_has_no_key
MTL-Events · `tests/test_poller.py:16` · python
- Calls: `Poller.__init__` (mtl/poller.py:20), `Snapshot.__init__` (mtl/cache.py:10)
- Guessed: `Poller.poll_once`? (mtl/poller.py:43)

## fetch
MTL-Events · `tests/test_poller.py:17` · python
- Libraries: requests

## test_poller_sleeps_retry_after_failure_and_interval_after_success
MTL-Events · `tests/test_poller.py:31` · python
- Calls: `Poller.__init__` (mtl/poller.py:20), `Snapshot.__init__` (mtl/cache.py:10)
- Guessed: `Poller.run`? (mtl/poller.py:70)
- Libraries: pytest

## fetch
MTL-Events · `tests/test_poller.py:39` · python

## sleep
MTL-Events · `tests/test_poller.py:44` · python

## test_poller_success_sets_snapshot
MTL-Events · `tests/test_poller.py:56` · python
- Calls: `Poller.__init__` (mtl/poller.py:20), `Snapshot.__init__` (mtl/cache.py:10), `_now`
- Guessed: `Snapshot.view`? (mtl/cache.py:29)

## test_poller_hooks_called_with_feed_name
MTL-Events · `tests/test_poller.py:62` · python
- Calls: `Poller.__init__` (mtl/poller.py:20), `Snapshot.__init__` (mtl/cache.py:10)

## boom
MTL-Events · `tests/test_poller.py:65` · python
