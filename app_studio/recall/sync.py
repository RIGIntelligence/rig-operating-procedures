"""recall/sync.py — Sync parsed Recall docs to Supabase recall_vault table.

Usage:
    from app_studio.recall.sync import sync_to_supabase
    n = sync_to_supabase()   # returns count of rows upserted

Skips gracefully if DB is unavailable. Uses INSERT ... ON CONFLICT DO UPDATE
(upsert) so re-running is idempotent.
"""
from __future__ import annotations

import logging
from typing import Optional

from ..db import get_conn
from .parser import VaultDoc, load_all

logger = logging.getLogger(__name__)

_UPSERT_SQL = """
INSERT INTO recall_vault (filename, title, tags, content, content_tsv)
VALUES (%s, %s, %s, %s, to_tsvector('english', %s))
ON CONFLICT (filename) DO UPDATE SET
    title       = EXCLUDED.title,
    tags        = EXCLUDED.tags,
    content     = EXCLUDED.content,
    content_tsv = EXCLUDED.content_tsv
"""


def sync_to_supabase(docs: Optional[list[VaultDoc]] = None) -> int:
    """Upsert docs into Supabase. Returns rows affected (0 if offline)."""
    conn = get_conn()
    if conn is None:
        logger.info("recall.sync: DB unavailable — skipping Supabase sync")
        return 0
    if docs is None:
        docs = load_all()
    count = 0
    try:
        cur = conn.cursor()
        for doc in docs:
            cur.execute(_UPSERT_SQL, (
                doc.filename,
                doc.title,
                list(doc.tags),
                doc.content,
                doc.content[:50000],  # tsv input (capped)
            ))
            count += 1
        conn.commit()
    except Exception as exc:
        logger.error("recall.sync: upsert failed: %s", exc)
        conn.rollback()
    finally:
        conn.close()
    logger.info("recall.sync: upserted %d docs", count)
    return count


def count_in_db() -> int:
    """Return row count in recall_vault, or -1 if offline."""
    conn = get_conn()
    if conn is None:
        return -1
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM recall_vault")
        row = cur.fetchone()
        return int(row[0]) if row else 0
    except Exception:
        return -1
    finally:
        conn.close()


__all__ = ["sync_to_supabase", "count_in_db"]
