"""recall/vault.py — In-memory doctrine vault + spec_lift context injector.

The vault is loaded once (lazy, cached). It exposes:
  get_doctrine_snippet(archetype, domain) -> str
    → a compact doctrine block relevant to the given build context,
      suitable for injection into spec_lift's system prompt.

Doctrine selection logic:
  - Always include Vehicle Card 2 (Apps as protagonist journey) — it's the
    foundational app-design doctrine.
  - Include the HERMES APPLICATION BUILD CARD when building any real app.
  - Include any card whose tags overlap with the requested domain/archetype.

The snippet is capped at ~2000 chars to keep the lifted spec_lift prompt
within cost cap.
"""
from __future__ import annotations

import logging
import re
from functools import lru_cache
from typing import Optional

from .parser import VaultDoc, load_all

logger = logging.getLogger(__name__)

_SNIPPET_MAX_CHARS = 2000

# Docs we always include in every spec_lift call (must-have doctrine)
_ALWAYS_INCLUDE_TITLES = {
    "Vehicle Card 2",  # Apps as protagonist journey
    "HERMES APPLICATION BUILD CARD",  # build methodology
}

# Tag → archetype mapping (for relevance scoring)
_TAG_TO_ARCHETYPE = {
    "Build Cards": ("dashboard", "datatable", "settings", "kanban", "auth"),
    "Software Development": ("dashboard", "datatable"),
    "Product Strategy": ("dashboard",),
    "Design Studio": ("auth", "settings"),
    "Authored Experience": None,  # always relevant
}


@lru_cache(maxsize=1)
def load_vault() -> list[VaultDoc]:
    """Load all vault docs (cached after first call)."""
    return load_all()


def _doc_is_always_relevant(doc: VaultDoc) -> bool:
    for sentinel in _ALWAYS_INCLUDE_TITLES:
        if sentinel.upper() in doc.title.upper():
            return True
    return False


def _extract_key_points(content: str, max_chars: int = 600) -> str:
    """Pull the most doctrine-dense lines from a doc body."""
    # Prefer blockquote lines (> ...) and bullet points
    priority_lines: list[str] = []
    regular_lines: list[str] = []
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped == "---":
            continue
        if stripped.startswith(">") or stripped.startswith("- **"):
            priority_lines.append(stripped)
        elif stripped.startswith("- ") or stripped.startswith("## ") or stripped.startswith("**"):
            regular_lines.append(stripped)
    combined = priority_lines + regular_lines
    snippet = ""
    for line in combined:
        if len(snippet) + len(line) + 1 > max_chars:
            break
        snippet += line + "\n"
    return snippet.strip()


def _fetch_db_chunks(conn, limit: int = 60) -> list[tuple]:
    """Fetch recall chunk content from the DB (chunks table).

    Degrade-safe: returns [] if the chunks table is absent (pre-migration) or any
    query error occurs — the caller then falls back to the file-backed vault so
    retrieval never crashes on an old schema. Each row is
    (content, ordinal, sensitivity, parent_id).
    """
    if conn is None:
        return []
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT content, ordinal, sensitivity, parent_id "
            "FROM chunks WHERE parent_kind='recall_vault' "
            "ORDER BY parent_id, ordinal LIMIT %s",
            (limit,),
        )
        return list(cur.fetchall() or [])
    except Exception as exc:  # missing table / pre-migration / driver error
        logger.debug("vault: DB chunk fetch failed (degrading to file vault): %s", exc)
        return []


def get_doctrine_snippet_db(
    conn,
    archetype: Optional[str] = None,
    domain: Optional[str] = None,
) -> str:
    """DB-backed doctrine snippet — answers from the chunks table, not local files.

    This closes the recall split-brain: after `recall.ingest.ingest_recall`, the
    doctrine context comes from the DB. Returns "" when conn is None, the chunks
    table is empty, or the table is absent (degrade-safe). The injected `conn`
    keeps it hermetically testable.
    """
    rows = _fetch_db_chunks(conn)
    if not rows:
        return ""
    query = f"{archetype or ''} {domain or ''}".lower()
    query_tokens = set(re.sub(r"[^a-z0-9 ]+", " ", query).split())

    # Rank chunks by keyword overlap with the build context; ties keep DB order.
    scored: list[tuple[int, int, str]] = []
    for content, ordinal, _sensitivity, _pid in rows:
        text = content or ""
        ctoks = set(re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split())
        overlap = len(ctoks & query_tokens) if query_tokens else 0
        scored.append((overlap, ordinal or 0, text))
    scored.sort(key=lambda t: (-t[0], t[1]))

    parts: list[str] = []
    used = 0
    for _overlap, _ordinal, text in scored:
        snippet = _extract_key_points(text, max_chars=_SNIPPET_MAX_CHARS // 3) or text
        if not snippet:
            continue
        if used + len(snippet) + 1 > _SNIPPET_MAX_CHARS:
            break
        parts.append(snippet)
        used += len(snippet) + 1
        if used >= _SNIPPET_MAX_CHARS:
            break
    return "\n\n".join(parts).strip()


def get_doctrine_snippet(
    archetype: Optional[str] = None,
    domain: Optional[str] = None,
    conn=None,
) -> str:
    """Return a compact doctrine block for injection into spec_lift.

    DB-FIRST (p2): when a DB connection is available and the chunks table has
    ingested recall content, the snippet is built from the DB (single source of
    truth). Falls back to the file-backed vault when the DB is unavailable, empty,
    or pre-migration — so retrieval never regresses on an old schema.

    Always includes app-design doctrine (Vehicle Card 2) + build methodology.
    Adds relevant cards based on archetype/domain if available.

    Returns empty string if both the DB and the file vault are empty.
    """
    # DB-first: prefer the ingested chunks (closes the split-brain).
    if conn is None:
        try:
            from ..db import get_conn
            conn = get_conn()
        except Exception:
            conn = None
    if conn is not None:
        try:
            db_snippet = get_doctrine_snippet_db(conn, archetype=archetype, domain=domain)
        finally:
            try:
                conn.close()
            except Exception:
                pass
        if db_snippet:
            return db_snippet

    docs = load_vault()
    if not docs:
        return ""

    selected: list[VaultDoc] = []
    seen_titles: set[str] = set()

    # Always-include docs first
    for doc in docs:
        if _doc_is_always_relevant(doc) and doc.title not in seen_titles:
            selected.append(doc)
            seen_titles.add(doc.title)

    # Relevance-based additions (cap at 2 extra docs)
    if archetype or domain:
        query = f"{archetype or ''} {domain or ''}".lower()
        query_tokens = set(re.sub(r"[^a-z0-9 ]+", " ", query).split())
        extras: list[tuple[float, VaultDoc]] = []
        for doc in docs:
            if doc.title in seen_titles:
                continue
            tag_tokens = set(
                re.sub(r"[^a-z0-9 ]+", " ", " ".join(doc.tags).lower()).split()
            )
            overlap = len(tag_tokens & query_tokens)
            if overlap > 0:
                extras.append((overlap, doc))
        extras.sort(key=lambda t: -t[0])
        for _, doc in extras[:2]:
            if doc.title not in seen_titles:
                selected.append(doc)
                seen_titles.add(doc.title)

    if not selected:
        return ""

    # Build the snippet
    per_doc_budget = _SNIPPET_MAX_CHARS // max(len(selected), 1)
    parts: list[str] = []
    for doc in selected:
        excerpt = _extract_key_points(doc.content, max_chars=per_doc_budget)
        if excerpt:
            parts.append(f"### {doc.title}\n{excerpt}")

    return "\n\n".join(parts)


__all__ = ["load_vault", "get_doctrine_snippet", "get_doctrine_snippet_db"]
