---
generated_by: calltree
---
# MTL-Events · pipeline/eventbrite.py

## _parse_datetime
MTL-Events · `pipeline/eventbrite.py:37` · python
- Called by: `_normalize_record` (pipeline/eventbrite.py:47)
- Libraries: datetime

## _normalize_record
MTL-Events · `pipeline/eventbrite.py:47` · python
- Called by: `fetch` (pipeline/eventbrite.py:75)
- Calls: `_parse_datetime`

## fetch
MTL-Events · `pipeline/eventbrite.py:75` · python
- Called by: `(module)` (pipeline/eventbrite.py:1)
- Calls: `_normalize_record`
- Libraries: os, requests
