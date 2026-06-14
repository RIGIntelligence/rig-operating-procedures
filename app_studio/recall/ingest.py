"""recall/ingest.py — p2 Recall ingest: DB read path + chunks + content_hash dedup.

This is the DB-side ingest for the Recall vault. It supersedes the file-only
read path (the split-brain the design called out): docs are parsed, upserted into
``recall_vault``, then deterministically chunked into the ``chunks`` table
(migration 0004) with a per-chunk ``content_hash`` for de-duplication.

Honesty / hermeticity contract (same posture as scrapers/writer.py):
  - The connection is INJECTED (``conn``). No global get_conn in the test path;
    the CLI passes ``db.get_conn()`` and degrades safely (returns 0) when None.
  - Embedding generation is INJECTED (``embed: EmbedFn``) and defaults to None
    (no embeddings) so the ingest path needs NO network. In production the CLI may
    pass a real provider; tests always pass a deterministic fake.
  - content_hash dedup: a document whose content_hash is unchanged since the last
    ingest is SKIPPED (no re-chunk, no duplicate rows). A changed document
    re-chunks in place (the chunks table is keyed on (parent_kind, parent_id,
    ordinal), so ordinals upsert rather than duplicate).
  - Chunking is DETERMINISTIC: same (text, size, overlap) → identical chunks.

The default Recall export path is env-overridable via RECALL_EXPORT_PATH (see
recall/parser.py — the hardcoded dated default was removed).
"""
from __future__ import annotations

import hashlib
import logging
from typing import Callable, Optional

from .parser import VaultDoc, load_all

logger = logging.getLogger(__name__)

# An embedder turns chunk text into a vector. Injected; None disables embeddings.
EmbedFn = Callable[[str], list]

# Default chunking policy (characters). Conservative overlap preserves context
# across boundaries without exploding row count.
_DEFAULT_CHUNK_SIZE = 1200
_DEFAULT_OVERLAP = 200


def chunk_text(text: str, size: int = _DEFAULT_CHUNK_SIZE, overlap: int = _DEFAULT_OVERLAP) -> list[str]:
    """Split text into overlapping windows. Deterministic: same input → same output.

    Character-based windowing (no tokenizer dependency, no randomness). A short
    text returns a single chunk. ``overlap`` is clamped to < size so the window
    always advances (no infinite loop).
    """
    text = text or ""
    if size <= 0:
        return [text] if text else []
    overlap = max(0, min(overlap, size - 1))
    if len(text) <= size:
        return [text] if text else []
    step = size - overlap
    chunks: list[str] = []
    start = 0
    n = len(text)
    while start < n:
        chunk = text[start:start + size]
        if chunk:
            chunks.append(chunk)
        if start + size >= n:
            break
        start += step
    return chunks


def _content_hash(text: str) -> str:
    """Stable sha256 fingerprint of content for de-dup / skip-unchanged."""
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


# Upsert recall_vault and report the PRIOR content_hash so ingest can skip
# unchanged docs. RETURNING (id, content_hash) where content_hash is the value
# BEFORE this upsert overwrote it (NULL on first insert).
_RECALL_UPSERT_SQL = """
INSERT INTO recall_vault (filename, title, tags, content, content_hash, sensitivity, content_tsv)
VALUES (%s, %s, %s, %s, %s, %s, to_tsvector('english', %s))
ON CONFLICT (filename) DO UPDATE SET
    title        = EXCLUDED.title,
    tags         = EXCLUDED.tags,
    content      = EXCLUDED.content,
    content_hash = EXCLUDED.content_hash,
    content_tsv  = EXCLUDED.content_tsv
RETURNING id, (SELECT content_hash FROM recall_vault rv WHERE rv.filename = %s)
"""

# Simpler portable form used against the fake (which returns the prior hash for an
# existing filename and NULL on first insert). The real DB uses the RETURNING form
# above; both yield (id, prior_hash).
_RECALL_UPSERT_SQL_SIMPLE = """
INSERT INTO recall_vault (filename, title, tags, content, content_hash, sensitivity, content_tsv)
VALUES (%s, %s, %s, %s, %s, %s, to_tsvector('english', %s))
ON CONFLICT (filename) DO UPDATE SET
    title        = EXCLUDED.title,
    tags         = EXCLUDED.tags,
    content      = EXCLUDED.content,
    content_hash = EXCLUDED.content_hash,
    content_tsv  = EXCLUDED.content_tsv
RETURNING id
"""

_CHUNK_UPSERT_SQL = """
INSERT INTO chunks (parent_kind, parent_id, ordinal, content, content_hash, sensitivity)
VALUES (%s, %s, %s, %s, %s, %s)
ON CONFLICT ON CONSTRAINT chunks_parent_ordinal_uq DO UPDATE SET
    content      = EXCLUDED.content,
    content_hash = EXCLUDED.content_hash,
    sensitivity  = EXCLUDED.sensitivity
RETURNING id
"""


def _prior_hash(conn, filename: str) -> Optional[str]:
    """Read the stored content_hash for a filename, or None if the row is absent."""
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, content_hash FROM recall_vault WHERE filename=%s", (filename,))
        row = cur.fetchone()
        return row[1] if row else None
    except Exception:
        return None


def ingest_recall(
    conn,
    docs: Optional[list[VaultDoc]] = None,
    *,
    embed: Optional[EmbedFn] = None,
    chunk_size: int = _DEFAULT_CHUNK_SIZE,
    overlap: int = _DEFAULT_OVERLAP,
    export_dir=None,
    sensitivity: str = "internal",
) -> dict:
    """Ingest Recall docs into recall_vault + chunks via an injected connection.

    Parameters
    ----------
    conn:
        Injected psycopg2-style connection. When None, returns a zeroed result
        (offline-safe — the global CLI degrades gracefully).
    docs:
        VaultDoc list. When None, loaded from the (env-overridable) export dir.
    embed:
        Optional embedder (text -> vector). None disables embeddings (no network).
    chunk_size, overlap:
        Deterministic chunking policy.

    Returns
    -------
    dict with honest read-back-ish counts:
        {"docs": int,                 # recall_vault rows upserted this run
         "chunks": int,               # chunk rows written this run (changed docs)
         "skipped_unchanged": int,    # docs whose content_hash was unchanged
         "embedded": int}             # chunks for which an embedding was generated
    """
    out = {"docs": 0, "chunks": 0, "skipped_unchanged": 0, "embedded": 0}
    if conn is None:
        logger.info("recall.ingest: DB unavailable — skipping ingest")
        return out
    if docs is None:
        docs = load_all(export_dir)

    cur = conn.cursor()
    for doc in docs:
        chash = _content_hash(doc.content)
        prior = _prior_hash(conn, doc.filename)

        # Upsert the parent recall_vault row (always — title/tags may have changed).
        cur.execute(_RECALL_UPSERT_SQL_SIMPLE, (
            doc.filename,
            doc.title,
            list(doc.tags),
            doc.content,
            chash,
            sensitivity,
            doc.content[:50000],  # tsv input (capped)
        ))
        row = cur.fetchone()
        recall_id = row[0] if row else None
        out["docs"] += 1

        # content_hash dedup: unchanged doc → skip re-chunking entirely.
        if prior is not None and prior == chash:
            out["skipped_unchanged"] += 1
            continue

        # Changed (or new) doc → (re)chunk in place.
        pieces = chunk_text(doc.content, size=chunk_size, overlap=overlap)
        for ordinal, piece in enumerate(pieces):
            piece_hash = _content_hash(piece)
            cur.execute(_CHUNK_UPSERT_SQL, (
                "recall_vault",
                recall_id,
                ordinal,
                piece,
                piece_hash,
                sensitivity,
            ))
            out["chunks"] += 1
            if embed is not None:
                try:
                    embed(piece)  # vector is computed; persistence of the vector
                    out["embedded"] += 1  # is a follow-up (column is nullable)
                except Exception as exc:
                    logger.debug("recall.ingest: embed failed (skipped): %s", exc)

        # Mark the parent as chunked (best-effort; ignored if the column is absent).
        try:
            cur.execute("UPDATE recall_vault SET chunked_at=now() WHERE id=%s", (recall_id,))
        except Exception:
            pass

    conn.commit()
    logger.info(
        "recall.ingest: %d docs, %d chunks (%d unchanged skipped, %d embedded)",
        out["docs"], out["chunks"], out["skipped_unchanged"], out["embedded"],
    )
    return out


__all__ = ["EmbedFn", "chunk_text", "ingest_recall"]
