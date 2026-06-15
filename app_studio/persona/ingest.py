"""persona/ingest.py — the provenance-clean ingestion membrane (feed the EvidenceGraph).

Persona Evidence Substrate card, "Ingestion pipeline (provenance-clean)":
    raw corpus → receptacle → one-way membrane (controlled copy; no mutation outside system)
    → ephemeral workspace → normalize → semantic chunk (meaning-preserving)
    → embeddings + index → chunk store; workspace cleared, trace/proof retained.
"Every chunk carries: source pointer + chunk hash + embedding model + timestamp."

This is the pure-Python spine: it turns a raw artifact into sourced, scope-bound Claims in an
EvidenceStore so that downstream recall is grounded by construction. The heavy parts (real
embeddings, vector/graph DBs, enterprise storage) plug in behind `embed_fn` / EvidenceStore — adopt later.

The membrane law: we read a controlled copy of the source bytes and never write back to the
source; the source's own sha256 is the provenance anchor. No chunk enters the store unsourced.
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .evidence import Claim, EvidenceStore, Source, ground

# A real embedder plugs in here later (LiteLLM/Ollama/sentence-transformers). Default = none.
EmbedFn = Callable[[str], list[float]]
DEFAULT_EMBED_MODEL = "none"

_PARA = re.compile(r"\n\s*\n+")  # meaning-preserving split on blank lines / paragraph breaks


@dataclass(frozen=True)
class IngestedChunk:
    """One provenance-clean chunk: the claim + the metadata every chunk must carry."""

    claim: Claim
    chunk_sha256: str
    source_pointer: str
    embedding_model: str
    timestamp: float


def _semantic_chunks(text: str) -> list[str]:
    """Meaning-preserving chunking: paragraph blocks, trimmed, non-empty."""
    return [c.strip() for c in _PARA.split(text) if c.strip()]


def ingest_text(
    raw: str,
    *,
    source_kind: str,
    source_pointer: str,
    store: EvidenceStore,
    scope: str,
    confidence: float = 0.6,
    embed_fn: EmbedFn | None = None,
    embedding_model: str = DEFAULT_EMBED_MODEL,
) -> list[IngestedChunk]:
    """Ingest raw text through the membrane into the EvidenceGraph; return the ingested chunks.

    One-way: we operate on the passed-in copy of the bytes and never mutate the origin. Each chunk
    becomes a sourced Claim (anchored to the artifact's sha256) put into `store` under `scope`.
    """
    source = Source.of(source_kind, source_pointer, content=raw.encode("utf-8"))
    out: list[IngestedChunk] = []
    for chunk in _semantic_chunks(raw):
        claim = ground(Claim(text=chunk, source=source, confidence=confidence, scope=scope))
        store.put(scope, claim)
        if embed_fn is not None:
            embed_fn(chunk)  # index side-effect; vector store plugs in here
        out.append(IngestedChunk(
            claim=claim,
            chunk_sha256=Source.of("chunk", chunk, content=chunk.encode("utf-8")).sha256,
            source_pointer=source_pointer,
            embedding_model=embedding_model,
            timestamp=time.time(),
        ))
    return out


def ingest_file(
    path: str | Path,
    *,
    source_kind: str,
    store: EvidenceStore,
    scope: str,
    **kw,
) -> list[IngestedChunk]:
    """Ingest a file from the receptacle. Reads a controlled copy of the bytes (never writes back)."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"ingestion receptacle has no file: {p}")
    raw = p.read_text(encoding="utf-8", errors="replace")
    return ingest_text(raw, source_kind=source_kind, source_pointer=str(p),
                       store=store, scope=scope, **kw)
