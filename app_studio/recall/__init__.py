"""recall — Mike's authored doctrine vault.

Parses the Recall markdown export and injects relevant doctrine
into spec_lift's system prompt at call time.

Public API:
    from app_studio.recall import load_vault, get_doctrine_snippet
    from app_studio.recall import ingest_recall, chunk_text   # p2 DB ingest
"""
from .ingest import chunk_text, ingest_recall
from .vault import get_doctrine_snippet, get_doctrine_snippet_db, load_vault

__all__ = [
    "load_vault",
    "get_doctrine_snippet",
    "get_doctrine_snippet_db",
    "ingest_recall",
    "chunk_text",
]
