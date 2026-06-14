"""scrapers/registry.py — corpus source registry.

Single source of truth for which corpus sources exist and how each one runs,
replacing the four near-identical hardcoded ``if "<name>" in sources`` blocks in
the CLI and the duplicated source list in ``corpus status``.

Each source is a CorpusSource with a ``run`` callable that, given the parsed CLI
args, returns a per-source result dict. The callables lazily import their heavy
scraper modules so importing this registry stays cheap and offline-safe.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class CorpusSource:
    name: str
    run: Callable  # (args) -> dict   per-source result
    help: str = ""


def _run_static(args) -> dict:
    from ..db import is_available
    from ..scrapers.writer import sync_static_corpus, count_patterns
    if not is_available():
        return {"status": "offline", "count": 0}
    n = sync_static_corpus()
    return {"status": "ok", "upserted": n, "total": count_patterns("static")}


def _run_recall(args) -> dict:
    """Ingest the Recall export into recall_vault + chunks (p2 DB read path).

    Uses the injected get_conn() connection and content_hash dedup so re-running is
    idempotent. Embeddings are disabled by default (no network); a provider can be
    wired in later. Falls back to the legacy file→recall_vault sync only when the
    chunks ingest path is unavailable.
    """
    from ..db import get_conn
    from ..recall.ingest import ingest_recall
    from ..recall.sync import count_in_db
    conn = get_conn()
    if conn is None:
        return {"status": "offline", "count": 0}
    try:
        result = ingest_recall(conn=conn, embed=None)
    finally:
        try:
            conn.close()
        except Exception:
            pass
    return {
        "status": "ok",
        "docs": result["docs"],
        "chunks": result["chunks"],
        "skipped_unchanged": result["skipped_unchanged"],
        "total": count_in_db(),
    }


def _run_shadcn(args) -> dict:
    from ..db import is_available
    from ..scrapers.writer import write_patterns, count_patterns
    try:
        from ..scrapers.shadcn import scrape_all as shadcn_all
        records = shadcn_all()
        if is_available():
            n = write_patterns(records)
            return {"status": "ok", "inserted": n, "total": count_patterns("shadcn")}
        return {"status": "offline", "scraped": len(records)}
    except Exception as exc:  # keep one source's failure from sinking the batch
        return {"status": "error", "error": str(exc)}


def _run_github(args) -> dict:
    from ..db import is_available
    from ..scrapers.writer import write_patterns, count_patterns
    try:
        from ..scrapers.github import scrape_all as github_all
        archetypes = [
            a.strip() for a in (getattr(args, "archetypes", "") or "").split(",")
            if a.strip()
        ] or None
        records = github_all(archetypes=archetypes)
        if is_available():
            n = write_patterns(records)
            return {"status": "ok", "inserted": n, "total": count_patterns("github")}
        return {"status": "offline", "scraped": len(records)}
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


# Ordered registry. Order is the build order when multiple sources are requested.
CORPUS_SOURCES: dict[str, CorpusSource] = {
    "static": CorpusSource("static", _run_static, "Static corpus.py PATTERNS"),
    "recall": CorpusSource("recall", _run_recall, "Recall vault docs"),
    "shadcn": CorpusSource("shadcn", _run_shadcn, "shadcn/ui registry scraper"),
    "github": CorpusSource("github", _run_github, "GitHub TSX scraper (slow)"),
}


def source_names() -> list[str]:
    """Registered source names, in build order."""
    return list(CORPUS_SOURCES.keys())


def get_source(name: str) -> CorpusSource | None:
    return CORPUS_SOURCES.get(name)


__all__ = ["CorpusSource", "CORPUS_SOURCES", "source_names", "get_source"]
