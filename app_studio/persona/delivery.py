"""persona/delivery.py — the output gate: no delivery without a sealed, grounded ProofPacket.

Closes the persona loop. Every persona's output-contract + gates declare: "source-per-claim;
ProofPacket sealed before delivery; no ProofPacket → no delivery." This module enforces that at
the output boundary — a client-facing artifact ships only if every claim backing it is grounded
AND its declared blocking gates passed, sealing a content-bound DeliveryProof (ProofPacket).

Loop: ingest → store(grounded) → spawn(sealed) → governed_recall(scoped+grounded) → deliver(HERE).
"""
from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass

from ..proof import evidence_hash
from .evidence import Claim, UnsourcedClaim, ground
from .loader import SealedPersona


class UngroundedDelivery(Exception):
    """Raised when an artifact would ship backed by a claim that has no source."""


class GateNotPassed(Exception):
    """Raised when a declared blocking gate did not pass before delivery."""


@dataclass(frozen=True)
class DeliveryProof:
    """The sealed ProofPacket for one delivery — content-bound, claim-backed, gate-checked."""

    persona_id: str
    artifact_sha256: str
    claim_count: int
    gates_passed: tuple[str, ...]
    evidence_sha256: str
    sealed_at: float

    def to_dict(self) -> dict:
        return {
            "personaId": self.persona_id, "artifactSha256": self.artifact_sha256,
            "claimCount": self.claim_count, "gatesPassed": list(self.gates_passed),
            "evidenceSha256": self.evidence_sha256, "sealedAt": self.sealed_at,
        }


def deliver(persona: SealedPersona, artifact_text: str, claims: list[Claim], *,
            gate_results: tuple[tuple[str, bool], ...] = ()) -> DeliveryProof:
    """Seal a client-facing delivery, or refuse.

    Raises UngroundedDelivery if ANY backing claim is unsourced, GateNotPassed if any declared
    blocking gate failed. On success, returns a content-bound DeliveryProof (the ProofPacket).
    """
    for c in claims:
        try:
            ground(c)  # every backing claim must be sourced
        except UnsourcedClaim as exc:
            raise UngroundedDelivery(f"cannot deliver: {exc}") from exc

    failed = [name for name, ok in gate_results if not ok]
    if failed:
        raise GateNotPassed(f"blocking gates not passed: {failed} — no delivery without green gates")

    artifact_sha = hashlib.sha256(artifact_text.encode("utf-8")).hexdigest()
    passed = tuple(name for name, ok in gate_results if ok)
    ev = evidence_hash("persona-delivery", persona.harness.id, artifact_sha,
                       *(c.source.id for c in claims if c.source), *passed)
    return DeliveryProof(
        persona_id=persona.harness.id,
        artifact_sha256=artifact_sha,
        claim_count=len(claims),
        gates_passed=passed,
        evidence_sha256=ev,
        sealed_at=time.time(),
    )
