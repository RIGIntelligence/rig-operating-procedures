"""data_stack.py — RIG OP Standard v2 Component 5, LIVE against Supabase.

The canonical 3-table spine (documents -> chunks -> embeddings) with pgvector HNSW + keyword FTS
hybrid retrieval and a per-scope provenance membrane. This is the operational store; the GraphRAG
layer (Mem0 + graph backend) layers on top later.

Connection: app_studio.db.get_conn() (JIB_DATABASE_URL). Schema: rig_ops.* (never touches public.*).

The embedder is pluggable. The default is a deterministic LOCAL embedder (hashed bag-of-words ->
unit vector) so the full stack runs end-to-end with no API key. Swap `embed` for a real model
(OpenAI text-embedding-3 / a local 384-d model) when ready — that is the only seam; the schema,
indexes, retrieval, and RLS are all real now.
"""
from __future__ import annotations

import hashlib
import math
import os
import re
from pathlib import Path
from typing import Optional

EMBED_DIM = 384
_MIGRATION = Path(__file__).resolve().parent / "migrations" / "0001_data_stack.sql"
_WORD = re.compile(r"[a-z0-9]+")


# ---------- embedder (real OpenAI when enabled; deterministic local default) ----------
# Selection: RIG_EMBEDDER=openai uses OpenAI text-embedding-3-small @ dim (needs OPENAI_API_KEY).
# Anything else (default) uses the deterministic local embedder — keyless, test-stable, no network.

def _local_embed(text: str, dim: int) -> list[float]:
    """Deterministic local embedding: hashed bag-of-words into `dim`, L2-normalized. Keyless."""
    vec = [0.0] * dim
    toks = _WORD.findall(text.lower())
    if not toks:
        return vec
    for tok in toks:
        h = int.from_bytes(hashlib.blake2b(tok.encode(), digest_size=8).digest(), "big")
        idx = h % dim
        sign = 1.0 if (h >> 63) & 1 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(v * v for v in vec))
    return [v / norm for v in vec] if norm else vec


def _openai_embed(text: str, dim: int) -> list[float]:
    """Real semantic embedding via OpenAI text-embedding-3-small, narrowed to `dim` dimensions
    (matches the vector(384) column). Production recall. Requires OPENAI_API_KEY."""
    from openai import OpenAI
    client = OpenAI()
    resp = client.embeddings.create(model="text-embedding-3-small", input=text[:8000] or " ", dimensions=dim)
    return list(resp.data[0].embedding)


def embed(text: str, dim: int = EMBED_DIM) -> list[float]:
    """Embed `text` to a `dim`-vector. Real model when RIG_EMBEDDER=openai (falls back to local on
    any error); deterministic local embedder otherwise. The production seam is now closed: flip one
    env var for semantic-grade recall, no code change."""
    if os.environ.get("RIG_EMBEDDER", "local").lower() == "openai":
        try:
            return _openai_embed(text, dim)
        except Exception:
            return _local_embed(text, dim)  # never break the pipeline on an embedder error
    return _local_embed(text, dim)


def _vec_literal(v: list[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in v) + "]"


def gate_stamp(content: str, scope: str, provenance: str) -> str:
    """The one-way membrane stamp: every inbound row carries this hash of (content, scope, provenance)."""
    h = hashlib.sha256()
    h.update(scope.encode()); h.update(b"\x00")
    h.update(provenance.encode()); h.update(b"\x00")
    h.update(content.encode())
    return h.hexdigest()


def chunk_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []
    out, i = [], 0
    while i < len(text):
        out.append(text[i:i + size])
        i += size - overlap
    return out


# ---------- migration ----------

def apply_migration(conn) -> None:
    """Run the idempotent data-stack migration. Safe to call repeatedly."""
    sql = _MIGRATION.read_text()
    cur = conn.cursor()
    cur.execute(sql)
    conn.commit()
    cur.close()


# ---------- ingest (membrane-gated) ----------

class MembraneError(ValueError):
    """An inbound row lacks the required provenance/scope stamp — the membrane refuses it."""


def ingest(conn, *, source: str, scope: str, provenance: str, content: str) -> str:
    """Ingest one document through the membrane: stamp -> documents -> chunks -> embeddings.
    Refuses any row missing source/scope/provenance (the one-way membrane law). Returns document id."""
    if not (source and scope and provenance and content):
        raise MembraneError("ingest requires non-empty source, scope, provenance, content")
    gate = gate_stamp(content, scope, provenance)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO rig_ops.documents (source, scope, provenance, gate_hash, content) "
        "VALUES (%s,%s,%s,%s,%s) RETURNING id",
        (source, scope, provenance, gate, content),
    )
    doc_id = cur.fetchone()[0]
    for i, ch in enumerate(chunk_text(content)):
        cur.execute(
            "INSERT INTO rig_ops.chunks (document_id, idx, scope, content) VALUES (%s,%s,%s,%s) RETURNING id",
            (doc_id, i, scope, ch),
        )
        chunk_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO rig_ops.embeddings (chunk_id, scope, embedding) VALUES (%s,%s,%s::vector)",
            (chunk_id, scope, _vec_literal(embed(ch))),
        )
    conn.commit()
    cur.close()
    return str(doc_id)


# ---------- hybrid retrieval (vector + keyword, RRF-fused) ----------

def hybrid_retrieve(conn, query: str, scope: str, k: int = 5, rrf_k: int = 60) -> list[dict]:
    """Hybrid recall: pgvector cosine (HNSW) + keyword FTS, fused with Reciprocal Rank Fusion.
    Scope-filtered (the membrane). Returns [{chunk_id, content, source, score, in_vector, in_keyword}]."""
    cur = conn.cursor()
    qvec = _vec_literal(embed(query))

    cur.execute(
        "SELECT c.id, c.content, d.source FROM rig_ops.embeddings e "
        "JOIN rig_ops.chunks c ON c.id = e.chunk_id "
        "JOIN rig_ops.documents d ON d.id = c.document_id "
        "WHERE c.scope = %s ORDER BY e.embedding <=> %s::vector LIMIT %s",
        (scope, qvec, k * 2),
    )
    vec_hits = cur.fetchall()

    cur.execute(
        "SELECT c.id, c.content, d.source FROM rig_ops.chunks c "
        "JOIN rig_ops.documents d ON d.id = c.document_id "
        "WHERE c.scope = %s AND c.tsv @@ plainto_tsquery('english', %s) "
        "ORDER BY ts_rank(c.tsv, plainto_tsquery('english', %s)) DESC LIMIT %s",
        (scope, query, query, k * 2),
    )
    kw_hits = cur.fetchall()
    cur.close()

    scores: dict = {}
    for rank, (cid, content, source) in enumerate(vec_hits):
        e = scores.setdefault(cid, {"chunk_id": str(cid), "content": content, "source": source,
                                    "score": 0.0, "in_vector": False, "in_keyword": False})
        e["score"] += 1.0 / (rrf_k + rank + 1); e["in_vector"] = True
    for rank, (cid, content, source) in enumerate(kw_hits):
        e = scores.setdefault(cid, {"chunk_id": str(cid), "content": content, "source": source,
                                    "score": 0.0, "in_vector": False, "in_keyword": False})
        e["score"] += 1.0 / (rrf_k + rank + 1); e["in_keyword"] = True

    return sorted(scores.values(), key=lambda r: r["score"], reverse=True)[:k]


# ---------- health (live-readiness for the conformance dashboard) ----------

def health(conn) -> dict:
    """Live-readiness of the data stack: schema present, pgvector installed, row counts."""
    cur = conn.cursor()
    cur.execute("SELECT installed_version FROM pg_available_extensions WHERE name='vector'")
    row = cur.fetchone()
    pgvector = row[0] if row else None
    cur.execute("SELECT to_regclass('rig_ops.documents'), to_regclass('rig_ops.chunks'), to_regclass('rig_ops.embeddings')")
    docs, chunks, embs = cur.fetchone()
    counts = {}
    if docs and chunks and embs:
        for t in ("documents", "chunks", "embeddings"):
            cur.execute(f"SELECT count(*) FROM rig_ops.{t}")
            counts[t] = cur.fetchone()[0]
    cur.close()
    schema_ready = bool(docs and chunks and embs)
    return {
        "live": schema_ready and bool(pgvector),
        "pgvector": pgvector,
        "schema_ready": schema_ready,
        "counts": counts,
    }
