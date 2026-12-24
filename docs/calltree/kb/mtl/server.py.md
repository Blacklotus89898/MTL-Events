---
generated_by: calltree
---
# MTL-Events · mtl/server.py

## State.__init__
MTL-Events · `mtl/server.py:54` · python
- Called by: `main` (mtl/__main__.py:58)
- Calls: `Metrics.__init__` (mtl/metrics.py:13), `Snapshot.__init__` (mtl/cache.py:10)
- Tests: `srv` (tests/test_server.py:16), `test_each_poller_has_own_session_and_no_key_pollers_fail` (tests/test_main.py:6), `test_sessions_distinct_with_key` (tests/test_main.py:25)
- Libraries: threading

## State.shapes_body
MTL-Events · `mtl/server.py:67` · python
- Called by: `Handler._route`? (mtl/server.py:141)
- Guessed: `Snapshot.view`? (mtl/cache.py:29)
- Libraries: hashlib, json

## make_server
MTL-Events · `mtl/server.py:81` · python
- Called by: `main` (mtl/__main__.py:58)
- Tests: `srv` (tests/test_server.py:16)
- Libraries: http

## Handler.send_error
MTL-Events · `mtl/server.py:90` · python
- Libraries: json

## Handler.log_message
MTL-Events · `mtl/server.py:104` · python

## Handler._send
MTL-Events · `mtl/server.py:107` · python
- Called by: `Handler._json` (mtl/server.py:117), `Handler._method_not_allowed` (mtl/server.py:121), `Handler._route` (mtl/server.py:141), `Handler._static` (mtl/server.py:201)

## Handler._json
MTL-Events · `mtl/server.py:117` · python
- Called by: `Handler._route` (mtl/server.py:141), `Handler._static` (mtl/server.py:201), `Handler.do_GET` (mtl/server.py:131)
- Calls: `Handler._send`
- Libraries: json

## Handler._method_not_allowed
MTL-Events · `mtl/server.py:121` · python
- Calls: `Handler._send`
- Libraries: json

## Handler.do_GET
MTL-Events · `mtl/server.py:131` · python
- Calls: `Handler._json`, `Handler._route`

## Handler._route
MTL-Events · `mtl/server.py:141` · python
- Called by: `Handler.do_GET` (mtl/server.py:131)
- Calls: `Handler._json`, `Handler._send`, `Handler._static`, `default_view` (mtl/jobs.py:186), `filter_routes` (mtl/buses.py:47), `window` (mtl/events.py:103)
- Guessed: `Metrics.render`? (mtl/metrics.py:33), `Metrics.request`? (mtl/metrics.py:29), `Snapshot.view`? (mtl/cache.py:29), `State.shapes_body`?
- Libraries: urllib

## Handler._static
MTL-Events · `mtl/server.py:201` · python
- Called by: `Handler._route` (mtl/server.py:141)
- Calls: `Handler._json`, `Handler._send`
