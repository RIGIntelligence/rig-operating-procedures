"""graph_rag.py — RIG OP Standard v2 Component 5 GraphRAG, LIVE on Postgres.

GraphRAG over the same Supabase that holds the vector store: entities + relations + mentions, so
recall TRAVERSES relationships (multi-hop) instead of guessing by similarity. Implements the unified
RetrievalScore = a*semantic + b*recency + g*graph_proximity + d*procedural_match.

Entity/relation extraction is pluggable. The default is a deterministic LOCAL extractor (capitalized
multi-word noun phrases as entities; intra-chunk co-occurrence as edges; "X is a/an Y" -> is_a). Swap
`extract` for an LLM extractor for richer graphs — the schema, traversal, and scoring are all real now.
"""
from __future__ import annotations

import re
from pathlib import Path

from .data_stack import gate_stamp, embed, _vec_literal

_MIGRATION = Path(__file__).resolve().parent / "migrations" / "0002_graphrag.sql"

# A capitalized run of 1-4 words = a candidate entity (proper-noun-ish concept).
_ENTITY = re.compile(r"\b([A-Z][A-Za-z0-9]+(?:[ -][A-Z][A-Za-z0-9]+){0,3})\b")
_IS_A = re.compile(r"\b([A-Z][A-Za-z0-9 ]+?)\s+is\s+(?:a|an|the)\s+([A-Za-z][A-Za-z0-9 ]+)", re.I)
_STOP = {"The", "A", "An", "This", "That", "It", "We", "They", "I", "RIG", "USE", "WHEN"}


def apply_migration(conn) -> None:
    cur = conn.cursor()
    cur.execute(_MIGRATION.read_text())
    conn.commit()
    cur.close()


def extract(text: str) -> tuple[list[str], list[tuple[str, str, str]]]:
    """Return (entities, relations). Relations are (src, rel, dst). Deterministic + local."""
    ents: list[str] = []
    seen = set()
    for m in _ENTITY.finditer(text):
        name = m.group(1).strip()
        words = name.split()
        if len(name) < 3 or all(w in _STOP for w in words):
            continue
        if name.lower() not in seen:
            seen.add(name.lower())
            ents.append(name)
    rels: list[tuple[str, str, str]] = []
    for m in _IS_A.finditer(text):
        src = m.group(1).strip()
        dst = m.group(2).strip().split(".")[0].strip()
        if 3 <= len(src) <= 60 and 3 <= len(dst) <= 60:
            rels.append((src, "is_a", dst))
    # co-occurrence edges between the first few entities in the chunk
    top = ents[:6]
    for i in range(len(top)):
        for j in range(i + 1, len(top)):
            rels.append((top[i], "co_occurs", top[j]))
    return ents, rels


def _upsert_entity(cur, name: str, scope: str, provenance: str) -> str:
    gate = gate_stamp(name, scope, provenance)
    cur.execute(
        "INSERT INTO rig_ops.entities (name, scope, provenance, gate_hash) VALUES (%s,%s,%s,%s) "
        "ON CONFLICT (name, scope) DO UPDATE SET name = EXCLUDED.name RETURNING id",
        (name, scope, provenance, gate),
    )
    return cur.fetchone()[0]


def ingest_graph(conn, *, chunk_id: str, content: str, scope: str, provenance: str,
                 max_retries: int = 3) -> dict:
    """Extract entities + relations from a chunk, upsert into the graph, and link mentions to the
    chunk (so a graph hop can later boost this chunk). Membrane-stamped. Returns counts.

    Deadlock-resilient: concurrent writers updating the same relation edge can deadlock in Postgres;
    on a deadlock/serialization error the transaction is rolled back and retried (the work is
    idempotent — ON CONFLICT upserts — so a retry is safe)."""
    if not (chunk_id and scope and provenance):
        raise ValueError("ingest_graph requires chunk_id, scope, provenance")
    import psycopg2  # type: ignore

    ents, rels = extract(content)
    for attempt in range(max_retries):
        cur = conn.cursor()
        try:
            name_to_id: dict[str, str] = {}
            for name in ents:
                eid = _upsert_entity(cur, name, scope, provenance)
                name_to_id[name.lower()] = eid
                cur.execute(
                    "INSERT INTO rig_ops.entity_mentions (entity_id, chunk_id, scope) VALUES (%s,%s,%s) "
                    "ON CONFLICT DO NOTHING", (eid, chunk_id, scope),
                )
            edge_count = 0
            # deterministic edge order reduces lock-cycle probability between concurrent writers
            for src, rel, dst in sorted(rels):
                sid = name_to_id.get(src.lower()) or _upsert_entity(cur, src, scope, provenance)
                did = name_to_id.get(dst.lower()) or _upsert_entity(cur, dst, scope, provenance)
                if sid == did:
                    continue
                gate = gate_stamp(f"{src}|{rel}|{dst}", scope, provenance)
                cur.execute(
                    "INSERT INTO rig_ops.relations (src, dst, rel, scope, provenance, gate_hash) "
                    "VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (src, dst, rel, scope) "
                    "DO UPDATE SET weight = rig_ops.relations.weight + 1 ",
                    (sid, did, rel, scope, provenance, gate),
                )
                edge_count += 1
            conn.commit()
            cur.close()
            return {"entities": len(ents), "relations": edge_count}
        except (psycopg2.errors.DeadlockDetected, psycopg2.errors.SerializationFailure):
            conn.rollback()
            cur.close()
            if attempt == max_retries - 1:
                raise
    return {"entities": 0, "relations": 0}  # unreachable


def neighbors(conn, entity_name: str, scope: str, hops: int = 2) -> list[dict]:
    """Multi-hop graph traversal from an entity (recursive CTE). Returns [{name, distance}].
    This is the 'reason over relations' core — reachable entities, not similar ones."""
    cur = conn.cursor()
    cur.execute(
        """
        WITH RECURSIVE seed AS (
            SELECT id FROM rig_ops.entities WHERE lower(name) = lower(%s) AND scope = %s
        ),
        walk AS (
            SELECT e.id, 0 AS dist FROM rig_ops.entities e JOIN seed s ON e.id = s.id
            UNION
            SELECT CASE WHEN r.src = w.id THEN r.dst ELSE r.src END, w.dist + 1
            FROM walk w
            JOIN rig_ops.relations r ON (r.src = w.id OR r.dst = w.id) AND r.scope = %s
            WHERE w.dist < %s
        )
        SELECT e.name, min(w.dist) AS distance
        FROM walk w JOIN rig_ops.entities e ON e.id = w.id
        WHERE w.dist > 0 GROUP BY e.name ORDER BY distance, e.name
        """,
        (entity_name, scope, scope, hops),
    )
    rows = cur.fetchall()
    cur.close()
    return [{"name": n, "distance": d} for n, d in rows]


def graph_retrieve(conn, query: str, scope: str, k: int = 5, hops: int = 2,
                   a: float = 1.0, b: float = 0.3, g: float = 0.8, d: float = 0.4) -> list[dict]:
    """Unified GraphRAG recall: RetrievalScore = a*semantic + b*recency + g*graph_proximity +
    d*procedural_match. Semantic seeds the entities; the graph traversal boosts chunks that mention
    neighbor entities (multi-hop), so connected-but-not-similar chunks surface."""
    cur = conn.cursor()
    qvec = _vec_literal(embed(query))

    # semantic + recency over chunks
    cur.execute(
        "SELECT c.id, c.content, d.source, "
        "  1 - (e.embedding <=> %s::vector) AS sim, "
        "  extract(epoch FROM (now() - d.created_at)) AS age_s "
        "FROM rig_ops.embeddings e JOIN rig_ops.chunks c ON c.id = e.chunk_id "
        "JOIN rig_ops.documents d ON d.id = c.document_id "
        "WHERE c.scope = %s ORDER BY e.embedding <=> %s::vector LIMIT %s",
        (qvec, scope, qvec, k * 3),
    )
    rows = cur.fetchall()
    if not rows:
        cur.close()
        return []

    # seed entities = entities mentioned in the top semantic chunks
    top_chunk_ids = [r[0] for r in rows[:max(2, k)]]
    cur.execute(
        "SELECT DISTINCT e.name FROM rig_ops.entity_mentions m "
        "JOIN rig_ops.entities e ON e.id = m.entity_id "
        "WHERE m.chunk_id = ANY(%s::uuid[]) AND m.scope = %s", ([str(x) for x in top_chunk_ids], scope),
    )
    seed_names = [r[0] for r in cur.fetchall()]

    # neighbor entities within `hops`, with hop distance -> proximity weight
    proximity: dict[str, float] = {}
    for sname in seed_names:
        proximity[sname.lower()] = max(proximity.get(sname.lower(), 0.0), 1.0)
        for nb in neighbors(conn, sname, scope, hops):
            w = 1.0 / (1 + nb["distance"])
            proximity[nb["name"].lower()] = max(proximity.get(nb["name"].lower(), 0.0), w)

    # which chunks mention any in-graph entity, and how strongly
    cur.execute(
        "SELECT m.chunk_id, e.name FROM rig_ops.entity_mentions m "
        "JOIN rig_ops.entities e ON e.id = m.entity_id WHERE m.scope = %s", (scope,),
    )
    chunk_graph_score: dict = {}
    for cid, ename in cur.fetchall():
        p = proximity.get(ename.lower())
        if p:
            chunk_graph_score[cid] = max(chunk_graph_score.get(cid, 0.0), p)
    cur.close()

    # procedural match: keyword overlap with registry procedure names/summaries (L4 proxy)
    from . import registry
    qwords = set(re.findall(r"[a-z]+", query.lower()))
    proc_terms = set()
    for p in registry.PROCEDURES:
        proc_terms.update(re.findall(r"[a-z]+", (p.name + " " + p.summary).lower()))
    proc_match = len(qwords & proc_terms) / (len(qwords) or 1)

    ages = [float(r[4]) for r in rows] or [1.0]
    max_age = max(ages) or 1.0
    out = []
    for cid, content, source, sim, age_s in rows:
        recency = 1.0 - (float(age_s) / max_age) if max_age else 1.0
        gprox = chunk_graph_score.get(cid, 0.0)
        score = a * float(sim) + b * recency + g * gprox + d * proc_match
        out.append({
            "chunk_id": str(cid), "source": source, "content": content,
            "score": round(score, 4),
            "semantic": round(float(sim), 4), "recency": round(recency, 4),
            "graph_proximity": round(gprox, 4), "procedural_match": round(proc_match, 4),
        })
    return sorted(out, key=lambda r: r["score"], reverse=True)[:k]


def health(conn) -> dict:
    cur = conn.cursor()
    cur.execute("SELECT to_regclass('rig_ops.entities'), to_regclass('rig_ops.relations'), to_regclass('rig_ops.entity_mentions')")
    e, r, m = cur.fetchone()
    counts = {}
    ready = bool(e and r and m)
    if ready:
        for t in ("entities", "relations", "entity_mentions"):
            cur.execute(f"SELECT count(*) FROM rig_ops.{t}")
            counts[t] = cur.fetchone()[0]
    cur.close()
    return {"live": ready, "schema_ready": ready, "counts": counts}
