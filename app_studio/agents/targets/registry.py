"""registry.py — register cloud targets; resolve(target) -> adapter (P6).

Zone Z0 (control). The single place adapters are registered and resolved. Enforces, at
MODULE LOAD, the invariant that EXACTLY ONE registered adapter is the golden path
(``is_golden_path=True``) — a second golden path, or none, raises ``RegistryError`` the
instant this module is imported, so a misconfiguration can never reach a build.

The escape hatch (A4): a new target is added by importing its adapter here and calling
``_register(...)`` — with ZERO edits to ``base.py``, ``floor.py``, or ``resolve``. The
golden-path adapter (Fly) and the escape-hatch demonstrator (AWS) are registered below.

``resolve(target)`` returns the adapter for a per-card ``cloud_target`` value (the default
is the golden path). It never imports an AI client or a provider SDK.

Lane: D3-RIG-APP-STUDIO-V1 (P6 — cloud target adapter system).
"""
from __future__ import annotations

from .base import TargetAdapter

# Default cloud target when a card/spec does not name one: the golden path (Fly).
DEFAULT_TARGET = "fly"


class RegistryError(Exception):
    """A broken target registry (no golden path, two golden paths, unknown target)."""


_REGISTRY: dict[str, TargetAdapter] = {}


def _register(adapter: TargetAdapter) -> None:
    """Register one adapter by its ``name``. Refuses a duplicate name (fail-closed)."""
    name = adapter.name
    if name in _REGISTRY:
        raise RegistryError(f"duplicate cloud target registration: {name!r}")
    _REGISTRY[name] = adapter


def _assert_exactly_one_golden_path() -> None:
    """Module-load invariant: EXACTLY ONE registered adapter is the golden path.

    Zero golden paths → the floor has no default deploy target (a contradiction). Two → the
    'ONE golden path' decision (D-cloud-fork) is violated. Either is a hard, load-time
    failure so a misconfiguration cannot survive to a build.
    """
    golden = [a.name for a in _REGISTRY.values() if a.is_golden_path]
    if len(golden) != 1:
        raise RegistryError(
            f"exactly ONE golden-path adapter is required; found {len(golden)}: {sorted(golden)}"
        )


def resolve(target: str | None) -> TargetAdapter:
    """Return the adapter for a per-card cloud target. ``None`` → the golden path default.

    Fail-closed: an unknown target raises (it is never silently routed to the golden path).
    """
    name = (target or DEFAULT_TARGET).strip().lower()
    adapter = _REGISTRY.get(name)
    if adapter is None:
        raise RegistryError(
            f"unknown cloud target {name!r}; registered: {sorted(_REGISTRY)}"
        )
    return adapter


def golden_path_adapter() -> TargetAdapter:
    """The single golden-path adapter (invariant-guaranteed to exist + be unique)."""
    for adapter in _REGISTRY.values():
        if adapter.is_golden_path:
            return adapter
    raise RegistryError("no golden-path adapter registered")  # unreachable post-assert


def registered_targets() -> tuple[str, ...]:
    """The sorted names of every registered target (deterministic)."""
    return tuple(sorted(_REGISTRY))


# ── Registration (the escape hatch: add a target by importing + registering here only) ──
from . import fly as _fly      # golden path
from . import aws as _aws      # escape-hatch demonstrator (is_golden_path=False)

_register(_fly.ADAPTER)
_register(_aws.ADAPTER)

# Enforce the invariant at import time — a broken registry never reaches a build.
_assert_exactly_one_golden_path()


__all__ = [
    "DEFAULT_TARGET",
    "RegistryError",
    "resolve",
    "golden_path_adapter",
    "registered_targets",
]
