---
generated_by: calltree
---
# MTL-Events · tests/test_tech.py

## ics
MTL-Events · `tests/test_tech.py:11` · python
- Tests: `region` (tests/test_tech.py:22), `test_luma_link_from_description` (tests/test_tech.py:34), `test_meetup_uses_exact_group_calendar` (tests/test_tech.py:95), `test_merge_dedupes_and_drops_past` (tests/test_tech.py:65)

## ld
MTL-Events · `tests/test_tech.py:16` · python
- Tests: `test_dev_events_keeps_date_and_only_montreal` (tests/test_tech.py:48), `test_meetup_uses_exact_group_calendar` (tests/test_tech.py:95), `test_merge_dedupes_and_drops_past` (tests/test_tech.py:65)
- Libraries: json

## test_luma_regions
MTL-Events · `tests/test_tech.py:21` · python
- Calls: `region`

## region
MTL-Events · `tests/test_tech.py:22` · python
- Calls: `ics`, `luma_items` (mtl/tech.py:79)
- Tests: `test_luma_regions` (tests/test_tech.py:21)

## test_luma_link_from_description
MTL-Events · `tests/test_tech.py:34` · python
- Calls: `ics`, `luma_items` (mtl/tech.py:79)

## test_discover_page
MTL-Events · `tests/test_tech.py:40` · python
- Calls: `discover_items` (mtl/tech.py:94)
- Libraries: json

## test_dev_events_keeps_date_and_only_montreal
MTL-Events · `tests/test_tech.py:48` · python
- Calls: `dev_events` (mtl/tech.py:135), `ld`

## test_confs_regions_and_cfp
MTL-Events · `tests/test_tech.py:53` · python
- Calls: `confs_items` (mtl/tech.py:153), `r`

## r
MTL-Events · `tests/test_tech.py:55` · python
- Calls: `confs_items` (mtl/tech.py:153)
- Tests: `test_confs_regions_and_cfp` (tests/test_tech.py:53)

## test_merge_dedupes_and_drops_past
MTL-Events · `tests/test_tech.py:65` · python
- Calls: `confs_items` (mtl/tech.py:153), `dev_events` (mtl/tech.py:135), `ics`, `ld`, `meetup_items` (mtl/tech.py:122), `merge` (mtl/tech.py:171)

## Resp.__init__
MTL-Events · `tests/test_tech.py:76` · python
- Tests: `Session.get` (tests/test_tech.py:91), `test_feed_survives_broken_sources` (tests/test_tech.py:110), `test_meetup_uses_exact_group_calendar` (tests/test_tech.py:95)

## Resp.raise_for_status
MTL-Events · `tests/test_tech.py:79` · python
- Libraries: requests

## Resp.json
MTL-Events · `tests/test_tech.py:83` · python
- Libraries: json

## Session.__init__
MTL-Events · `tests/test_tech.py:88` · python
- Tests: `test_feed_survives_broken_sources` (tests/test_tech.py:110), `test_meetup_uses_exact_group_calendar` (tests/test_tech.py:95)

## Session.get
MTL-Events · `tests/test_tech.py:91` · python
- Calls: `Resp.__init__`
- Ambiguous: `tests/test_buses.py::Sess.get`??, `tests/test_events.py::S.get`??
- Tests: `_feed`?? (tests/test_buses.py:6)

## test_meetup_uses_exact_group_calendar
MTL-Events · `tests/test_tech.py:95` · python
- Calls: `Resp.__init__`, `Session.__init__`, `TechFeed.__init__` (mtl/tech.py:191), `ics`, `ld`

## test_feed_survives_broken_sources
MTL-Events · `tests/test_tech.py:110` · python
- Calls: `Resp.__init__`, `Session.__init__`, `TechFeed.__init__` (mtl/tech.py:191)
- Libraries: json
