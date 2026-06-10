"""recall — Mike's authored doctrine vault.

Parses the Recall markdown export and injects relevant doctrine
into spec_lift's system prompt at call time.

Public API:
    from app_studio.recall import load_vault, get_doctrine_snippet
"""
from .vault import load_vault, get_doctrine_snippet

__all__ = ["load_vault", "get_doctrine_snippet"]
