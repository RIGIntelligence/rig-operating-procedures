"""process/approval.py — mission-level Gate-D approval service (Phase 3).

The v1000 harness already ENFORCES Gate-D: if a mission plans an outward action it must carry a
`GateDApproval.json` whose `approval` equals exactly `APPROVE <missionId>`. This service is the
*writer/verifier* side of that same gate — it computes the required phrase, verifies an approval,
and grants one ONLY on a byte-exact typed phrase (no `--yes`, no bypass). It is a sibling of
`operate/arm.py` (app-deploy Gate-D): same typed-exact-approval discipline, different layer
(packet mission vs generated app). The phrase format + approval file come from `rules.json`
gateD, so the harness and this service read ONE contract.

Fail-closed: a planned outward action with a missing/mismatched approval is DENIED.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from .rules import load_rules, outward_actions

# Packets that may declare plannedOutwardActions (mirrors the harness scope).
_OUTWARD_DECL_PACKETS = ("SpecPacket.json", "PlanPacket.json", "EvolveRoutePacket.json")


@dataclass(frozen=True)
class ApprovalDecision:
    allowed: bool
    reason: str
    required: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {"allowed": self.allowed, "reason": self.reason, "required": self.required}


def _gate_d(rules: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    return (rules if rules is not None else load_rules()).get("gateD", {})


def required_phrase(mission_id: str, rules: Optional[dict[str, Any]] = None) -> str:
    prefix = _gate_d(rules).get("approvalPrefix", "APPROVE")
    return f"{prefix} {mission_id}"


def approval_file_name(rules: Optional[dict[str, Any]] = None) -> str:
    return _gate_d(rules).get("approvalFile", "GateDApproval.json")


def resolve_mission_id(mission_dir: Path) -> Optional[str]:
    meta = mission_dir / "mission.json"
    if meta.exists():
        mid = json.loads(meta.read_text(encoding="utf-8")).get("missionId")
        if mid:
            return mid
    intent = mission_dir / "IntentPacket.json"
    if intent.exists():
        return json.loads(intent.read_text(encoding="utf-8")).get("missionId")
    return None


def planned_outward(mission_dir: Path, rules: Optional[dict[str, Any]] = None) -> list[str]:
    """Outward actions a mission declares that match the rules.json outwardActions set."""
    terms = set(outward_actions(rules))
    planned: set[str] = set()
    for fn in _OUTWARD_DECL_PACKETS:
        p = mission_dir / fn
        if not p.exists():
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        for action in data.get("plannedOutwardActions", []) or []:
            a = str(action)
            if any(term in a for term in terms) or a in terms:
                planned.add(a)
    return sorted(planned)


def verify_approval(mission_dir: Path, rules: Optional[dict[str, Any]] = None) -> ApprovalDecision:
    rules = rules if rules is not None else load_rules()
    mission_dir = Path(mission_dir)
    planned = planned_outward(mission_dir, rules)
    if not planned:
        return ApprovalDecision(True, "no outward actions planned — Gate-D dormant")

    mission_id = resolve_mission_id(mission_dir)
    if not mission_id:
        return ApprovalDecision(False, "outward actions planned but missionId unresolved", None)
    expected = required_phrase(mission_id, rules)

    approval_path = mission_dir / approval_file_name(rules)
    if not approval_path.exists():
        return ApprovalDecision(False, f"outward actions {planned} planned but no approval file", expected)
    try:
        approval = json.loads(approval_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return ApprovalDecision(False, "approval file is not valid JSON", expected)
    if approval.get("approval") != expected:
        return ApprovalDecision(False, f"approval must equal {expected!r} exactly — no bypass", expected)
    return ApprovalDecision(True, f"approved for {planned}", expected)


def grant_approval(
    mission_dir: Path, phrase: str, rules: Optional[dict[str, Any]] = None
) -> ApprovalDecision:
    """Write GateDApproval.json ONLY if `phrase` byte-matches the required typed phrase."""
    rules = rules if rules is not None else load_rules()
    mission_dir = Path(mission_dir)
    mission_id = resolve_mission_id(mission_dir)
    if not mission_id:
        return ApprovalDecision(False, "cannot grant: missionId unresolved (no mission.json/IntentPacket)", None)
    expected = required_phrase(mission_id, rules)
    if phrase != expected:
        return ApprovalDecision(False, f"phrase must equal {expected!r} exactly — no bypass", expected)
    (mission_dir / approval_file_name(rules)).write_text(
        json.dumps({"approval": phrase}, indent=2) + "\n", encoding="utf-8"
    )
    return ApprovalDecision(True, f"approval granted for mission {mission_id}", expected)


__all__ = [
    "ApprovalDecision", "required_phrase", "approval_file_name", "resolve_mission_id",
    "planned_outward", "verify_approval", "grant_approval",
]
