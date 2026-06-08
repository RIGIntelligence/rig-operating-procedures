"""persona/schema.py — the sealed Persona Harness contract (RIG Persona OS spine).

Master Build Card law: "A persona is not a prompt. A persona is a sealed, versioned, signed
harness with identity, methodology, tool allowlist, memory scope, gates, and replay tests."
This module defines that harness as a typed, validated contract — no persona is real until its
harness loads clean. Pure stdlib + PyYAML; immutable (frozen) per coding-style.

Harness layout on disk (experts/<persona-id>/):
    PERSONA.yaml        # registry entry: id, layer, modeled_on, bms_ceiling, tool_allowlist, memory_scope
    soul.md identity.md output-contract.md workflows.md gates.md   # required methodology docs
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

import yaml

# The methodology docs every harness must ship (Master card §"sealed Persona Harness").
REQUIRED_DOCS: tuple[str, ...] = (
    "soul.md", "identity.md", "output-contract.md", "workflows.md", "gates.md",
)
# PERSONA.yaml required keys.
REQUIRED_FIELDS: tuple[str, ...] = (
    "id", "layer", "modeled_on", "bms_ceiling", "tool_allowlist", "memory_scope",
)
VALID_LAYERS: frozenset[str] = frozenset({"A", "B", "C"})  # vertical / enhancement / build-team


class HarnessInvalid(Exception):
    """Raised when a persona harness is missing a required field, doc, or has a bad value."""


@dataclass(frozen=True)
class PersonaHarness:
    """A sealed, content-addressed persona harness. Frozen: a loaded harness is never mutated."""

    id: str
    layer: str
    modeled_on: str
    bms_ceiling: float
    tool_allowlist: tuple[str, ...]
    memory_scope: str
    harness_dir: str
    harness_sha256: str  # content hash over PERSONA.yaml + every required doc — the seal
    marketplace: dict = field(default_factory=dict)

    def allows_tool(self, tool: str) -> bool:
        """A persona may use ONLY tools in its allowlist — never expand authority by interpretation."""
        return tool in self.tool_allowlist


def _seal(harness_dir: Path) -> str:
    """sha256 over PERSONA.yaml + every required doc, in fixed order — the harness seal."""
    digest = hashlib.sha256()
    for name in ("PERSONA.yaml", *REQUIRED_DOCS):
        digest.update((harness_dir / name).read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def load_harness(harness_dir: str | Path) -> PersonaHarness:
    """Load + validate a harness directory. Raises HarnessInvalid on any missing/bad part.

    This is the only door: no persona becomes real except through a clean harness load.
    """
    d = Path(harness_dir)
    pj = d / "PERSONA.yaml"
    if not pj.is_file():
        raise HarnessInvalid(f"no PERSONA.yaml in {d}")
    try:
        meta = yaml.safe_load(pj.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise HarnessInvalid(f"PERSONA.yaml is not valid YAML: {exc}") from exc
    if not isinstance(meta, dict):
        raise HarnessInvalid("PERSONA.yaml must be a mapping")

    missing = [k for k in REQUIRED_FIELDS if k not in meta]
    if missing:
        raise HarnessInvalid(f"PERSONA.yaml missing fields: {missing}")
    missing_docs = [doc for doc in REQUIRED_DOCS if not (d / doc).is_file()]
    if missing_docs:
        raise HarnessInvalid(f"harness missing required docs: {missing_docs}")

    layer = str(meta["layer"])
    if layer not in VALID_LAYERS:
        raise HarnessInvalid(f"invalid layer {layer!r} (must be one of {sorted(VALID_LAYERS)})")

    allowlist = meta["tool_allowlist"]
    if not isinstance(allowlist, list) or not all(isinstance(t, str) for t in allowlist):
        raise HarnessInvalid("tool_allowlist must be a list of strings")
    try:
        bms = float(meta["bms_ceiling"])
    except (TypeError, ValueError) as exc:
        raise HarnessInvalid(f"bms_ceiling must be numeric: {meta['bms_ceiling']!r}") from exc

    return PersonaHarness(
        id=str(meta["id"]),
        layer=layer,
        modeled_on=str(meta["modeled_on"]),
        bms_ceiling=bms,
        tool_allowlist=tuple(allowlist),
        memory_scope=str(meta["memory_scope"]),
        harness_dir=str(d),
        harness_sha256=_seal(d),
        marketplace=dict(meta.get("marketplace", {})),
    )
