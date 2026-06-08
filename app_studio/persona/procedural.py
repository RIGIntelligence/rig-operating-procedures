"""persona/procedural.py — L4 procedural memory: the authority's actual methodology.

Persona Evidence Substrate card: "Procedural memory (L4) encodes the modeled-on authority's
actual methodology — personas are methodology archetypes, not impersonations." This is what makes
a persona a real operator and not a label: it carries ordered, named methods (IHI Triple Aim,
Deming PDSA, Porter Five Forces, IQRSQPI ...) it actually runs, declared in its sealed harness.

Stored as an OPTIONAL `procedural.yaml` in the harness dir:
    methods:
      - name: "IHI Triple Aim"
        steps: ["population health", "experience of care", "per-capita cost"]
Absent file -> no procedural memory (graceful); the persona still loads.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from .loader import SealedPersona
from .schema import PersonaHarness

PROCEDURAL_FILE = "procedural.yaml"


@dataclass(frozen=True)
class Method:
    """One named methodology the persona's modeled-on authority actually uses."""

    name: str
    steps: tuple[str, ...]


def _harness_of(p: PersonaHarness | SealedPersona) -> PersonaHarness:
    return p.harness if isinstance(p, SealedPersona) else p


def load_methods(persona: PersonaHarness | SealedPersona) -> tuple[Method, ...]:
    """Load the persona's L4 procedural memory from its harness. Empty if no procedural.yaml."""
    harness = _harness_of(persona)
    pf = Path(harness.harness_dir) / PROCEDURAL_FILE
    if not pf.is_file():
        return ()
    doc = yaml.safe_load(pf.read_text(encoding="utf-8")) or {}
    methods = doc.get("methods") or []
    out: list[Method] = []
    for m in methods:
        if not isinstance(m, dict) or "name" not in m or "steps" not in m:
            continue
        steps = tuple(str(s) for s in (m.get("steps") or []))
        out.append(Method(name=str(m["name"]), steps=steps))
    return tuple(out)


def method_names(persona: PersonaHarness | SealedPersona) -> tuple[str, ...]:
    return tuple(m.name for m in load_methods(persona))


def apply_method(persona: PersonaHarness | SealedPersona, method_name: str) -> tuple[str, ...]:
    """Return the ordered steps of a named method this persona runs. Empty if it has no such method."""
    for m in load_methods(persona):
        if m.name.lower() == method_name.lower():
            return m.steps
    return ()
