"""engines/_base.py — shared engine error (Phase 6B).

ONE EngineError across all engines so callers can `except EngineError` uniformly (six
per-module classes would each be a distinct type and break a shared except)."""
from __future__ import annotations


class EngineError(ValueError):
    """A generator's input cannot produce a valid packet (the non-vacuity arm raises this)."""


__all__ = ["EngineError"]
