"""process/next_action.py — "what's the next legal move?" (Phase 2 re-anchor primitive).

Given the stages already sealed, return the single next legal stage + the command hint that
advances it. This is what `rigapp next` and `/rig-mission` print so an operator (or agent) can
always re-anchor after drift/compaction without guessing.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from .guard import Guard

# Hint per stage — the command that produces/seals it. Engine commands (/ultraplan, /evolve)
# land in later phases; until then a stage is sealed by writing its packet and
# `rigapp packet seal`.
STAGE_COMMAND: dict[str, str] = {
    "IntentPacket.json": "/ultraplan (IQRSQPI v3) → seal IntentPacket.json",
    "QuestionLedgerPacket.json": "/rig-question (grill-loop ≥3) → seal QuestionLedgerPacket.json",
    "ResearchPacket.json": "/rig-research → seal ResearchPacket.json",
    "SpecPacket.json": "/rig-spec → seal SpecPacket.json (declares 3-5 critical capabilities)",
    "UXWorkflowPacket.json": "/rig-ux → seal UXWorkflowPacket.json",
    "PlanPacket.json": "/rig-plan → seal PlanPacket.json (per-critical-process chunks)",
    "TestPlanPacket.json": "/rig-test → seal TestPlanPacket.json",
    "EvolveRoutePacket.json": "/evolve (route B1-B4) → seal EvolveRoutePacket.json",
    "ProofPacket.json": "/rig-proof → seal ProofPacket.json (critical results all GREEN)",
    "DoneContract.md": "write DoneContract.md → `rigapp packet verify`",
}


@dataclass(frozen=True)
class NextAction:
    stage: Optional[str]
    why: str
    command: str

    def to_dict(self) -> dict[str, Any]:
        return {"stage": self.stage, "why": self.why, "command": self.command}


def next_action(sealed: list[str], order: Optional[list[str]] = None) -> NextAction:
    guard = Guard(order)
    nxt = guard.next_stage(sealed)
    total = len(guard.order)
    if nxt is None:
        return NextAction(
            None,
            f"all {total} stages sealed — verify the chain",
            "rigapp packet verify",
        )
    return NextAction(
        nxt,
        f"{len(sealed)}/{total} stages sealed; next legal stage is {nxt}",
        STAGE_COMMAND.get(nxt, f"seal {nxt}"),
    )


__all__ = ["NextAction", "next_action", "STAGE_COMMAND"]
