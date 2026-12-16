# Tech events and jobs pages: design

Approved in conversation on 2026-12-16. "Changes since approval" lists what the sources could not support.

## Why

One place on the Glance dashboard to see which tech and startup events are coming, and which
jobs are open now. The owner has no company or role preference: breadth plus filters.

## Goals

- `/tech`: tech and startup events, filter All / Montréal / Remote / Elsewhere, list and calendar.
- `/jobs`: open jobs, same filter, same list and calendar.
- A Glance page, Career, that embeds both.

Non-goals: marking jobs as applied, alerts, LinkedIn or Indeed scraping. `mtl` has no login and
the repo is public, so nothing personal is stored here.

## Approaches

1. **Two pages in `mtl`, embedded in Glance (picked).** Reuses the poller, cache and calendar pattern.
2. Glance widgets only: no calendar or filters.
3. A new service: more to run, no gain.

## Sources

| Page | Source | Notes |
|---|---|---|
| tech | Luma organizer calendars (ICS) | hand-picked Montréal list in `mtl/tech.py` |
| tech | dev.events Montréal meetups (JSON-LD) | includes the Meetup groups |
| tech | confs.tech data on GitHub | this year and next; talk-proposal deadlines |
| jobs | Simplify new-grad list | active and visible jobs only |
| jobs | Greenhouse and Ashby boards | watchlist in `mtl/jobs.py`; only jobs open to Canada |

## Rules

- A remote job counts as Remote only if someone in Canada can take it. "Remote in USA" is Elsewhere.
- An item can be in two regions (a hybrid event, a job with two locations).
- Default jobs view: software, infrastructure/SRE and AI/data, entry to mid level. A toggle shows all.
- One failing source must not empty the page: keep its last good items and name it on the page.
- Dates are Montréal dates. Date-only values are never shifted by time zone.

## Changes since approval

- **Application deadlines:** none of the sources publish them, so the jobs calendar shows posting dates.
- **"Usually opens" months:** dropped. Simplify history starts in April 2026, less than one year.
  Reconsider after April 2027.
- **Lever:** dropped. No tested board had jobs in Canada.

## Delivery

mtl PR 1 (tech), mtl PR 2 (jobs, stacked), then a Homelab PR (image bump and Glance page). The
image tag only exists after the mtl merges, so the Homelab PR is finished last.
