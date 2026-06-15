"""ingestion.py — Argus ingestion spine (RIG OP v2 Component 5), LIVE.

Pulls source material through the ONE-WAY PROVENANCE MEMBRANE into the live data stack: every
inbound row is stamped (source + scope + provenance + gate_hash), chunked, embedded, vector-indexed,
AND graph-extracted in a single pass. Idempotent per source via content de-dup (gate_hash).

Source adapters are pluggable. The FILESYSTEM adapter is built + live (ingests a docs corpus). Web /
YouTube / client / competitor adapters are declared seams — implement `iter_documents` for each when
real source credentials are wired. The membrane and the downstream pipeline are fully real now.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Iterator, Optional

from . import data_stack as ds
from . import graph_rag as gr


@dataclass(frozen=True)
class SourceDoc:
    source: str         # stable id for this document (e.g. relative path, URL)
    content: str
    provenance: str     # where/when it came from
    scope: str          # the membrane scope (client/competitor/doctrine/...)


# ---------- source adapters ----------

def filesystem_source(root: str | Path, scope: str, provenance: str,
                      glob: str = "**/*.md", max_files: Optional[int] = None) -> Iterator[SourceDoc]:
    """Adapter: a local corpus directory. Live + default. Yields one SourceDoc per matched file."""
    base = Path(root)
    n = 0
    for p in sorted(base.glob(glob)):
        if not p.is_file():
            continue
        text = p.read_text(errors="ignore").strip()
        if not text:
            continue
        yield SourceDoc(source=str(p.relative_to(base)), content=text, provenance=provenance, scope=scope)
        n += 1
        if max_files and n >= max_files:
            return


# Seams: implement when real source credentials are wired. Each just yields SourceDoc.
def web_source(*args, **kwargs) -> Iterator[SourceDoc]:  # pragma: no cover - seam
    raise NotImplementedError("web_source adapter: wire a scraper (firecrawl/tavily) -> yield SourceDoc")


def youtube_source(*args, **kwargs) -> Iterator[SourceDoc]:  # pragma: no cover - seam
    raise NotImplementedError("youtube_source adapter: wire transcript fetch -> yield SourceDoc")


# ---------- the membrane pipeline ----------

def _already_ingested(conn, provenance: str, scope: str, content: str) -> bool:
    """Idempotency: a document with the same gate_hash is skipped. MUST match how data_stack.ingest
    computes the stamp — gate_stamp(content, scope, provenance) — or de-dup silently never fires."""
    gate = ds.gate_stamp(content, scope, provenance)
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM rig_ops.documents WHERE gate_hash = %s LIMIT 1", (gate,))
    hit = cur.fetchone() is not None
    cur.close()
    return hit


def ingest_source(conn, docs: Iterable[SourceDoc], *, build_graph: bool = True,
                  skip_existing: bool = True) -> dict:
    """Run an adapter's documents through the membrane into the live stack: documents -> chunks ->
    embeddings (+ graph entities/relations). Returns counts. Membrane refuses unstamped rows."""
    ingested = skipped = chunks = entities = relations = 0
    for d in docs:
        if not (d.source and d.scope and d.provenance and d.content):
            raise ds.MembraneError(f"membrane refused row: missing stamp ({d.source!r})")
        if skip_existing and _already_ingested(conn, d.provenance, d.scope, d.content):
            skipped += 1
            continue
        doc_id = ds.ingest(conn, source=d.source, scope=d.scope, provenance=d.provenance, content=d.content)
        # find the chunks just written for this doc, extract graph from each
        cur = conn.cursor()
        cur.execute("SELECT id, content FROM rig_ops.chunks WHERE document_id = %s", (doc_id,))
        rows = cur.fetchall()
        cur.close()
        chunks += len(rows)
        if build_graph:
            for chunk_id, chunk_content in rows:
                g = gr.ingest_graph(conn, chunk_id=str(chunk_id), content=chunk_content,
                                    scope=d.scope, provenance=d.provenance)
                entities += g["entities"]
                relations += g["relations"]
        ingested += 1
    return {"ingested": ingested, "skipped": skipped, "chunks": chunks,
            "entities": entities, "relations": relations}


def ingest_corpus(conn, root: str | Path, scope: str = "rig:doctrine",
                  provenance: str = "argus:filesystem", glob: str = "**/*.md",
                  max_files: Optional[int] = None, build_graph: bool = True) -> dict:
    """Convenience: ingest a filesystem corpus end-to-end (the live default path)."""
    return ingest_source(conn, filesystem_source(root, scope, provenance, glob, max_files),
                         build_graph=build_graph)
