"""Merge several upstreams into one feed; one broken upstream does not break the rest."""

from __future__ import annotations

import logging
import re
import unicodedata
from collections.abc import Callable
from urllib.parse import urlparse

logger = logging.getLogger("mtl")

UA = {"User-Agent": "mtl/1.0"}
MONTREAL_RE = re.compile(r"\bmontr[eé]al\b", re.I)
_BAD_CHARS = re.compile(r"[\\\s\x00-\x1f\x7f]")


def safe_https(u) -> str | None:
    """The URL if it is a plain https link without credentials, else None."""
    if not isinstance(u, str):
        return None
    u = u.strip()
    if not u or _BAD_CHARS.search(u):
        return None
    try:
        p = urlparse(u)
        host = p.hostname
    except ValueError:
        return None
    if p.scheme != "https" or p.username is not None or p.password is not None or not host:
        return None
    return u


def norm(s: str) -> str:
    """Comparison key: no accents, case, punctuation or emoji."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[\W_]+", " ", s.lower()).strip()


class Collector:
    """Runs every source; a failed one answers with its last good items."""

    def __init__(self, sources: dict[str, Callable[[], list[dict]]]) -> None:
        self._sources = sources
        self._last: dict[str, list[dict]] = {}

    def collect(self) -> tuple[list[dict], list[dict]]:
        items: list[dict] = []
        status: list[dict] = []
        for name, fetch in self._sources.items():
            ok = True
            try:
                self._last[name] = fetch()
            except Exception as exc:
                ok = False
                logger.warning("source=%s error=%s", name, type(exc).__name__)
            got = self._last.get(name, [])
            items += got
            status.append({"name": name, "ok": ok, "count": len(got)})
        if not any(s["ok"] for s in status):
            raise RuntimeError("every source failed")
        return items, status
