# MTL-Events

## Completion
- The new `mtl` service (metro, bus, events) lives in `mtl/`; run tests with `uv run --python 3.13 --with-requirements requirements-dev.txt pytest -q`. `pipeline/` and `app/` are legacy scripts, kept for reference.
- [ ] quebec -- good, same as mtl, need metro and bus info then
- [ ] ticketmaster -- api pain
- [ ] eventbrite -- broken
- [ ] db
- [ ] streamlit
- [ ] map
- [ ] filter, tags and pricing
- [ ] AI, ML

## Folder

├── data/
│   └── events.db                  # SQLite database file (gitignored)
├── pipeline/
│   ├── __init__.py
│   ├── sources/
│   │   ├── __init__.py
│   │   ├── donnees_quebec.py      # fetch + normalize from Données Québec API
│   │   ├── eventbrite.py          # fetch + normalize from Eventbrite API
│   │   ├── ticketmaster.py
│   │   └── mtlblog_scraper.py
│   ├── normalize.py               # shared normalization logic (dates, schema mapping)
│   ├── categorize.py               # rule-based + LLM categorization
│   ├── pricing.py                  # price tier extraction
│   ├── dedup.py                    # deduplication logic
│   ├── db.py                       # SQLite connection, schema creation, insert/upsert helpers
│   └── run.py                      # orchestrates: fetch all sources -> normalize -> categorize -> dedup -> write to db
├── app/
│   ├── streamlit_app.py            # main Streamlit entrypoint
│   ├── map_view.py                 # map rendering component (streamlit-folium)
│   ├── filters.py                  # sidebar filter widgets
│   └── queries.py                  # SQL queries used by the app (read-only)
├── tests/
│   ├── test_normalize.py
│   ├── test_categorize.py
│   ├── test_pricing.py
│   └── test_dedup.py
├── config.py                       # taxonomy lists, price thresholds, API keys via env vars
├── schema.sql                      # SQLite schema definition (CREATE TABLE statements)
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md

