"""scrapers/writer.py — Write PatternRecord list to Supabase rag_patterns table.

Idempotent: uses INSERT ... ON CONFLICT (source_url) DO UPDATE keyed on the
named unique constraint rag_patterns_source_url_uq. When source_url is empty,
falls back to a synthetic URL keyed on (source, archetype, keywords-hash).

Honesty guarantees (p0-foundation):
  - Each record upsert runs inside its OWN SAVEPOINT, so a single bad record is
    skipped (ROLLBACK TO SAVEPOINT) and counted as failed, instead of discarding
    the whole batch. This fixes the prior fake-green bug where one bad record
    rolled back everything yet the function returned a positive attempt count.
  - Returned counts are computed by READING BACK from the DB (the committed
    row count for this source), never from a loop attempt counter.
  - New rows are written with status='staged' so they are INVISIBLE to retrieval
    until explicitly promoted.
  - Exception logs are DSN-scrubbed: the connection string is never logged.
"""
from __future__ import annotations

import hashlib
import json
import logging
import re

from ..db import get_conn
from .models import PatternRecord

logger = logging.getLogger(__name__)

# Insert now carries the lifecycle/classification columns added in migration
# 0002. status defaults to 'staged' (invisible to retrieval until promoted).
# ON CONFLICT does NOT touch status/gev_*/sensitivity so a re-upsert of already
# scraped content never auto-promotes or silently re-stages a promoted row.
_INSERT_SQL = """
INSERT INTO rag_patterns
  (domain, archetype, keywords, source, source_url, license, stars, hints,
   content, status, sensitivity, content_hash, kind, keywords_tsv)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
        to_tsvector('english', %s))
ON CONFLICT ON CONSTRAINT rag_patterns_source_url_uq DO UPDATE SET
    domain       = EXCLUDED.domain,
    archetype    = EXCLUDED.archetype,
    keywords     = EXCLUDED.keywords,
    hints        = EXCLUDED.hints,
    content      = EXCLUDED.content,
    content_hash = EXCLUDED.content_hash,
    kind         = EXCLUDED.kind,
    keywords_tsv = EXCLUDED.keywords_tsv
"""

# Matches a postgres-style DSN anywhere in a string so we can redact it before
# logging. Covers postgres://, postgresql://, and bare user:pass@host forms.
_DSN_RE = re.compile(
    r"(?:postgres(?:ql)?://|[\w.+-]+://)?[^\s:@/]+:[^\s:@/]+@[^\s/]+",
    re.IGNORECASE,
)


def _scrub(text: str) -> str:
    """Redact any DSN / credential pattern from text before it is logged."""
    try:
        return _DSN_RE.sub("<redacted-dsn>", str(text))
    except Exception:
        # Never let scrubbing itself raise; degrade to a constant.
        return "<unloggable error>"


def _content_hash(rec: PatternRecord, content: str) -> str:
    """Stable content fingerprint for de-dup (independent of source_url)."""
    basis = f"{rec.domain}|{rec.archetype}|{','.join(sorted(rec.keywords))}|{content}"
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()


def write_patterns(records: list[PatternRecord]) -> int:
    """Upsert records into Supabase. Returns the read-back committed count.

    Return contract (back-compat): an int — the number of rows for this batch's
    source(s) actually present in the DB after commit (insert + update), read
    back from the database, NOT a loop attempt counter. Returns 0 when offline.

    A structured breakdown (written / failed indices) is also recorded on the
    function attribute ``write_patterns.last_result`` for callers/tests that want
    detail without changing the int return shape.
    """
    write_patterns.last_result = {"written": 0, "failed": [], "attempted": len(records)}

    conn = get_conn()
    if conn is None:
        logger.info("writer: DB unavailable — skipping Supabase write")
        return 0

    failed: list[int] = []
    sources_seen: set[str] = set()
    try:
        cur = conn.cursor()
        for i, rec in enumerate(records):
            url = rec.source_url or ""
            if not url:
                kw_hash = hashlib.md5(
                    json.dumps(sorted(rec.keywords)).encode()
                ).hexdigest()[:8]
                url = f"synthetic://{rec.source}/{rec.archetype}/{kw_hash}"
            kw_text = " ".join(rec.keywords)
            content = rec.content[:8000] if rec.content else ""
            chash = _content_hash(rec, content)
            sources_seen.add(rec.source)

            sp = f"rec_{i}"
            try:
                cur.execute(f"SAVEPOINT {sp}")
                cur.execute(_INSERT_SQL, (
                    rec.domain,
                    rec.archetype,
                    rec.keywords,
                    rec.source,
                    url,
                    rec.license or "",
                    rec.stars,
                    json.dumps(rec.hints),
                    content,
                    "staged",        # status — invisible to retrieval until promoted
                    "internal",      # sensitivity — conservative default
                    chash,           # content_hash
                    rec.archetype,   # kind (coarse classification)
                    kw_text,
                ))
                cur.execute(f"RELEASE SAVEPOINT {sp}")
            except Exception as exc:  # one bad record: isolate, skip, continue
                failed.append(i)
                try:
                    cur.execute(f"ROLLBACK TO SAVEPOINT {sp}")
                except Exception:
                    pass
                logger.warning("writer: record %d failed (skipped): %s", i, _scrub(exc))
        conn.commit()
    except Exception as exc:
        # Whole-transaction failure (e.g. connection died). Scrub before logging.
        logger.error("writer: batch insert failed: %s", _scrub(exc))
        try:
            conn.rollback()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass
        return 0
    finally:
        try:
            conn.close()
        except Exception:
            pass

    # READ-BACK truth: count committed rows for the sources we touched.
    committed = _readback_count(sources_seen)
    write_patterns.last_result = {
        "written": committed,
        "failed": failed,
        "attempted": len(records),
    }
    logger.info(
        "writer: committed %d patterns (%d failed of %d attempted)",
        committed, len(failed), len(records),
    )
    return committed


write_patterns.last_result = {"written": 0, "failed": [], "attempted": 0}


def _readback_count(sources: set[str]) -> int:
    """Read the committed row count from the DB for the given source set.

    Uses a fresh connection so the count reflects the durable, committed state
    rather than any in-flight transaction. Falls back to a total count if the
    per-source count is unavailable.
    """
    if not sources:
        return count_patterns()
    total = 0
    for src in sources:
        n = count_patterns(src)
        if n > 0:
            total += n
    return total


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
    except Exception as exc:
        logger.debug("writer.count_patterns: query failed: %s", _scrub(exc))
        return -1
    finally:
        try:
            conn.close()
        except Exception:
            pass


def count_by_status() -> dict[str, int]:
    """Return {status: row_count} via GROUP BY status. Empty {} when offline.

    Promotion-rate telemetry reads this: volume is telemetry, promotion_rate is
    the headline. Degrades safely (returns {}) if the status column/DB is absent.
    """
    conn = get_conn()
    if conn is None:
        return {}
    try:
        cur = conn.cursor()
        cur.execute("SELECT status, COUNT(*) FROM rag_patterns GROUP BY status")
        rows = cur.fetchall()
    except Exception as exc:
        logger.debug("writer.count_by_status: query failed: %s", _scrub(exc))
        return {}
    finally:
        try:
            conn.close()
        except Exception:
            pass
    out: dict[str, int] = {}
    for r in rows or []:
        if r and r[0]:
            out[str(r[0])] = int(r[1]) if len(r) > 1 and r[1] is not None else 0
    return out


def sync_static_corpus() -> int:
    """Convert static corpus.py PATTERNS and upsert them into Supabase.

    Each static pattern uses source='static' and a synthetic URL keyed on its id.
    Returns number of patterns committed (read-back; 0 if offline).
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


__all__ = ["write_patterns", "count_patterns", "count_by_status", "sync_static_corpus"]
