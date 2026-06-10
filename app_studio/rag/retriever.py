"""retriever.py — Keyword-scored domain pattern retrieval.

Given a query string (spec text + page descriptions) and an optional
archetype filter, returns the best matching domain hints from corpus.py.

Algorithm: TF-style keyword overlap scoring.
  score(pattern, query) = |pattern.keywords ∩ query_tokens| / len(pattern.keywords)

Ties broken by: archetype_match > pattern order in corpus.

Deterministic: same inputs → same output. No external deps, no embeddings.

Supabase upgrade: when JIB_DATABASE_URL is set and rag_patterns table has rows,
additional patterns are fetched and merged into the ranking pool. The static
corpus is ALWAYS the floor — it never drops out.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

import logging
import re
from typing import Optional

from .corpus import PATTERNS

logger = logging.getLogger(__name__)


def _tokenize(text: str) -> set[str]:
    """Lowercase-split text into word tokens, dropping short stop-words."""
    tokens = re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split()
    stop = {"a", "an", "the", "in", "of", "and", "or", "for", "to", "with",
            "on", "at", "by", "up", "is", "as", "its", "my", "our", "i"}
    return {t for t in tokens if len(t) >= 3 and t not in stop}


def _score(pattern: dict, query_tokens: set[str]) -> float:
    """Overlap score in [0, 1]. Patterns with 0 keywords score 0 (generic fallback)."""
    keywords = pattern.get("keywords", [])
    if not keywords:
        return 0.0
    kw_tokens = set()
    for kw in keywords:
        kw_tokens.update(_tokenize(kw))
    if not kw_tokens:
        return 0.0
    overlap = len(kw_tokens & query_tokens)
    return overlap / len(kw_tokens)


def _fetch_supabase_patterns(archetype: Optional[str], query_tokens: Optional[set] = None) -> list[dict]:
    """Fetch patterns from Supabase rag_patterns (returns [] if offline).

    When query_tokens provided, uses full-text search (keywords_tsv) for relevance.
    Always includes the archetype-filtered pool when archetype is specified.
    """
    try:
        from ..db import get_conn
        conn = get_conn()
        if conn is None:
            return []
        try:
            import json as _json
            cur = conn.cursor()
            # Build tsquery from query tokens for full-text relevance (optional)
            tsquery_str = None
            if query_tokens:
                safe_tokens = [t for t in query_tokens if t.isalpha() and len(t) >= 3]
                if safe_tokens:
                    tsquery_str = " | ".join(safe_tokens[:10])

            if tsquery_str and archetype:
                cur.execute(
                    "SELECT domain, archetype, keywords, hints, "
                    "       ts_rank(keywords_tsv, to_tsquery('english', %s)) as rank "
                    "FROM rag_patterns "
                    "WHERE archetype=%s AND keywords_tsv @@ to_tsquery('english', %s) "
                    "ORDER BY rank DESC LIMIT 30",
                    (tsquery_str, archetype, tsquery_str),
                )
            elif tsquery_str:
                cur.execute(
                    "SELECT domain, archetype, keywords, hints, "
                    "       ts_rank(keywords_tsv, to_tsquery('english', %s)) as rank "
                    "FROM rag_patterns "
                    "WHERE keywords_tsv @@ to_tsquery('english', %s) "
                    "ORDER BY rank DESC LIMIT 50",
                    (tsquery_str, tsquery_str),
                )
            elif archetype:
                cur.execute(
                    "SELECT domain, archetype, keywords, hints, 0.0 as rank "
                    "FROM rag_patterns WHERE archetype=%s LIMIT 50",
                    (archetype,),
                )
            else:
                cur.execute(
                    "SELECT domain, archetype, keywords, hints, 0.0 as rank "
                    "FROM rag_patterns LIMIT 100"
                )
            rows = cur.fetchall()
            result: list[dict] = []
            for domain, arch, keywords, hints, _rank in rows:
                h = hints if isinstance(hints, dict) else (_json.loads(hints) if hints else {})
                result.append({
                    "domain": domain,
                    "archetype": arch or "dashboard",
                    "keywords": list(keywords or []),
                    "hints": h,
                    "_source": "supabase",
                    "_rank": float(_rank or 0),
                })
            return result
        finally:
            conn.close()
    except Exception as exc:
        logger.debug("retriever: supabase fetch failed: %s", exc)
        return []


def _pick_top_patterns(
    all_patterns: list[dict],
    query_tokens: set[str],
    archetype: Optional[str],
    top_k: int,
) -> list[dict]:
    """Rank all_patterns and return up to top_k best unique-domain matches."""
    if archetype is not None:
        arch_pool = [p for p in all_patterns if p.get("archetype") == archetype]
        other_pool = [p for p in all_patterns if p.get("archetype") != archetype]
    else:
        arch_pool = list(all_patterns)
        other_pool = []

    def _rank(pool: list[dict]) -> list[tuple[int, dict, float]]:
        return sorted(
            [(idx, p, _score(p, query_tokens)) for idx, p in enumerate(pool)],
            key=lambda t: (-t[2], t[0]),
        )

    arch_ranked = _rank(arch_pool)
    other_ranked = _rank(other_pool)

    # Arch-matching first, then cross-archetype
    ordered: list[tuple[dict, float]] = [(p, s) for _, p, s in arch_ranked] + [
        (p, s) for _, p, s in other_ranked
    ]

    results: list[dict] = []
    seen_domains: set[str] = set()
    for p, score in ordered:
        if score > 0:
            domain = p.get("domain", "")
            if domain not in seen_domains:
                seen_domains.add(domain)
                results.append(p)
                if len(results) >= top_k:
                    return results

    # Generic fallback if nothing scored
    if not results:
        for p, _ in ordered:
            if p.get("domain") == "generic":
                results.append(p)
                break

    return results


def retrieve_domain_hints(
    query: str,
    archetype: Optional[str] = None,
    top_k: int = 1,
    use_supabase: bool = True,
) -> dict:
    """Return the best-matching domain hints for the given query (single-result interface).

    For multiple diverse results use retrieve_top_k_hints().

    Returns
    -------
    dict
        Merged hints dict from the top pattern. Empty dict if no match.
        Keys: stat_labels, stat_icons, recent_title, recent_columns,
              table_entity, table_columns, form_fields, row_actions,
              search_placeholder, empty_message, domain (the domain label).
    """
    results = retrieve_top_k_hints(query, archetype=archetype, top_k=1, use_supabase=use_supabase)
    return results[0] if results else {}


def retrieve_top_k_hints(
    query: str,
    archetype: Optional[str] = None,
    top_k: int = 3,
    use_supabase: bool = True,
) -> list[dict]:
    """Return up to top_k best-matching domain hint dicts (diverse domains).

    Parameters
    ----------
    query:
        Free-text description — typically spec_text + page title + description.
    archetype:
        Optional archetype filter.
    top_k:
        Maximum number of distinct-domain patterns to return.
    use_supabase:
        Whether to augment the static corpus with Supabase patterns.

    Returns
    -------
    list[dict]
        Up to top_k hint dicts, each enriched with "domain" key.
        Empty list if nothing scores and no generic fallback.
    """
    query_tokens = _tokenize(query)

    all_patterns = list(PATTERNS)
    if use_supabase:
        supabase_patterns = _fetch_supabase_patterns(archetype, query_tokens)
        if supabase_patterns:
            logger.debug("retriever: merged %d Supabase patterns", len(supabase_patterns))
            all_patterns = all_patterns + supabase_patterns

    top_patterns = _pick_top_patterns(all_patterns, query_tokens, archetype, top_k)

    results = []
    for p in top_patterns:
        hints = dict(p.get("hints", {}))
        hints["domain"] = p.get("domain", "generic")
        results.append(hints)
    return results


__all__ = ["retrieve_domain_hints", "retrieve_top_k_hints"]
