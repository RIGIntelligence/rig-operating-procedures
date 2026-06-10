"""retriever.py — Keyword-scored domain pattern retrieval.

Given a query string (spec text + page descriptions) and an optional
archetype filter, returns the best matching domain hints from corpus.py.

Algorithm: TF-style keyword overlap scoring.
  score(pattern, query) = |pattern.keywords ∩ query_tokens| / len(pattern.keywords)

Ties broken by: archetype_match > pattern order in corpus.

Deterministic: same inputs → same output. No external deps, no embeddings.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

import re
from typing import Optional

from .corpus import PATTERNS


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


def retrieve_domain_hints(
    query: str,
    archetype: Optional[str] = None,
    top_k: int = 1,
) -> dict:
    """Return the best-matching domain hints for the given query.

    Parameters
    ----------
    query:
        Free-text description — typically spec_text + page title + description.
    archetype:
        Optional archetype filter (e.g. "dashboard", "datatable"). When set,
        patterns whose archetype doesn't match are penalised but not excluded
        (they can still win if they score higher than same-archetype patterns).
    top_k:
        Number of top patterns to merge (currently only 1 is used).

    Returns
    -------
    dict
        Merged hints dict from the top pattern.  Empty dict if no pattern
        scores above 0 AND no generic fallback matches the archetype.
        Keys: stat_labels, stat_icons, recent_title, recent_columns,
              table_entity, table_columns, form_fields, row_actions,
              search_placeholder, empty_message, domain (the domain label).
    """
    query_tokens = _tokenize(query)

    # When archetype is specified, rank ONLY matching patterns first.
    # This makes archetype a hard filter, not a soft boost — prevents a datatable
    # pattern with fewer-but-precise keywords outscoring a dashboard pattern.
    if archetype is not None:
        arch_pool = [p for p in PATTERNS if p.get("archetype") == archetype]
        other_pool = [p for p in PATTERNS if p.get("archetype") != archetype]
    else:
        arch_pool = list(PATTERNS)
        other_pool = []

    def _rank(pool: list[dict]) -> list[tuple[float, int, dict]]:
        return sorted(
            [(idx, p, _score(p, query_tokens)) for idx, p in enumerate(pool)],
            key=lambda t: (-t[2], t[0]),
        )

    arch_ranked = _rank(arch_pool)

    # Take the best archetype-matching pattern (score > 0); fall back to generic
    # within the same archetype; last resort: cross-archetype.
    best_pattern: dict | None = None
    if arch_ranked and arch_ranked[0][2] > 0:
        best_pattern = arch_ranked[0][1]
    else:
        # No domain matched in the archetype pool — use the generic fallback
        for _, p, _ in arch_ranked:
            if p.get("domain") == "generic":
                best_pattern = p
                break
        # If still None, fall through to cross-archetype scoring
        if best_pattern is None and other_pool:
            other_ranked = _rank(other_pool)
            if other_ranked and other_ranked[0][2] > 0:
                best_pattern = other_ranked[0][1]

    if best_pattern is None:
        return {}

    hints = dict(best_pattern.get("hints", {}))
    hints["domain"] = best_pattern.get("domain", "generic")
    return hints


__all__ = ["retrieve_domain_hints"]
