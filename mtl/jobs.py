"""Open tech jobs: the Simplify new-grad list and a watchlist of company boards."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from functools import partial

from mtl.config import TZ
from mtl.sources import MONTREAL_RE, UA, Collector, norm, safe_https

TIMEOUT = 45
SIMPLIFY = "https://raw.githubusercontent.com/SimplifyJobs/New-Grad-Positions/dev/.github/scripts/listings.json"
GREENHOUSE = "https://boards-api.greenhouse.io/v1/boards/{}/jobs"
ASHBY = "https://api.ashbyhq.com/posting-api/job-board/{}"

# Boards with jobs in Canada on 2026-12-16: name -> (API, board id).
BOARDS = {
    "1Password": (ASHBY, "1password"),
    "Affirm": (GREENHOUSE, "affirm"),
    "ClickHouse": (ASHBY, "clickhouse"),
    "Cohere": (ASHBY, "cohere"),
    "Databricks": (GREENHOUSE, "databricks"),
    "Deepgram": (ASHBY, "deepgram"),
    "Dropbox": (GREENHOUSE, "dropbox"),
    "Elastic": (GREENHOUSE, "elastic"),
    "Faire": (GREENHOUSE, "faire"),
    "GitLab": (GREENHOUSE, "gitlab"),
    "Grafana Labs": (GREENHOUSE, "grafanalabs"),
    "Instacart": (GREENHOUSE, "instacart"),
    "MongoDB": (GREENHOUSE, "mongodb"),
    "Okta": (GREENHOUSE, "okta"),
    "Pinterest": (GREENHOUSE, "pinterest"),
    "Ramp": (ASHBY, "ramp"),
    "Reddit": (GREENHOUSE, "reddit"),
    "Samsara": (GREENHOUSE, "samsara"),
    "Sentry": (ASHBY, "sentry"),
    "Stripe": (GREENHOUSE, "stripe"),
    "Tailscale": (GREENHOUSE, "tailscale"),
    "Temporal": (ASHBY, "temporal"),
    "Twilio": (GREENHOUSE, "twilio"),
    "Wealthsimple": (ASHBY, "wealthsimple"),
}

_CANADA = re.compile(
    r"\b(canada|canadian|montr[eé]al|qu[eé]bec|ontario|toronto|ottawa|waterloo|vancouver|calgary|edmonton|"
    r"winnipeg|halifax|british columbia|alberta|manitoba|nova scotia|new brunswick)\b|, ?(QC|ON|BC|AB|MB|NS|NB|SK)\b",
    re.I)
_OPEN = re.compile(r"\b(north america|americas|amer|worldwide|anywhere|global(ly)?)\b", re.I)
_REMOTE = re.compile(r"\b(remote|t[eé]l[eé]travail|distributed|home[- ]based)\b", re.I)

_NOT_TECH = re.compile(
    r"\b(sales|account|customer success|marketing|recruit\w*|talent|legal|counsel|finance|business development|"
    r"solutions? consultant|partner(ship)?s?|mechanical|electrical|civil|chemical|manufacturing|annotation)\b", re.I)
_WHO = (r"(engineer(ing)?|developer|d[eé]veloppeu(r|se)|programmer|programmeu(r|se)|ing[eé]nieure?|architect|"
        r"administrator|analyst|scientist|researcher|specialist)")
_INFRA = re.compile(
    r"\b(sre|site reliability|devops|devsecops|kubernetes|platform|infrastructure|cloud|reliability|"
    r"production|systems?|network|security)\b", re.I)
_DATA = re.compile(r"\b(machine learning|reinforcement learning|data science|deep learning|ml|mlops|ai|llm|nlp|data|computer vision|research|"
                   r"applied|intelligence artificielle|donn[eé]es)\b", re.I)
_SOFT = re.compile(r"\b(software|logiciels?|swe|sde|member of technical staff|full[- ]?stack|back[- ]?end|front[- ]?end|"
                   r"firmware|embedded|mobile|ios|android|web|product engineer|qa|forward deployed)\b", re.I)
_DEV = re.compile(r"\b(developer|d[eé]veloppeu(r|se)|programmer|programmeu(r|se))\b", re.I)
_ENGISH = re.compile(rf"\b{_WHO}\b|\b(sre|swe|sde|devops|data science|member of technical staff)\b", re.I)

_JUNIOR = re.compile(r"\b(junior|jr|new ?grad(uate)?s?|early career|entry[- ]level|university grad\w*)\b", re.I)
_INTERN = re.compile(r"\b(intern|internship|co-?op|stage|stagiaire|apprentice\w*)\b", re.I)
_SENIOR = re.compile(r"\b(senior|sr|staff|principal|lead|manager|director|head|vp|vice president|chief|fellow|"
                     r"distinguished|iv|s[eé]nior|gestionnaire|directeur|directrice|chef)\b", re.I)


def classify(title: str) -> tuple[str, str]:
    """(software | infra | data | other, intern | entry-mid | senior), from the title only."""
    role = "other"
    if _ENGISH.search(title) and not _NOT_TECH.search(title):
        if _DATA.search(title):
            role = "data"
        elif _SOFT.search(title) and not re.search(r"\b(sre|site reliability|devops)\b", title, re.I):
            role = "software"
        elif _DEV.search(title):
            role = "software"
        elif _INFRA.search(title):
            role = "infra"
    plain = re.sub(r"member of technical staff", "", title, flags=re.I)
    if _INTERN.search(plain):
        return role, "intern"
    return role, "senior" if _SENIOR.search(plain) and not _JUNIOR.search(plain) else "entry-mid"


def in_canada(locations: list[str]) -> bool:
    return any(_CANADA.search(x) for x in locations)


def regions(locations: list[str], remote: bool = False) -> list[str]:
    """Remote means someone in Canada can take it; "Remote in USA" is elsewhere."""
    out = set()
    for loc in locations or ["Remote" if remote else ""]:
        hit = False
        if MONTREAL_RE.search(loc):
            out.add("montreal")
            hit = True
        if remote or _REMOTE.search(loc):
            rest = re.sub(r"[\W_]+", "", _REMOTE.sub("", loc))
            if not rest or _CANADA.search(loc) or _OPEN.search(loc):
                out.add("remote")
                hit = True
        if not hit:
            out.add("elsewhere")
    return [r for r in ("montreal", "remote", "elsewhere") if r in out]


def _day(v) -> str | None:
    try:
        if isinstance(v, (int, float)):
            return datetime.fromtimestamp(v, timezone.utc).astimezone(TZ).date().isoformat()
        return datetime.fromisoformat(v).astimezone(TZ).date().isoformat()
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def _item(company, title, locations, posted, url, source, remote=False) -> dict | None:
    url, title = safe_https(url), " ".join(str(title or "").split())
    if not (url and title and company and posted):
        return None
    locations = list(dict.fromkeys(x.strip() for x in locations if isinstance(x, str) and x.strip()))
    role, level = classify(title)
    return {"company": str(company), "title": title, "locations": locations, "regions": regions(locations, remote),
            "posted": posted, "url": url, "source": source, "role": role, "level": level}


def simplify_items(data) -> list[dict]:
    if not isinstance(data, list):
        raise ValueError("unexpected Simplify data")
    out = [_item(r.get("company_name"), r.get("title"), r.get("locations") or [], _day(r.get("date_posted")),
                 r.get("url"), "Simplify")
           for r in data if isinstance(r, dict) and r.get("active") and r.get("is_visible")]
    return [j for j in out if j]


def greenhouse_items(data: dict, company: str) -> list[dict]:
    out = []
    for r in data["jobs"]:
        loc = (r.get("location") or {}).get("name") or ""
        out.append(_item(company, r.get("title"), re.split(r"[;|]", loc),
                         _day(r.get("first_published") or r.get("updated_at")), r.get("absolute_url"), f"{company} board"))
    return [j for j in out if j and _reachable(j)]


def ashby_items(data: dict, company: str) -> list[dict]:
    out = []
    for r in data["jobs"]:
        if r.get("isListed") is False:
            continue
        locs = [r.get("location"), *(x.get("location") for x in r.get("secondaryLocations") or [])]
        out.append(_item(company, r.get("title"), locs, _day(r.get("publishedAt")), r.get("jobUrl"),
                         f"{company} board", remote=r.get("workplaceType") == "Remote"))
    return [j for j in out if j and _reachable(j)]


def _reachable(j: dict) -> bool:
    return in_canada(j["locations"]) or j["regions"] != ["elsewhere"]


def _job_id(url: str) -> str | None:
    ids = re.findall(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}|(?<!\d)\d{6,}(?!\d)", url)
    return ids[-1] if ids else None


def merge(items: list[dict]) -> list[dict]:
    """Newest first. Same company and job id, or same company, title and places, is one job."""
    seen, out = set(), []
    for j in items:
        company, jid = norm(j["company"]), _job_id(j["url"])
        keys = {(company, norm(j["title"]), tuple(sorted(j["locations"])))}
        if jid:
            keys.add((company, jid))
        if not keys & seen:
            out.append(j)
        seen |= keys
    out.sort(key=lambda j: (j["company"].lower(), j["title"]))
    out.sort(key=lambda j: j["posted"], reverse=True)
    return out


def default_view(view: dict) -> dict:
    """Software, infrastructure and data jobs at entry to mid level."""
    if "jobs" not in view:
        return view
    return {**view, "jobs": [j for j in view["jobs"] if j["role"] != "other" and j["level"] == "entry-mid"]}


class JobsFeed:
    def __init__(self, session) -> None:
        self._s = session
        # Boards first: their record wins over the Simplify copy.
        self._collector = Collector({
            **{name: partial(self._board, name, api, board) for name, (api, board) in BOARDS.items()},
            "Simplify": lambda: simplify_items(self._json(SIMPLIFY)),
        })

    def _json(self, url: str):
        r = self._s.get(url, timeout=TIMEOUT, headers=UA)
        r.raise_for_status()
        return r.json()

    def _board(self, name: str, api: str, board: str) -> list[dict]:
        parse = ashby_items if api == ASHBY else greenhouse_items
        return parse(self._json(api.format(board)), name)

    def fetch(self) -> dict:
        items, status = self._collector.collect()
        return {"jobs": merge(items), "sources": status}
