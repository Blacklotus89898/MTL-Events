# Tech events and jobs implementation plan

**Goal:** `/tech` and `/jobs` pages with region filters, list and calendar, embedded in Glance.

**Architecture:** one module per feed (`tech.py`, `jobs.py`) on the existing Poller/Snapshot. Both use
`sources.py` to merge many upstreams with per-source failure. Both pages share `board.js`/`board.css`.

**Tech stack:** Python 3.13, stdlib plus `requests`; plain JS. No new dependencies.

**Spec:** `docs/superpowers/specs/2026-12-16-tech-events-jobs-design.md`

## Global constraints

- Poll every 6 h (retry 15 min); the Simplify file is 12 MB.
- CSP `default-src 'self'` on both pages; only https links without credentials; text set with `textContent`.
- Item regions: subset of `montreal`, `remote`, `elsewhere`, never empty.

## Review focus

1. Midnight-UTC dates (dev.events) must not move back a day; Luma `Z` times must become local dates.
2. US-only remote jobs must not be in Remote; Montréal events in global feeds must be in Montréal.
3. The same event or job from two sources appears once.
4. One broken source keeps the others, and its own last good items.
5. Sales jobs and senior titles stay out of the default view; "Member of Technical Staff" is not senior.

## Task 1: tech feed

Files: create `mtl/sources.py`, `mtl/ics.py`, `mtl/tech.py`, `tests/test_sources.py`, `tests/test_ics.py`,
`tests/test_tech.py`; modify `__main__.py`, `metrics.py`, `server.py` and their tests.

Produces:
- `sources.safe_https(u) -> str | None`, `sources.norm(s) -> str`
- `sources.Collector(sources: dict[str, Callable[[], list[dict]]]).collect() -> tuple[list[dict], list[dict]]`;
  raises `RuntimeError` if every source fails
- `ics.parse_ics(text) -> list[dict]` with keys `summary, start, end, location, geo, url, status` (local ISO dates)
- `tech.TechFeed(session).fetch(today=None) -> {"events": [...], "sources": [...]}`
- `GET /api/tech`

- [ ] Failing tests for review focus 1 to 4, implement, pass, commit

## Task 2: tech page

Files: create `mtl/static/tech.html`, `board.js`, `board.css`; modify `server.py`, `tests/test_server.py`, `README.md`.

- [ ] `/tech` route and CSP test, implement, check in a browser with live data, commit, PR 1

## Task 3: jobs feed and page (branch `feat/jobs`, stacked)

Files: create `mtl/jobs.py`, `tests/test_jobs.py`, `mtl/static/jobs.html`; modify the same shared files.

Produces:
- `jobs.classify(title, category=None) -> tuple[role, level]`
- `jobs.regions(locations, remote=False) -> list[str]`
- `jobs.JobsFeed(session).fetch() -> {"jobs": [...], "sources": [...]}`
- `GET /api/jobs` (default filter), `GET /api/jobs?all=1`

- [ ] Failing tests for review focus 2, 3 and 5, implement, pass, browser check, commit, PR 2

## Task 4: Homelab

- [ ] Read the existing Glance Tech page, add the Career page, network policy comment and docs; draft PR.
      Bump the image after the mtl merges.
