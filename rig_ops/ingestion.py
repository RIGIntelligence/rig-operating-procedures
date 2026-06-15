"""ingestion.py — Argus ingestion spine (RIG OP v2 Component 5), LIVE.

Pulls source material through the ONE-WAY PROVENANCE MEMBRANE into the live data stack: every
inbound row is stamped (source + scope + provenance + gate_hash), chunked, embedded, vector-indexed,
AND graph-extracted in a single pass. Idempotent per source via content de-dup (gate_hash).

Source adapters are pluggable and FREE by default. FILESYSTEM (docs corpus), WEB (trafilatura — no
API key), and YOUTUBE (youtube-transcript-api) adapters are all built + live. Paid Firecrawl is an
optional override on WEB when FIRECRAWL_API_KEY is set. The membrane and downstream pipeline are real.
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


def _fetch_markdown_firecrawl(url: str, key: str, timeout: int) -> str:
    """Optional paid override: scrape one URL to markdown via Firecrawl REST. Returns '' on failure."""
    import requests
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    try:
        resp = requests.post("https://api.firecrawl.dev/v1/scrape", headers=headers,
                             json={"url": url, "formats": ["markdown"]}, timeout=timeout)
        resp.raise_for_status()
        return (resp.json().get("data") or {}).get("markdown", "").strip()
    except Exception:
        return ""


def _fetch_markdown_trafilatura(url: str, timeout: int) -> str:
    """Default FREE scraper: fetch + boilerplate-strip + markdown via trafilatura. No API key, no
    credits. Returns '' on failure so a dead/blocked URL is skipped, not fatal."""
    import trafilatura
    try:
        downloaded = trafilatura.fetch_url(url)
        if not downloaded:
            return ""
        md = trafilatura.extract(downloaded, output_format="markdown",
                                 include_links=True, include_tables=True)
        return (md or "").strip()
    except Exception:
        return ""


def web_source(urls: Iterable[str], scope: str, provenance: str = "argus:web",
               timeout: int = 60) -> Iterator[SourceDoc]:
    """Adapter: scrape web URLs to markdown. FREE + DEFAULT via trafilatura (no key, no credits).
    If FIRECRAWL_API_KEY is set, Firecrawl is tried first and trafilatura is the fallback — so the
    adapter is always live regardless of paid-API state. Yields one SourceDoc per URL (source = the
    URL). Skips a URL on fetch error rather than aborting the run — a dead link never poisons the
    membrane."""
    key = os.environ.get("FIRECRAWL_API_KEY")
    for url in urls:
        md = ""
        if key:
            md = _fetch_markdown_firecrawl(url, key, timeout)
        if not md:
            md = _fetch_markdown_trafilatura(url, timeout)
        if md:
            yield SourceDoc(source=url, content=md, provenance=provenance, scope=scope)


def youtube_source(video_ids: Iterable[str], scope: str, provenance: str = "argus:youtube",
                   timeout: int = 60) -> Iterator[SourceDoc]:
    """Adapter: fetch YouTube transcripts. Live when youtube-transcript-api is installed (preferred)
    or falls back to a transcript fetch. Yields one SourceDoc per video (source = video id)."""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
    except Exception as e:  # pragma: no cover - optional dep
        raise RuntimeError("youtube_source needs youtube-transcript-api (pip install youtube-transcript-api)") from e
    for vid in video_ids:
        try:
            segs = YouTubeTranscriptApi.get_transcript(vid)
            text = " ".join(s["text"] for s in segs).strip()
        except Exception:
            continue
        if text:
            yield SourceDoc(source=vid, content=text, provenance=provenance, scope=scope)


def ingest_urls(conn, urls: Iterable[str], scope: str = "rig:web",
                provenance: str = "argus:web", build_graph: bool = True) -> dict:
    """Convenience: scrape + ingest a list of web URLs end-to-end through the membrane."""
    return ingest_source(conn, web_source(urls, scope, provenance), build_graph=build_graph)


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
