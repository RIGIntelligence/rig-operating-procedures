"""deviate.engines — the canonical 40-engine roster + review-mode resolver."""
from .registry import (
    ALL_ENGINES,
    DOCTRINE_ENGINE_IDS,
    ENGINES_BY_ID,
    ENGINES_BY_NAME,
    GENERIC_BASELINE,
    QUICK_ENGINE_IDS,
    STANDARD_ENGINE_IDS,
    resolve_engines,
)

__all__ = [
    "ALL_ENGINES", "ENGINES_BY_ID", "ENGINES_BY_NAME", "GENERIC_BASELINE",
    "QUICK_ENGINE_IDS", "STANDARD_ENGINE_IDS", "DOCTRINE_ENGINE_IDS", "resolve_engines",
]
