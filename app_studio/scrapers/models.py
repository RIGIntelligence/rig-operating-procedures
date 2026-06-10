"""scrapers/models.py — Shared data types for the scraper pipeline."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PatternRecord:
    """A single UI pattern extracted from a scraped source."""
    domain: str                      # e.g. "finance", "crm", "generic"
    archetype: str                   # e.g. "dashboard", "datatable", "settings"
    keywords: list[str]              # domain-specific keyword hints
    source: str                      # "github", "shadcn", "tailwind"
    source_url: str = ""
    license: str = ""
    stars: int = 0
    hints: dict = field(default_factory=dict)  # same shape as corpus.py hints
    content: str = ""                # raw source (TSX snippet) for future embeddings


__all__ = ["PatternRecord"]
