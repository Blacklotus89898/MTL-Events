---
generated_by: calltree
---
# MTL-Events · mtl/tech.py

## _day
MTL-Events · `mtl/tech.py:51` · python
- Called by: `confs_items` (mtl/tech.py:153), `dev_events` (mtl/tech.py:135)
- Libraries: datetime

## _item
MTL-Events · `mtl/tech.py:60` · python
- Called by: `confs_items` (mtl/tech.py:153), `dev_events` (mtl/tech.py:135), `luma_items` (mtl/tech.py:79), `meetup_items` (mtl/tech.py:122), `walk` (mtl/tech.py:101)
- Calls: `safe_https` (mtl/sources.py:18)

## _regions
MTL-Events · `mtl/tech.py:69` · python
- Called by: `luma_items` (mtl/tech.py:79), `meetup_items` (mtl/tech.py:122)
- Calls: `in_montreal` (mtl/buses.py:10)
- Libraries: re

## luma_items
MTL-Events · `mtl/tech.py:79` · python
- Called by: `TechFeed._luma` (mtl/tech.py:207)
- Calls: `_item`, `_regions`, `parse_ics` (mtl/ics.py:73)
- Tests: `region` (tests/test_tech.py:22), `test_luma_link_from_description` (tests/test_tech.py:34)

## discover_items
MTL-Events · `mtl/tech.py:94` · python
- Called by: `TechFeed._discover` (mtl/tech.py:210)
- Calls: `walk`
- Tests: `test_discover_page` (tests/test_tech.py:40)
- Libraries: json

## walk
MTL-Events · `mtl/tech.py:101` · python
- Called by: `discover_items` (mtl/tech.py:94), `walk` (mtl/tech.py:101)
- Calls: `_item`, `walk`
- Libraries: datetime

## meetup_items
MTL-Events · `mtl/tech.py:122` · python
- Called by: `TechFeed._meetup` (mtl/tech.py:213)
- Calls: `_item`, `_regions`, `parse_ics` (mtl/ics.py:73)
- Tests: `test_merge_dedupes_and_drops_past` (tests/test_tech.py:65)
- Libraries: re

## dev_events
MTL-Events · `mtl/tech.py:135` · python
- Called by: `TechFeed._meetup` (mtl/tech.py:213)
- Calls: `_day`, `_item`
- Tests: `test_dev_events_keeps_date_and_only_montreal` (tests/test_tech.py:48), `test_merge_dedupes_and_drops_past` (tests/test_tech.py:65)
- Libraries: json

## confs_items
MTL-Events · `mtl/tech.py:153` · python
- Called by: `TechFeed._confs` (mtl/tech.py:236)
- Calls: `_day`, `_item`, `safe_https` (mtl/sources.py:18)
- Tests: `r` (tests/test_tech.py:55), `test_confs_regions_and_cfp` (tests/test_tech.py:53), `test_merge_dedupes_and_drops_past` (tests/test_tech.py:65)

## merge
MTL-Events · `mtl/tech.py:171` · python
- Called by: `TechFeed.fetch` (mtl/tech.py:249)
- Calls: `norm` (mtl/sources.py:35)
- Tests: `test_merge_dedupes_and_drops_past` (tests/test_tech.py:65)
- Libraries: datetime

## TechFeed.__init__
MTL-Events · `mtl/tech.py:191` · python
- Called by: `build_pollers` (mtl/__main__.py:33)
- Calls: `Collector.__init__` (mtl/sources.py:45)
- Tests: `test_feed_survives_broken_sources` (tests/test_tech.py:110), `test_meetup_uses_exact_group_calendar` (tests/test_tech.py:95)
- Libraries: functools

## TechFeed._text
MTL-Events · `mtl/tech.py:202` · python
- Called by: `TechFeed._discover` (mtl/tech.py:210), `TechFeed._luma` (mtl/tech.py:207), `TechFeed._meetup` (mtl/tech.py:213)

## TechFeed._luma
MTL-Events · `mtl/tech.py:207` · python
- Calls: `TechFeed._text`, `luma_items`

## TechFeed._discover
MTL-Events · `mtl/tech.py:210` · python
- Calls: `TechFeed._text`, `discover_items`

## TechFeed._meetup
MTL-Events · `mtl/tech.py:213` · python
- Calls: `TechFeed._text`, `dev_events`, `meetup_items`

## TechFeed._confs
MTL-Events · `mtl/tech.py:236` · python
- Calls: `confs_items`

## TechFeed.fetch
MTL-Events · `mtl/tech.py:249` · python
- Calls: `merge`
- Guessed: `Collector.collect`? (mtl/sources.py:49)
- Libraries: datetime
