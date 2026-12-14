# `mtl` service Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A small homelab service at `https://mtl.lab.home` that serves Montréal metro status, every live STM bus, city events and a bus + metro map, and feeds the Glance Montréal page.

**Architecture:** One Python process, stdlib `ThreadingHTTPServer`, no database. One background poller thread per upstream feed writes a snapshot (value, time of last success) into an in-memory cache; HTTP handlers only read snapshots, so a dead upstream never slows a request. Static GTFS is downloaded to `/tmp` at start-up and daily, streamed into simplified route shapes, then deleted.

**Tech Stack:** Python 3.13, `requests`, `gtfs-realtime-bindings`, `pytest`; MapLibre GL JS (vendored into the image) + OpenFreeMap tiles; image `ghcr.io/blacklotus89898/mtl:<sha>` on `python:3.13-slim`, non-root; Homelab golden path (ArgoCD, Istio gateway, SealedSecrets, VictoriaMetrics).

**Spec:** Homelab `docs/superpowers/specs/2026-12-13-glance-upgrade-design.md` (part 2 and 3), ADR 0013. Read it with this plan.

## Global Constraints

- Repo `Blacklotus89898/MTL-Events` is **public**: the STM key lives only in `.env` (gitignored) locally and the SealedSecret `mtl-stm` (key `STM_API_KEY`) in the cluster. Never in git, a log line, an error message, a response body, or the browser.
- Upstream timeout 5 s. Refresh: metro 120 s, buses 30 s, events 3600 s, static GTFS 24 h.
- Before the first success a feed's endpoint returns `{"available": false}` (HTTP 200). After that it serves the last good value with `updated` (ISO 8601, America/Toronto) and `age_s`.
- Timezone America/Toronto for dates ("today", event windows).
- No auth on JSON or map (public transit data). LAN only via the gateway. CORS not needed (Glance calls server-side; map is same-origin).
- Image pinned by SHA, never `:latest`; runs as uid 10001, read-only root filesystem, `/tmp` an `emptyDir`. Memory limit 512Mi.
- STM URLs: i3 `https://api.stm.info/pub/od/i3/v2/messages/etatservice`, GTFS-RT `https://api.stm.info/pub/od/gtfs-rt/ic/v2/vehiclePositions` (header `apiKey`), static `https://www.stm.info/sites/default/files/gtfs/gtfs_stm.zip` (302 → ~74 MB zip, no key).
- Events: CKAN `https://www.donneesquebec.ca/recherche/api/3/action/datastore_search_sql`, resource `6decf611-6f11-4f34-bb36-324d804c9bad` (`vmtl-evenements-publics`). Fields used: `titre, url_fiche, date_debut, date_fin, type_evenement, cout, arrondissement, emplacement, titre_adresse, lat, long`. The string `"nan"` means missing.
- Map tiles: `https://tiles.openfreemap.org/styles/dark` (never `tile.openstreetmap.org`).
- Conventional commits; end each with the session's attribution lines.

## Review Focus

1. **The key leaking through an exception.** `requests` errors and tracebacks must never contain the key: it is sent only as a header, and pollers log `feed=<name> error=<ExceptionClassName>` plus HTTP status, never `str(exc)` of a response or the headers. Test: `test_poller_failure_log_has_no_key` (Task 2).
2. **Malformed upstream data** (missing fields, wrong types, `"nan"`, lat/lon outside Montréal, HTML in STM text): parsers skip the bad item and keep the rest; they never raise. Tests in Tasks 3–5.
3. **Upstream down at start-up / later.** `available:false` before first success; stale value with growing `age_s` after. Test: `test_snapshot_before_and_after_failure` (Task 2).
4. **`/api/buses?routes=` input**: only `^\d{1,4}$` items, at most 50, others → 400 `{"error":"bad routes"}`. `?days=` for events: int 1..31 else 400. Test: `test_query_validation` (Task 7).
5. **Memory during the static GTFS load** (74 MB zip, `shapes.txt` ~ millions of rows): stream rows from the zip on disk with `csv` over `zipfile.open`, never `read()` the whole member; keep only simplified shapes. Test: `test_static_gtfs_streams_and_simplifies` (Task 6) plus the live check in Task 9.

---

### Task 1: Package skeleton, config, test tooling

**Files:**
- Create: `mtl/__init__.py`, `mtl/config.py`, `tests/__init__.py`, `tests/test_config.py`, `pyproject.toml`, `requirements.txt` (replace), `requirements-dev.txt`
- Move: `pipeline/` and `app/` stay as-is (legacy scripts; not imported by `mtl/`). Update `README.md` "Completion" to point at the service.

**Interfaces:**
- Produces: `Config(stm_api_key: str, addr: str, port: int)`; `load_config(env: Mapping[str,str]) -> Config` — `STM_API_KEY` (stripped; empty allowed: feeds needing it then stay `available:false` and log once `feed=metro error=no_key`), `MTL_PORT` default `8080`, `MTL_ADDR` default `0.0.0.0`. `Config.__repr__` must not include the key (`Config(stm_api_key=<set>|<unset>, ...)`).

- [ ] **Step 1:** `requirements.txt`: `requests==2.32.*`, `gtfs-realtime-bindings==1.0.*`; `requirements-dev.txt`: `-r requirements.txt`, `pytest==8.*`. `pyproject.toml`: project `mtl`, `requires-python = ">=3.12"`, pytest `testpaths = ["tests"]`.
- [ ] **Step 2: Failing test** `tests/test_config.py`:
  - `test_defaults`: `load_config({})` → port 8080, addr `0.0.0.0`, key `""`.
  - `test_repr_hides_key`: `"sekret" not in repr(load_config({"STM_API_KEY":" sekret "}))` and the key equals `"sekret"`.
- [ ] **Step 3:** Run `uv run --python 3.13 --with-requirements requirements-dev.txt pytest -q` → FAIL (no module).
- [ ] **Step 4:** Implement `mtl/config.py`.
- [ ] **Step 5:** Same command → PASS. Commit `feat: mtl package skeleton and config`.

### Task 2: Snapshot cache and poller

**Files:** Create `mtl/cache.py`, `mtl/poller.py`, `tests/test_cache.py`, `tests/test_poller.py`

**Interfaces:**
- Produces: `class Snapshot` (thread-safe): `set(value, now: datetime)`, `fail(now)`, `view(now) -> dict` → before any success `{"available": False}`; after: `{"available": True, "updated": iso, "age_s": int, **value}` where `value` is a dict. Counters `success_total`, `failure_total`, `last_success_ts` (float epoch or 0).
- `class Poller(threading.Thread)`: `Poller(name: str, fetch: Callable[[], dict], snapshot: Snapshot, interval_s: float, clock=datetime.now(TZ), sleep=time.sleep)`; `run()` loops forever: `fetch()` → `snapshot.set`, exception → `snapshot.fail` + one log line `feed=<name> error=<type(exc).__name__>` (plus `status=<code>` when it is `requests.HTTPError`). `poll_once()` does one iteration (for tests). Daemon thread.
- `TZ = zoneinfo.ZoneInfo("America/Toronto")` lives in `mtl/config.py`.

- [ ] **Step 1: Failing tests:**
  - `test_snapshot_before_and_after_failure`: view → `{"available": False}`; `set({"x":1}, t0)`; `fail(t0+60s)`; view at `t0+90s` → `available True`, `x==1`, `age_s==90`, `failure_total==1`.
  - `test_poller_failure_log_has_no_key`: fetch raises `requests.HTTPError("401 for url ... apiKey=sekret")` with a response of status 401; `caplog` text contains `feed=buses error=HTTPError status=401` and not `sekret`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS. **Step 5:** Commit `feat: snapshot cache and feed poller`.

### Task 3: Metro status (port of Martlet ADR 0074)

**Files:** Create `mtl/metro.py`, `tests/test_metro.py`, `tests/fixtures/etatservice.json` (hand-made, ~6 alerts; no real key anywhere)

**Interfaces:**
- Produces: `fetch_metro(session, key) -> dict` (GET i3, timeout 5, `raise_for_status`, returns `parse_metro(resp.json(), now_epoch)`); `parse_metro(data, now_s: float) -> dict` → `{"lines": [{"id": "1", "name": "Green", "color": "#00A650", "status": "normal"|"disrupted"|"unknown", "message": str|None}, ...]}` in order 1, 2, 4, 5 (Green, Orange `#F08123`, Yellow `#FFD200`, Blue `#0083CA`; display only). Raises `ValueError` if `alerts` is not a list (poller counts it as failure).
- Rules, verbatim from Martlet `lib/stm.ts`: skip alerts whose `informed_entities` include any `stop_code`; line from `route_short_name` ∈ {1,2,4,5}; active when `start <= now` and (`end` null or `end > now`); newest `start` per line wins; normal only when FR text matches `^service normal du m[ée]tro\.?$` (i) or EN matches `^normal m[ée]tro service\.?$` (i); text = EN, else FR; HTML stripped to plain text (`plain_text`: tags → space, `&nbsp;`→space, `&amp;`→`&`, collapse whitespace). No alert → `unknown`. `message` is null when normal.

- [ ] **Step 1: Failing tests** (`now_s = 1_797_000_000`):
  - `test_normal_and_unknown`: line 1 alert "Service normal du métro" → `normal`, message None; no alert for 5 → `unknown`.
  - `test_disruption_newest_wins_and_html_stripped`: two active line-2 alerts, newer one `"<p>Service interrompu&nbsp;entre <a href=x>Lionel-Groulx</a></p>"` → `disrupted`, message `"Service interrompu entre Lionel-Groulx"`.
  - `test_return_to_normal_is_still_disrupted`: EN "Service will return to normal around 7 pm" → `disrupted`.
  - `test_skips_stop_code_future_and_expired`: stop_code alert, `start > now`, `end <= now` → all ignored.
  - `test_malformed_items_skipped`: alerts list contains `None`, `{"informed_entities": "x"}`, `{"active_periods": {"start": "abc"}}` → no exception.
  - `test_not_a_list_raises`: `parse_metro({"alerts": {}} , now)` raises `ValueError`.
- [ ] **Step 2–4:** FAIL → implement → PASS. **Step 5:** Commit `feat: metro line status from STM i3`.

### Task 4: Live buses (GTFS-RT)

**Files:** Create `mtl/buses.py`, `tests/test_buses.py`

**Interfaces:**
- Produces: `fetch_buses(session, key) -> dict` (GET GTFS-RT, timeout 5, parse protobuf) → `parse_vehicles(content: bytes) -> dict` → `{"vehicles": [{"id": str, "route": str, "lat": float, "lon": float, "bearing": int|None, "ts": int|None}]}` sorted by `route` (numeric when digits) then `id`. Skip entities without `vehicle`, without `trip.route_id`, or with lat outside 45.3–45.8 / lon outside −74.1 to −73.3. `filter_routes(view: dict, routes: set[str]) -> dict` returns a copy with only those routes (empty set = all).

- [ ] **Step 1: Failing tests** (build `FeedMessage` in the test with `gtfs_realtime_pb2`):
  - `test_parses_and_sorts`: vehicles on routes `"80"`, `"24"`, `"195"` → order 24, 80, 195; bearing kept; ts kept.
  - `test_skips_bad_entities`: entity with no vehicle, no route_id, lat 0/lon 0 → skipped.
  - `test_filter_routes`: `filter_routes({"available":True,"vehicles":[…]}, {"24"})` keeps only route 24; `set()` keeps all.
- [ ] **Step 2–4:** FAIL → implement → PASS. **Step 5:** Commit `feat: live STM vehicle positions`.

### Task 5: City events (Données Québec)

**Files:** Create `mtl/events.py`, `tests/test_events.py`

**Interfaces:**
- Produces: `events_url(day_from: date, day_to: date) -> str` — SQL `SELECT * FROM "<resource>" WHERE date_fin >= '<from>' AND date_debut <= '<to>' ORDER BY date_debut LIMIT 1000` (dates from `date.isoformat()` only; no other input). Poller fetches `today .. today+31 d` hourly. `fetch_events(session) -> dict` → `parse_events(json) -> {"events": [...]}` each `{"title", "start", "end", "place", "borough", "type", "cost", "lat", "lon", "url"}`; `"nan"`/empty → `None`; lat/lon floats only inside the Montréal box from Task 4 else both `None`; `url` kept only if `https://` on host `montreal.ca` or a subdomain, else `None`; skip records without title or start. Sorted by `start`, then distance from Place-des-Arts (45.5085, −73.5683; no coordinates sort last).
- `window(view: dict, today: date, days: int) -> dict`: keep events with `start <= today+days-1` and `end >= today` (missing end = start).

- [ ] **Step 1: Failing tests:**
  - `test_events_url_is_fixed_sql`: decoded `sql` param equals the exact string for 2026-12-13..2027-01-13.
  - `test_parse_nan_box_url`: `"nan"` address → `place` from `emplacement`; `lat "0"` → None; `url_fiche "http://evil.example"` → None; `https://montreal.ca/evenements/x` kept.
  - `test_sort_start_then_distance`: same start, one at Place-des-Arts, one in Pierrefonds, one without coords → that order.
  - `test_window`: 14-day window excludes an event starting day 15 and one that ended yesterday.
- [ ] **Step 2–4:** FAIL → implement → PASS. **Step 5:** Commit `feat: Montréal events from Données Québec`.

### Task 6: Static GTFS route shapes

**Files:** Create `mtl/gtfs_static.py`, `tests/test_gtfs_static.py`

**Interfaces:**
- Produces: `download(session, dest: Path) -> Path` (stream to `/tmp/gtfs_stm.zip`, follow redirects, timeout 60 s per read); `load_shapes(zip_path: Path) -> dict` → GeoJSON `FeatureCollection`; one `LineString` feature per route and direction: `properties = {"route": route_id, "name": route_short_name, "long_name": route_long_name, "color": "#"+route_color or "#888888", "kind": "metro" if route_type == "1" else "bus"}`. Shape per route+direction = the `shape_id` used by the most trips. `shapes.txt` streamed with `csv.DictReader(io.TextIOWrapper(zf.open("shapes.txt"), "utf-8-sig"))`, collecting points only for chosen shape ids, ordered by `shape_pt_sequence`. Simplify with Douglas–Peucker, tolerance `0.0001` degrees (~10 m); coordinates rounded to 5 decimals. The poller deletes the zip after loading.
- `GET /api/shapes` (Task 7) serves this with `ETag` = sha1 of the JSON and `Cache-Control: max-age=3600`.

- [ ] **Step 1: Failing test** `test_static_gtfs_streams_and_simplifies`: build a tiny zip in `tmp_path` (routes: metro `1` green `00A650` type 1, bus `24` type 3; trips: route 24 dir 0 → shapes A (3 trips) and B (1 trip); shapes A: 50 collinear points + one corner) → 2 features (1 metro, 1 bus 24 dir 0 using A), A simplified to 3 points, colours `#00A650` and `#888888` if empty. Also assert `zipfile.ZipFile.read` is never called (monkeypatch it to raise).
- [ ] **Step 2–4:** FAIL → implement → PASS. **Step 5:** Commit `feat: route shapes from static GTFS`.

### Task 7: HTTP server, metrics, wiring

**Files:** Create `mtl/server.py`, `mtl/metrics.py`, `mtl/__main__.py`, `tests/test_server.py`

**Interfaces:**
- Consumes: Tasks 2–6.
- Produces: `make_server(cfg, state) -> ThreadingHTTPServer`; `State` holds snapshots `metro, buses, events, shapes` and a `clock`. Routes (GET only, else 405):
  - `/health` → `{"ok": true}` always.
  - `/metrics` → Prometheus text: `mtl_feed_success_total{feed}`, `mtl_feed_failure_total{feed}`, `mtl_feed_last_success_timestamp_seconds{feed}`, `mtl_vehicles`, `mtl_http_requests_total{path}` (path ∈ known routes or `other`).
  - `/api/metro`, `/api/events?days=N` (default 14, 1..31, applies `window`), `/api/buses?routes=a,b` (applies `filter_routes`), `/api/shapes`.
  - `/map`, `/static/<file>` (Task 8 files; only names in an allow-list).
  - JSON: `application/json; charset=utf-8`, `ensure_ascii=False`, `Cache-Control: no-store` (except shapes). Unknown path → 404 JSON.
- `python -m mtl` starts four pollers (static GTFS one runs at start then every 24 h) and serves; SIGTERM shuts down cleanly. Logs: one start line with `repr(cfg)` (key hidden), access log off.

- [ ] **Step 1: Failing tests** (server on port 0 in a thread, snapshots pre-filled, no network):
  - `test_health_and_unavailable`: `/health` 200; `/api/metro` before data → `{"available": false}`.
  - `test_query_validation`: `routes=24,abc` → 400 `{"error":"bad routes"}`; 51 routes → 400; `days=0` and `days=32` and `days=x` → 400.
  - `test_buses_filter_and_events_window`: pre-filled data → filtered results.
  - `test_metrics_names`: body contains each metric name above with `feed="metro"`.
  - `test_shapes_etag`: second request with `If-None-Match` → 304.
  - `test_no_key_in_any_response`: config key `"sekret"`; no response body or header from any route contains it.
- [ ] **Step 2–4:** FAIL → implement → PASS. **Step 5:** Run the service for real: `STM_API_KEY` from `.env` via `uv run ... python -m mtl` (load with `python-dotenv` only in a local helper, never in `mtl/`), then `curl localhost:8080/api/metro`, `/api/buses | jq '.vehicles|length'` (>0), `/api/events?days=14 | jq '.events|length'`, `/api/shapes | jq '.features|length'` (>200) after the GTFS load; `ps` RSS under 400 MB during the load. **Step 6:** Commit `feat: mtl HTTP server and metrics`.

### Task 8: Map page

**Files:** Create `mtl/static/map.html`, `mtl/static/map.js`, `mtl/static/map.css`; vendor `maplibre-gl.js` + `maplibre-gl.css` at image build (Task 9), not committed.

**Interfaces:** Consumes `/api/metro`, `/api/buses`, `/api/shapes`.
- Behaviour: style `https://tiles.openfreemap.org/styles/dark`, centre (45.52, −73.62) zoom 11. Metro features always shown: colour = line colour when `normal`, `#e5484d` and dashed when `disrupted`, `#6b7394` when `unknown`; tooltip shows the message. Bus dots (circle radius 4, colour = route colour from shapes or `#f5f5f5`), refreshed every 30 s, label route number from zoom 13. Route filter: one text input "routes (e.g. 24, 80)"; empty = all buses and no bus lines; non-empty = only those buses plus their route lines; reflected in `?routes=` so Glance can embed a preset. Header strip: four metro dots + "updated N s ago". No inline scripts (CSP `default-src 'self'; img-src 'self' data: blob: https://tiles.openfreemap.org; connect-src 'self' https://tiles.openfreemap.org; worker-src blob:; style-src 'self' 'unsafe-inline'`), header set by the server for `/map`.
- [ ] **Step 1:** Add a server test `test_map_csp`: `/map` 200, HTML, has the CSP header above; `/static/../mtl/config.py` → 404.
- [ ] **Step 2:** Implement; check by hand in a browser against the live run from Task 7 (screenshot in the PR).
- [ ] **Step 3:** Commit `feat: bus and metro map`.

### Task 9: Image and CI

**Files:** Create `Dockerfile`, `.dockerignore`, `.github/workflows/ci.yaml`, `.github/workflows/build-image.yaml`

- [ ] **Step 1:** `Dockerfile`: `python:3.13-slim` pinned by digest; `pip install --no-cache-dir -r requirements.txt`; fetch MapLibre GL JS `5.x` (exact version) `dist/maplibre-gl.js` and `.css` from the npm tarball (`https://registry.npmjs.org/maplibre-gl/-/maplibre-gl-<v>.tgz`) and verify its `sha256` (pinned in the Dockerfile) into `mtl/static/`; copy `mtl/`; `USER 10001`; `ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1`; `CMD ["python","-m","mtl"]`. `.dockerignore`: `.env`, `venv/`, `data/`, `out.json`, `pipeline/`, `app/`, `.git`.
- [ ] **Step 2:** `ci.yaml` (PR + push): Python 3.13, `pip install -r requirements-dev.txt`, `pytest -q`. `build-image.yaml`: copy of Grove's (paths `Dockerfile, requirements*.txt, mtl/**, .github/workflows/build-image.yaml`), tag `ghcr.io/blacklotus89898/mtl:${{ github.sha }}`, push only on main.
- [ ] **Step 3:** Push branch, PR, CI green; merge; image built. The first push creates a private package: the user flips it to public (Grove precedent). Commit `ci: test and image workflows`.

### Task 10: Homelab onboarding (repo Homelab, PR)

**Files:** `apps/mtl/application.yaml` (sync-wave 1, copy of grove's), `services/mtl/{namespace,deployment,service,route,networkpolicy,observability,sealed-stm}.yaml`, `services/mtl/docs/index.md` + `mkdocs.yml`, `catalog/components/mtl.yaml`, `docs/ROADMAP.md` decision-log row. Follow `docs/guides/onboarding-a-service.md`.

- [ ] **Step 1:** Seal the key without printing it: `kubectl create secret generic mtl-stm -n mtl --from-literal=STM_API_KEY="$(grep ^STM_API_KEY= ~/dev/MTL-Events/.env | cut -d= -f2-)" --dry-run=client -o yaml | kubeseal --controller-name sealed-secrets-controller --controller-namespace sealed-secrets --format yaml > services/mtl/sealed-stm.yaml`; check the file holds only `encryptedData`.
- [ ] **Step 2:** Deployment: 1 replica, `Recreate` not needed (stateless; `RollingUpdate`), image `:<sha from Task 9>`, env `STM_API_KEY` from `mtl-stm`, `TZ=America/Toronto`; requests 50m/128Mi, limit 512Mi; `readOnlyRootFilesystem`, `runAsNonRoot`, uid 10001, seccomp RuntimeDefault, drop ALL; `/tmp` emptyDir `sizeLimit: 200Mi`; probes on `/health`. NetworkPolicy ingress-only like grove's (gateway, blackbox-exporter, vmagent). HTTPRoute `mtl.lab.home` in the service dir (grove pattern). `VMServiceScrape` + two `VMProbe`s (grove pattern). No AuthorizationPolicy (public LAN data, spec).
- [ ] **Step 3:** Validate: `kubectl apply --dry-run=server` on each file, kubeconform; PR; checks green; merge (ask the user first); watch `kubectl -n argocd get app mtl` → Synced/Healthy.
- [ ] **Step 4: Verify live:** `curl -sk https://mtl.lab.home/health`, `/api/metro` (`available: true` within 2 min), `/api/buses` vehicles > 0, `/api/shapes` features > 200 within 5 min, `/map` renders; `kubectl top pod -n mtl` < 512Mi after the GTFS load; `kubectl logs` contains no `apiKey`/key text (`grep -c` on the first 8 chars of the key run locally = 0).

### Task 11: Glance widgets (repo Homelab, PR + `hosts/glance/deploy.sh` run by the user)

**Files:** `hosts/glance/glance.yml`

- [ ] **Step 1: Home** (full column, after "Grove · today"): `custom-api` "Metro" from `https://mtl.lab.home/api/metro`, cache 2m — four dots + name, message under any disrupted line; `{{ if not (.JSON.Bool "available") }}` → "Metro status unavailable". Small column: "Next events" from `/api/events?days=3`, first 3, cache 30m.
- [ ] **Step 2: Montréal page:** full column top: `iframe` `https://mtl.lab.home/map`, height 560; metro card (same template as Home, larger); "Events · 14 days" `custom-api` list (title link, date, borough, cost; `collapse-after` 8). Keep Martlet Explore, news and MTL Blog. Add `Monitor` site `mtl` to the Platform monitor (`check-url: https://mtl.lab.home/health`) and a "mtl map" bookmark.
- [ ] **Step 3:** Check templates against the live service (`curl` the endpoints; Glance `config:validate` runs inside `deploy.sh`); PR; user runs `deploy.sh`; verify via `curl http://glance.home:8080/api/pages/montr%c3%a9al/content/` that metro, events and the iframe render; merge.
