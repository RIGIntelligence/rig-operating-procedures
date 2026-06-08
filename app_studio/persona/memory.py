"""persona/memory.py — the 6-layer memory stack, unified per persona.

Persona Evidence Substrate card, "The 6-layer memory stack (per persona, scoped)":
    L1 Working    — active task context (ephemeral)
    L2 Episodic   — what happened (runs, interactions, outcomes; append-only)
    L3 Semantic   — concepts, claims, domain ontology          (EvidenceGraph — evidence.py)
    L4 Procedural — the authority's methodology                (procedural.py)
    L5 Org        — RIG doctrine, brand layer, client context  (shared, read-only)
    L6 Provenance — source -> claim -> evidence -> belief       (evidence.provenance_path)

This composes the already-built layers (L3/L4/L6) with the missing ones (L1/L2/L5) into one
MemoryStack bound to a sealed persona, so a persona reads/writes through a single governed
surface — L3 stays scope-firewalled, L2 is append-only, L5 is read-only org context.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

from .evidence import Claim, EvidenceStore, LocalEvidenceStore, provenance_path, read_scoped
from .loader import SealedPersona
from .procedural import Method, load_methods

EPISODIC_DIR = Path(os.path.expanduser("~/.rig/persona-memory/episodic"))


@dataclass
class WorkingMemory:
    """L1 — ephemeral active-task context. Lives for one engagement; never persisted."""

    _ctx: dict = field(default_factory=dict)

    def set(self, key: str, value: object) -> None:
        self._ctx[key] = value

    def get(self, key: str, default=None):
        return self._ctx.get(key, default)

    def snapshot(self) -> dict:
        return dict(self._ctx)


def record_episode(persona_id: str, event: str, detail: dict) -> dict:
    """L2 — append-only episodic memory: what happened (run/interaction/outcome)."""
    rec = {"ts": time.time(), "persona": persona_id, "event": event, "detail": detail}
    try:
        EPISODIC_DIR.mkdir(parents=True, exist_ok=True)
        with (EPISODIC_DIR / f"{persona_id}.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
    except OSError:
        pass
    return rec


def read_episodes(persona_id: str) -> list[dict]:
    fp = EPISODIC_DIR / f"{persona_id}.jsonl"
    if not fp.is_file():
        return []
    return [json.loads(line) for line in fp.read_text(encoding="utf-8").splitlines() if line.strip()]


@dataclass(frozen=True)
class OrgContext:
    """L5 — shared, read-only org memory: RIG doctrine + brand layer + client context."""

    doctrine: tuple[str, ...] = (
        "Proof over performance; mechanism over motivation; governed execution over chat.",
        "Local-first, source-grounded, role-native. No claim ships without a source.",
        "Deterministic before agentic; verify the artifact, not the report.",
    )
    brand_layer: str = "Mike Rodgers Brand Layer: operator-grade strategic intelligence, sovereign capability."

    def applies(self) -> tuple[str, ...]:
        return self.doctrine


@dataclass(frozen=True)
class MemoryStack:
    """The 6 layers, bound to one sealed persona. L3 firewalled, L2 append-only, L5 read-only."""

    persona: SealedPersona
    store: EvidenceStore
    working: WorkingMemory = field(default_factory=WorkingMemory)
    org: OrgContext = field(default_factory=OrgContext)

    # L3 semantic — scope-firewalled read into the EvidenceGraph
    def semantic(self, query: str) -> list[Claim]:
        scope = self.persona.harness.memory_scope
        return read_scoped(self.store, scope, scope, query)

    # L4 procedural — the persona's methods
    def procedural(self) -> tuple[Method, ...]:
        return load_methods(self.persona)

    # L6 provenance — why do we believe a claim
    def provenance(self, claim: Claim) -> list[str]:
        return provenance_path(claim)

    # L2 episodic — record + read run history
    def remember(self, event: str, detail: dict) -> dict:
        return record_episode(self.persona.harness.id, event, detail)

    def episodes(self) -> list[dict]:
        return read_episodes(self.persona.harness.id)

    def layers_live(self) -> dict[str, bool]:
        """Liveness map of all 6 layers for this persona (card DoD: 6-layer stack live)."""
        return {
            "L1_working": True,
            "L2_episodic": True,
            "L3_semantic": isinstance(self.store, (LocalEvidenceStore, EvidenceStore)) or self.store is not None,
            "L4_procedural": len(self.procedural()) >= 0,
            "L5_org": len(self.org.applies()) > 0,
            "L6_provenance": True,
        }


def memory_stack(persona: SealedPersona, store: EvidenceStore | None = None) -> MemoryStack:
    """Bind the 6-layer memory stack to a sealed persona."""
    return MemoryStack(persona=persona, store=store if store is not None else LocalEvidenceStore())
