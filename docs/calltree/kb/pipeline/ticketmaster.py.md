---
generated_by: calltree
---
# MTL-Events · pipeline/ticketmaster.py

## _parse_datetime
MTL-Events · `pipeline/ticketmaster.py:30` · python
- Called by: `_normalize_record` (pipeline/ticketmaster.py:55)
- Libraries: datetime

## _extract_price_text
MTL-Events · `pipeline/ticketmaster.py:40` · python
- Called by: `_normalize_record` (pipeline/ticketmaster.py:55)

## _normalize_record
MTL-Events · `pipeline/ticketmaster.py:55` · python
- Called by: `fetch` (pipeline/ticketmaster.py:91)
- Calls: `_extract_price_text`, `_parse_datetime`

## fetch
MTL-Events · `pipeline/ticketmaster.py:91` · python
- Called by: `(module)` (pipeline/ticketmaster.py:1)
- Calls: `_normalize_record`
- Libraries: os, requests
