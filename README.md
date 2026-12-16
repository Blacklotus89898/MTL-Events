# MTL-Events

Live Montréal data for the homelab: metro status, STM buses, BIXI stations and city
events, as a small JSON API with a map and an events calendar. One Python process,
no database.

Live on the LAN at `https://mtl.lab.home`. It feeds the Glance dashboard's Montréal
page (Homelab ADR 0013).

## Pages and API

| Path | What | Refresh |
|---|---|---|
| `/map?routes=24,80&bixi=1` | MapLibre map: buses, metro and bus lines, BIXI stations | — |
| `/events` | city events calendar | — |
| `/tech?region=montreal&view=calendar` | tech and startup events: list and calendar; `region` is `montreal`, `remote` or `elsewhere` | — |
| `/jobs?region=remote&view=calendar` | open tech jobs: list and calendar by posting date | — |
| `/api/metro` | status of the 4 metro lines (STM i3) | 120 s |
| `/api/buses?routes=24,80` | live bus positions (STM GTFS-RT); `routes` filters | 30 s |
| `/api/bixi` | stations: bikes, e-bikes, docks (GBFS) | 60 s |
| `/api/events?days=14` | city events (Données Québec), `days` 1–31 | 1 h |
| `/api/tech` | tech events, next 12 months (Luma organizers, Meetup via dev.events, confs.tech) | 6 h |
| `/api/jobs?all=1` | open jobs (Simplify new-grad list, 24 company boards). Without `all=1`: software, infrastructure and data jobs, entry to mid level | 6 h |
| `/api/shapes` | metro and bus route lines, GeoJSON (STM static GTFS) | 24 h |
| `/health`, `/metrics` | probe; Prometheus | — |

A feed that isn't available answers `{"available": false}`. `/api/tech` and
`/api/jobs` have many upstreams: one that fails keeps its last good items and shows `ok: false` in `sources`.

To add an organizer, edit `LUMA` or `MEETUP` in `mtl/tech.py`. To add a company, edit `BOARDS` in
`mtl/jobs.py` (Greenhouse or Ashby). "Remote" means a remote job open to Canada.

## Configuration

| Env var | Default | Purpose |
|---|---|---|
| `STM_API_KEY` | — | STM developer portal key. Without it, metro and buses stay unavailable; the rest works |
| `MTL_ADDR` | `0.0.0.0` | listen address |
| `MTL_PORT` | `8080` | listen port |

The service reads the environment only, not `.env`. The other keys in `.env.example`
belong to the legacy scripts.

## Run and test

```bash
uv run --python 3.13 --with-requirements requirements.txt python -m mtl
uv run --python 3.13 --with-requirements requirements-dev.txt pytest -q
```

The map needs `maplibre-gl.js` and `maplibre-gl.css` in `mtl/static/`. The Docker build
downloads them (hash-checked), so use the image to see the map:

```bash
docker build -t mtl . && docker run --rm -p 8080:8080 -e STM_API_KEY mtl
```

## Layout

```
mtl/__main__.py      entry point: starts one poller per feed and the server
mtl/config.py        settings from the environment
mtl/poller.py        background refresh, with a shorter retry after a failure
mtl/cache.py         the last good snapshot of each feed
mtl/metro.py, buses.py, bixi.py, events.py, gtfs_static.py   one module per feed
mtl/tech.py, jobs.py, ics.py, sources.py   tech events, jobs, and merging many upstreams
mtl/server.py        routes and static files
mtl/metrics.py       Prometheus text
mtl/static/          map, events, tech and jobs pages (board.js: list and calendar)
tests/               pytest, with recorded fixtures
docs/superpowers/    design plan
pipeline/, app/      legacy event scripts (Eventbrite, Ticketmaster, Streamlit); not deployed
```

## Deploy

CI pushes `ghcr.io/blacklotus89898/mtl:<commit-sha>` from `main` (no `:latest`). To roll
out a version, bump the SHA in Homelab `services/mtl/deployment.yaml`.
