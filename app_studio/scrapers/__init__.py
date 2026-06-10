"""scrapers — Web corpus scrapers for RAG pattern growth.

Sources:
  - github: gh search code → TSX components, filtered by license/stars
  - shadcn: public shadcn/ui registry JSON

All scrapers return list[PatternRecord] and are idempotent.
Results are written to Supabase via corpus_writer.py.
"""
from .models import PatternRecord

__all__ = ["PatternRecord"]
