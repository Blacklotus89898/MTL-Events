---
generated_by: calltree
---
# MTL-Events · mtl/__main__.py

## _no_key
MTL-Events · `mtl/__main__.py:29` · python

## build_pollers
MTL-Events · `mtl/__main__.py:33` · python
- Called by: `main` (mtl/__main__.py:58)
- Calls: `JobsFeed.__init__` (mtl/jobs.py:194), `Poller.__init__` (mtl/poller.py:20), `TechFeed.__init__` (mtl/tech.py:191), `session_fetch`
- Tests: `test_each_poller_has_own_session_and_no_key_pollers_fail` (tests/test_main.py:6), `test_sessions_distinct_with_key` (tests/test_main.py:25)
- Libraries: requests

## session_fetch
MTL-Events · `mtl/__main__.py:38` · python
- Called by: `build_pollers` (mtl/__main__.py:33)
- Libraries: functools, requests

## main
MTL-Events · `mtl/__main__.py:58` · python
- Called by: `(module)` (mtl/__main__.py:1)
- Calls: `State.__init__` (mtl/server.py:54), `build_pollers`, `load_config` (mtl/config.py:23), `make_server` (mtl/server.py:81)
- Libraries: logging, pathlib, signal, tempfile

## stop
MTL-Events · `mtl/__main__.py:73` · python
- Libraries: threading
