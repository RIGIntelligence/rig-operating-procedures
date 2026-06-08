"""gates/g11_self_verify.py — the "Generator ≠ Verifier" seal gate (Process Enforcement §7,
Doctrine Linter rule "FAIL if Generator == Verifier"; DES Master Card §4.2 hard-block list:
"Self-reviewed artifacts (Adversarial Reviewer must be independent)").

Independence is structural, not a courtesy: an artifact may not seal if the same agent identity
both produced it and verified/reviewed it. This gate reads the mission's provenance (who generated,
who verified, who adversarially reviewed for tier ≥ published) and BLOCKS any collision.

Pure function over a Provenance record; a blocking `GateResult` composes into `compute_dod`.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from ..proof import STATUS_FAIL, STATUS_PASS, GateResult, evidence_hash

GATE_ID = "g11_self_verify"
GATE_VERSION = "1.0.0"

# Tiers that REQUIRE an independent adversarial reviewer in addition to a distinct verifier
# (DES Master Card §6/§7 — published+ artifacts get an independent Adversarial Reviewer persona).
TIERS_REQUIRING_ADVERSARIAL = {"published", "doctrine", "civilization"}


def _norm(agent: Optional[str]) -> str:
    return (agent or "").strip().lower()


@dataclass(frozen=True)
class Provenance:
    generator: str
    verifier: str
    reviewer: Optional[str] = None      # independent adversarial reviewer (tier ≥ published)
    tier: str = "client"


@dataclass(frozen=True)
class SelfVerifyReport:
    status: str
    collisions: tuple[str, ...]
    detail: str

    @property
    def ok(self) -> bool:
        return self.status == STATUS_PASS

    def to_dict(self) -> dict[str, Any]:
        return {"status": self.status, "ok": self.ok,
                "collisions": list(self.collisions), "detail": self.detail}


def check_self_verify(prov: Provenance) -> SelfVerifyReport:
    g, v, r = _norm(prov.generator), _norm(prov.verifier), _norm(prov.reviewer)
    collisions: list[str] = []
    if not g:
        collisions.append("generator identity missing")
    if not v:
        collisions.append("verifier identity missing")
    if g and v and g == v:
        collisions.append(f"generator == verifier ({prov.generator!r}) — no independent verification")

    if prov.tier in TIERS_REQUIRING_ADVERSARIAL:
        if not r:
            collisions.append(f"tier {prov.tier!r} requires an independent adversarial reviewer — none recorded")
        else:
            if r == g:
                collisions.append(f"adversarial reviewer == generator ({prov.generator!r}) — self-review")
            if r == v:
                collisions.append(f"adversarial reviewer == verifier ({prov.verifier!r}) — not independent")

    status = STATUS_FAIL if collisions else STATUS_PASS
    detail = ("independence holds: generator/verifier"
              + (("/reviewer" if prov.tier in TIERS_REQUIRING_ADVERSARIAL else ""))
              + " are distinct identities") if not collisions else "self-verify BLOCK — " + "; ".join(collisions)
    return SelfVerifyReport(status, tuple(collisions), detail)


def g11_gate_result(report: SelfVerifyReport, *, bound_to: str = "") -> GateResult:
    evidence = evidence_hash(GATE_ID, GATE_VERSION, report.status, *report.collisions)
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=report.status,
        blocking=True, exit_code=0 if report.ok else 1, bound_to=bound_to,
        evidence_sha256=evidence,
    )


__all__ = [
    "GATE_ID", "GATE_VERSION", "TIERS_REQUIRING_ADVERSARIAL",
    "Provenance", "SelfVerifyReport", "check_self_verify", "g11_gate_result",
]
