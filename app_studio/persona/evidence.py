"""persona/evidence.py — the EvidenceGraph spine: no claim ships without a source.

Persona Evidence Substrate card: "RIG = Retrieval Interleaved Generation. No unsupported claim
enters any persona output — every claim binds to a source, paper, dataset, or prior ProofPacket."
This module is the pure-Python enforcement spine of that law (the 6-layer stack's L3/L6 + the
write gate + the namespace firewall). The heavy backends (Qdrant/Neo4j/Postgres/MinIO) plug in
behind EvidenceStore — adopt-don't-rebuild; the contract lives here.

Enforced here:
  - source-per-claim  : a Claim with no Source is rejected (Claim.grounded / ground()).
  - write gate        : no belief written without the 10 mandatory provenance fields.
  - namespace firewall: a persona reads ONLY within its memory_scope (cross-scope -> ScopeViolation).
  - provenance path   : "why do we believe this?" -> source -> claim -> evidence.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol

# Mandatory fields on every memory write (card: "Memory write gate").
WRITE_GATE_FIELDS: tuple[str, ...] = (
    "source", "agent", "timestamp", "confidence", "privacy_scope",
    "trace_link", "rollback_id", "contradiction_status", "object_type", "mission_context",
)


class UnsourcedClaim(Exception):
    """Raised when a claim would enter persona output with no source — vibes are not evidence."""


class BeliefWriteRejected(Exception):
    """Raised when a memory write is missing a mandatory provenance field."""


class ScopeViolation(Exception):
    """Raised when a persona reads outside its memory_scope (namespace firewall)."""


@dataclass(frozen=True)
class Source:
    """A citable origin: paper, dataset, codebase, SOP, or a prior ProofPacket."""

    id: str
    kind: str       # paper | dataset | code | sop | proofpacket | artifact
    pointer: str    # path/URL/doi
    sha256: str = ""

    @staticmethod
    def of(kind: str, pointer: str, content: bytes | None = None) -> "Source":
        h = hashlib.sha256(content).hexdigest() if content is not None else ""
        sid = hashlib.sha256(f"{kind}:{pointer}".encode()).hexdigest()[:16]
        return Source(id=sid, kind=kind, pointer=pointer, sha256=h)


@dataclass(frozen=True)
class Claim:
    """A statement bound to its source. An unsourced claim is not a claim — it's a vibe."""

    text: str
    source: Source | None
    confidence: float = 0.0
    scope: str = ""

    @property
    def grounded(self) -> bool:
        return self.source is not None and bool(self.source.pointer)


def ground(claim: Claim) -> Claim:
    """Gate a claim before it enters persona output. Raises UnsourcedClaim if it has no source."""
    if not claim.grounded:
        raise UnsourcedClaim(f"claim {claim.text!r} has no source — no claim ships without a source")
    return claim


def provenance_path(claim: Claim) -> list[str]:
    """"Why do we believe this?" -> source -> claim -> evidence (W3C-PROV-style chain)."""
    c = ground(claim)
    assert c.source is not None
    return [
        f"source:{c.source.kind}:{c.source.pointer}",
        f"claim:{c.text}",
        f"evidence:sha256:{c.source.sha256 or 'unhashed'}",
        f"belief:confidence={c.confidence}",
    ]


def write_belief(fields: dict) -> dict:
    """The memory write gate: reject any belief write missing a mandatory provenance field."""
    missing = [k for k in WRITE_GATE_FIELDS if k not in fields or fields[k] in (None, "")]
    if missing:
        raise BeliefWriteRejected(f"belief write missing mandatory fields: {missing}")
    return {**fields, "written_at": fields.get("timestamp")}


class EvidenceStore(Protocol):
    """Pluggable evidence backend. LocalEvidenceStore now; Qdrant/Neo4j/pgvector later — same contract."""

    def put(self, scope: str, claim: Claim) -> None: ...
    def get(self, scope: str, query: str) -> list[Claim]: ...


@dataclass
class LocalEvidenceStore:
    """In-memory, scope-partitioned store. Stdlib only; the namespace firewall lives at read time."""

    _by_scope: dict[str, list[Claim]] = field(default_factory=dict)

    def put(self, scope: str, claim: Claim) -> None:
        ground(claim)  # unsourced claims never enter the store
        self._by_scope.setdefault(scope, []).append(claim)

    def get(self, scope: str, query: str) -> list[Claim]:
        return [c for c in self._by_scope.get(scope, []) if query.lower() in c.text.lower()]


PERSISTENT_DIR = Path(os.path.expanduser("~/.rig/persona-memory/semantic"))


def _claim_to_dict(c: Claim) -> dict:
    s = c.source
    return {
        "text": c.text, "confidence": c.confidence, "scope": c.scope,
        "source": None if s is None else {"id": s.id, "kind": s.kind, "pointer": s.pointer, "sha256": s.sha256},
    }


def _claim_from_dict(d: dict) -> Claim:
    s = d.get("source")
    src = None if s is None else Source(id=s["id"], kind=s["kind"], pointer=s["pointer"], sha256=s.get("sha256", ""))
    return Claim(text=d["text"], source=src, confidence=d.get("confidence", 0.0), scope=d.get("scope", ""))


@dataclass
class PersistentEvidenceStore:
    """Durable, scope-partitioned EvidenceStore — jsonl on disk under ~/.rig/persona-memory/semantic.

    Same contract as LocalEvidenceStore (the namespace firewall still lives at read_scoped time),
    but a persona's grounded memory survives across processes. This is what makes Layer-B memory
    actually persist Mike's real corpus, not just an in-process fixture. Qdrant/pgvector replace
    this behind the same protocol later.
    """

    root: Path = field(default_factory=lambda: PERSISTENT_DIR)

    def _path(self, scope: str) -> Path:
        return self.root / (hashlib.sha256(scope.encode()).hexdigest()[:24] + ".jsonl")

    def put(self, scope: str, claim: Claim) -> None:
        ground(claim)  # unsourced claims never persist
        p = self._path(scope)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(_claim_to_dict(claim)) + "\n")

    def get(self, scope: str, query: str) -> list[Claim]:
        p = self._path(scope)
        if not p.is_file():
            return []
        out: list[Claim] = []
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            c = _claim_from_dict(json.loads(line))
            if query.lower() in c.text.lower():
                out.append(c)
        return out


def read_scoped(store: EvidenceStore, persona_memory_scope: str, requested_scope: str,
                query: str) -> list[Claim]:
    """Namespace firewall: a persona may read ONLY within its own memory_scope.

    A scope prefix match models nesting (e.g. a persona scoped to 'experts/x' may read
    'experts/x/...' but never a sibling 'experts/y'). Cross-scope reads raise ScopeViolation.
    """
    if not (requested_scope == persona_memory_scope
            or requested_scope.startswith(persona_memory_scope.rstrip("/") + "/")):
        raise ScopeViolation(
            f"persona scoped to {persona_memory_scope!r} cannot read {requested_scope!r} — namespace firewall")
    return store.get(requested_scope, query)


def now() -> float:
    return time.time()
