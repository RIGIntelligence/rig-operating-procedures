"""scrapers/writer.py — Write PatternRecord list to Supabase rag_patterns table.

Idempotent: uses INSERT ... ON CONFLICT DO NOTHING keyed on (source, source_url).
When source_url is empty, falls back to (source, domain, archetype, keywords-hash).
"""
from __future__ import annotations

import hashlib
import json
import logging

from ..db import get_conn
from .models import PatternRecord

logger = logging.getLogger(__name__)

_INSERT_SQL = """
INSERT INTO rag_patterns
  (domain, archetype, keywords, source, source_url, license, stars, hints, content, keywords_tsv)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, to_tsvector('english', %s))
ON CONFLICT ON CONSTRAINT rag_patterns_source_url_uq DO UPDATE SET
    domain     = EXCLUDED.domain,
    archetype  = EXCLUDED.archetype,
    keywords   = EXCLUDED.keywords,
    hints      = EXCLUDED.hints,
    content    = EXCLUDED.content,
    keywords_tsv = EXCLUDED.keywords_tsv
"""


def write_patterns(records: list[PatternRecord]) -> int:
    """Upsert records into Supabase. Returns count inserted (0 if offline)."""
    conn = get_conn()
    if conn is None:
        logger.info("writer: DB unavailable — skipping Supabase write")
        return 0
    count = 0
    try:
        cur = conn.cursor()
        for rec in records:
            url = rec.source_url or ""
            if not url:
                # Synthetic URL to satisfy unique constraint
                kw_hash = hashlib.md5(json.dumps(sorted(rec.keywords)).encode()).hexdigest()[:8]
                url = f"synthetic://{rec.source}/{rec.archetype}/{kw_hash}"
            kw_text = " ".join(rec.keywords)
            cur.execute(_INSERT_SQL, (
                rec.domain,
                rec.archetype,
                rec.keywords,
                rec.source,
                url,
                rec.license or "",
                rec.stars,
                json.dumps(rec.hints),
                rec.content[:8000] if rec.content else "",
                kw_text,
            ))
            count += 1
        conn.commit()
    except Exception as exc:
        logger.error("writer: batch insert failed: %s", exc)
        conn.rollback()
    finally:
        conn.close()
    logger.info("writer: inserted %d patterns", count)
    return count


def count_patterns(source: str | None = None) -> int:
    """Return row count in rag_patterns (optionally filtered by source)."""
    conn = get_conn()
    if conn is None:
        return -1
    try:
        cur = conn.cursor()
        if source:
            cur.execute("SELECT COUNT(*) FROM rag_patterns WHERE source=%s", (source,))
        else:
            cur.execute("SELECT COUNT(*) FROM rag_patterns")
        row = cur.fetchone()
        return int(row[0]) if row else 0
    except Exception:
        return -1
    finally:
        conn.close()


def sync_static_corpus() -> int:
    """Convert static corpus.py PATTERNS and upsert them into Supabase.

    Each static pattern uses source='static' and a synthetic URL keyed on its id.
    Returns number of patterns upserted (0 if offline).
    """
    from ..rag.corpus import PATTERNS

    records = []
    for p in PATTERNS:
        kw_hash = hashlib.md5(p["id"].encode()).hexdigest()[:8]
        rec = PatternRecord(
            domain=p.get("domain", "generic"),
            archetype=p.get("archetype", "dashboard"),
            keywords=list(p.get("keywords", [])),
            source="static",
            source_url=f"synthetic://static/{p['id']}/{kw_hash}",
            license="internal",
            stars=0,
            hints=p.get("hints", {}),
            content=f"Static corpus pattern: {p['id']}. Domain: {p.get('domain')}. "
                    f"Archetype: {p.get('archetype')}. "
                    f"Keywords: {', '.join(p.get('keywords', [])[:10])}.",
        )
        records.append(rec)

    return write_patterns(records)


__all__ = ["write_patterns", "count_patterns", "sync_static_corpus"]
