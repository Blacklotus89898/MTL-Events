---
generated_by: calltree
---
# MTL-Events · pipeline/quebec.py

## _parse_datetime
MTL-Events · `pipeline/quebec.py:14` · python
- Called by: `_normalize_record` (pipeline/quebec.py:26)
- Libraries: datetime

## _normalize_record
MTL-Events · `pipeline/quebec.py:26` · python
- Called by: `fetch` (pipeline/quebec.py:51)
- Calls: `_parse_datetime`

## fetch
MTL-Events · `pipeline/quebec.py:51` · python
- Called by: `(module)` (pipeline/quebec.py:1)
- Calls: `_normalize_record`
- Libraries: requests
