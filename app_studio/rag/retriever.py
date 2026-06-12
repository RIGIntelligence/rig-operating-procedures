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


def _stem(word: str) -> str:
    """Lightweight suffix stemmer to reduce plural/gerund/noun form collisions.
    Handles the most common English inflections that appear in spec text and corpus keywords.
    Deterministic: same input → same output (no ML, no randomness).
    """
    if len(word) < 5:
        return word
    # Common derivational suffixes (longest-match first)
    if word.endswith("ations") and len(word) > 8:
        return word[:-6] + "ate"
    if word.endswith("ation") and len(word) > 7:
        return word[:-5] + "ate"
    if word.endswith("ments") and len(word) > 8:
        return word[:-5]
    if word.endswith("ment") and len(word) > 7:
        return word[:-4]
    if word.endswith("ing") and len(word) > 6:
        return word[:-3]
    if word.endswith("ies") and len(word) > 5:
        return word[:-3] + "y"
    if word.endswith("ves") and len(word) > 5:
        return word[:-3] + "f"
    if word.endswith("ers") and len(word) > 6:
        return word[:-1]
    if word.endswith("es") and len(word) > 5:
        return word[:-2]
    if word.endswith("s") and len(word) > 4:
        return word[:-1]
    return word


def _tokenize(text: str) -> set[str]:
    """Lowercase-split text into stemmed word tokens, dropping short stop-words."""
    tokens = re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split()
    stop = {"a", "an", "the", "in", "of", "and", "or", "for", "to", "with",
            "on", "at", "by", "up", "is", "as", "its", "my", "our", "i"}
    return {_stem(t) for t in tokens if len(t) >= 3 and t not in stop}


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


# Marker exceptions Postgres raises when the status column is absent. We match on
# message text because the exact psycopg2 error class is not imported here.
_MISSING_STATUS_HINTS = ("status", "does not exist")


def _looks_like_missing_status(exc: Exception) -> bool:
    msg = str(exc).lower()
    return all(h in msg for h in _MISSING_STATUS_HINTS)


def _run_promoted_query(cur, tsquery_str: Optional[str], archetype: Optional[str]) -> list:
    """Run the rag_patterns SELECT filtered to status='promoted'.

    Degrade-safe: if the DB rejects the query because the status column does not
    exist yet (pre-migration), retry the SAME query WITHOUT the status predicate
    so retrieval keeps working on an old schema instead of crashing.
    """
    def _exec(with_status: bool):
        status_clause = "status = 'promoted'"
        if tsquery_str and archetype:
            where = f"archetype=%s AND keywords_tsv @@ to_tsquery('english', %s)"
            if with_status:
                where = f"{status_clause} AND {where}"
            cur.execute(
                "SELECT domain, archetype, keywords, hints, "
                "       ts_rank(keywords_tsv, to_tsquery('english', %s)) as rank "
                f"FROM rag_patterns WHERE {where} "
                "ORDER BY rank DESC LIMIT 30",
                (tsquery_str, archetype, tsquery_str),
            )
        elif tsquery_str:
            where = "keywords_tsv @@ to_tsquery('english', %s)"
            if with_status:
                where = f"{status_clause} AND {where}"
            cur.execute(
                "SELECT domain, archetype, keywords, hints, "
                "       ts_rank(keywords_tsv, to_tsquery('english', %s)) as rank "
                f"FROM rag_patterns WHERE {where} "
                "ORDER BY rank DESC LIMIT 50",
                (tsquery_str, tsquery_str),
            )
        elif archetype:
            where = "archetype=%s"
            if with_status:
                where = f"{status_clause} AND {where}"
            cur.execute(
                "SELECT domain, archetype, keywords, hints, 0.0 as rank "
                f"FROM rag_patterns WHERE {where} LIMIT 50",
                (archetype,),
            )
        else:
            where = status_clause if with_status else "TRUE"
            cur.execute(
                "SELECT domain, archetype, keywords, hints, 0.0 as rank "
                f"FROM rag_patterns WHERE {where} LIMIT 100"
            )
        return cur.fetchall()

    try:
        return _exec(with_status=True)
    except Exception as exc:
        if _looks_like_missing_status(exc):
            # Pre-migration DB: the promotion gate cannot be enforced. Rather than
            # leak unfiltered (potentially un-promoted) rows, degrade to the empty
            # set and let the static corpus floor carry retrieval. No crash.
            logger.warning(
                "retriever: status column absent (pre-migration) — "
                "skipping DB augmentation, relying on static corpus floor"
            )
            return []
        # Any other error propagates to the caller's broad handler -> [].
        raise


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

            # status='promoted' gate: staged / candidate / rejected / deprecated
            # rows are INVISIBLE to retrieval. _run_promoted_query degrades safely
            # to an unfiltered query if the status column does not exist yet
            # (pre-migration DB), so retrieval never crashes on an old schema.
            rows = _run_promoted_query(cur, tsquery_str, archetype)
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
    # Separate fallback tiers:
    #   weak_fallback — scored > 0 but domain=="generic" or tiny keyword list;
    #                   never displaces a real specific-domain match.
    #   generic_zero  — first arch-matching "generic" domain pattern (even at zero score).
    #   any_zero      — first arch-matching pattern of any domain (absolute last resort).
    weak_fallback: dict | None = None
    generic_zero: dict | None = None
    any_zero: dict | None = None

    for p, score in ordered:
        domain = p.get("domain", "")
        # Track arch-matching fallbacks for the zero-score case
        if any_zero is None:
            any_zero = p
        if generic_zero is None and domain == "generic":
            generic_zero = p

        if score > 0:
            keywords = p.get("keywords", [])
            # "generic" domain and single-keyword patterns are last-resort fallbacks only;
            # never let them displace a real specific-domain match.
            if domain == "generic" or len(keywords) < 2:
                if weak_fallback is None:
                    weak_fallback = p
                continue
            if domain not in seen_domains:
                seen_domains.add(domain)
                results.append(p)
                if len(results) >= top_k:
                    return results

    if not results:
        # Priority: scored generic > generic zero-score > any scored fallback > any zero-score
        fallback = weak_fallback or generic_zero or any_zero
        if fallback is not None:
            results.append(fallback)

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
