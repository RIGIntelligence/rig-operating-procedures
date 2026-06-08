"""process/governance.py — the P1 Missing Proprietary Processes gate (Missing Processes Map card).

Each missing process is now a typed packet (ArchitectureDecision/ThreatModel/ReleaseChange/
Observability). This module enforces the card's integration rule —
``process card → packet schema → prompt → EVOLVE gate → ProofPacket evidence`` — at two levels:

  1. COMPLETENESS — a present governance packet must be internally complete (an ADR's chosen option
     must be one it considered; every threat must carry a mitigation; a high-blast release must
     have a rollback plan + approval; every SLO must have an alert).
  2. PRESENCE — the EVOLVE route dictates WHICH governance packets a mission must seal (B4 → all
     four; B3 → ThreatModel + Release; hotfix → Release). A missing required packet BLOCKs.

Pure functions over packet dicts + a route; a blocking GateResult composes into compute_dod.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ..proof import STATUS_FAIL, STATUS_PASS, GateResult, evidence_hash

GATE_ID = "g13_governance"
GATE_VERSION = "1.0.0"

# EVOLVE route → governance packets that MUST be sealed (Missing Processes Map priority + EVOLVE B4).
REQUIRED_BY_ROUTE: dict[str, set[str]] = {
    "B1": set(),
    "B2": set(),
    "B3": {"ThreatModelPacket", "ReleaseChangePacket"},
    "B4": {"ArchitectureDecisionPacket", "ThreatModelPacket", "ReleaseChangePacket", "ObservabilityPacket"},
    "hotfix": {"ReleaseChangePacket"},
}
_HIGH_BLAST = {"B3", "B4"}


def _g(d: dict[str, Any], *keys: str, default: Any = None) -> Any:
    for k in keys:
        if k in d:
            return d[k]
    return default


def validate_adr(d: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    options = _g(d, "optionsConsidered", "options_considered", default=[]) or []
    names = {o.get("name") for o in options}
    chosen = _g(d, "chosen", default="")
    if not _g(d, "rationale", default=""):
        issues.append("ADR: rationale is empty")
    if options and chosen not in names:
        issues.append(f"ADR: chosen {chosen!r} is not among options considered {sorted(names)}")
    if not _g(d, "reversible", default=True) and not _g(d, "consequences", default=""):
        issues.append("ADR: an irreversible decision must document its consequences")
    return issues


def validate_threat_model(d: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    threats = _g(d, "threats", default=[]) or []
    for t in threats:
        if not t.get("mitigation"):
            issues.append(f"ThreatModel: threat {t.get('id', '?')!r} has no mitigation")
    if _g(d, "piiHandled", "pii_handled", default=False) and not (_g(d, "trustBoundaries", "trust_boundaries", default=[]) or []):
        issues.append("ThreatModel: PII handled but no trust boundaries defined")
    if not threats:
        issues.append("ThreatModel: no threats enumerated")
    return issues


def validate_release(d: dict[str, Any], route: str = "") -> list[str]:
    issues: list[str] = []
    change_type = _g(d, "changeType", "change_type", default="")
    rollback = _g(d, "rollbackPlan", "rollback_plan", default="")
    approval = _g(d, "approvalRef", "approval_ref", default="")
    if (route in _HIGH_BLAST or change_type == "migration") and not rollback:
        issues.append("Release: high-blast/migration change has no rollback plan")
    if route in _HIGH_BLAST and not approval:
        issues.append(f"Release: route {route} requires an approval_ref (ApprovalPacket id)")
    return issues


def validate_observability(d: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    slos = _g(d, "slos", default=[]) or []
    for s in slos:
        if not s.get("alert"):
            issues.append(f"Observability: SLO {s.get('name', '?')!r} has no alert")
    if not _g(d, "hasLogging", "has_logging", default=False):
        issues.append("Observability: logging not declared")
    return issues


_VALIDATORS = {
    "ArchitectureDecisionPacket": lambda d, route: validate_adr(d),
    "ThreatModelPacket": lambda d, route: validate_threat_model(d),
    "ReleaseChangePacket": lambda d, route: validate_release(d, route),
    "ObservabilityPacket": lambda d, route: validate_observability(d),
}


def validate_packet(packet: dict[str, Any], route: str = "") -> list[str]:
    name = packet.get("packet", "")
    v = _VALIDATORS.get(name)
    if v is None:
        return [f"{name!r} is not a governance packet"]
    return v(packet, route)


@dataclass(frozen=True)
class GovernanceReport:
    status: str
    route: str
    missing: tuple[str, ...] = field(default_factory=tuple)
    issues: tuple[str, ...] = field(default_factory=tuple)
    detail: str = ""

    @property
    def ok(self) -> bool:
        return self.status == STATUS_PASS

    def to_dict(self) -> dict[str, Any]:
        return {"status": self.status, "ok": self.ok, "route": self.route,
                "missing": list(self.missing), "issues": list(self.issues), "detail": self.detail}


def check_governance(packets: list[dict[str, Any]], route: str) -> GovernanceReport:
    """Presence (route requirements) + completeness (per-packet validators)."""
    present = {p.get("packet", "") for p in packets}
    required = REQUIRED_BY_ROUTE.get(route, set())
    missing = tuple(sorted(required - present))

    issues: list[str] = []
    for p in packets:
        if p.get("packet", "") in _VALIDATORS:
            issues.extend(validate_packet(p, route))

    breaches = bool(missing or issues)
    status = STATUS_FAIL if breaches else STATUS_PASS
    if not breaches:
        detail = f"governance OK for route {route}: required packets present + complete"
    else:
        parts = []
        if missing:
            parts.append(f"missing required: {list(missing)}")
        if issues:
            parts.append(f"{len(issues)} completeness issue(s)")
        detail = "governance BLOCK — " + "; ".join(parts)
    return GovernanceReport(status, route, missing, tuple(issues), detail)


def governance_gate_result(report: GovernanceReport, *, bound_to: str = "") -> GateResult:
    evidence = evidence_hash(GATE_ID, GATE_VERSION, report.status, report.route,
                             *report.missing, *report.issues)
    return GateResult(gate_id=GATE_ID, gate_version=GATE_VERSION, status=report.status,
                      blocking=True, exit_code=0 if report.ok else 1, bound_to=bound_to,
                      evidence_sha256=evidence)


__all__ = [
    "GATE_ID", "GATE_VERSION", "REQUIRED_BY_ROUTE",
    "validate_adr", "validate_threat_model", "validate_release", "validate_observability",
    "validate_packet", "GovernanceReport", "check_governance", "governance_gate_result",
]
