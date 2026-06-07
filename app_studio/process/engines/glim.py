"""engines/glim.py — GLIM: grill-loop question-ledger generator (Phase 6B).

Deterministic, offline. Turns >=3 rounds of (questions, answers) into a QuestionLedgerPacket
that satisfies the v1000 harness grill-loop rule (>=3 cycles, each with non-empty questions AND
answers; any open question answered or escalated). REUSES contracts/v1 — no model redefinition.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from typing import Any

from ...contracts.v1 import GrillCycle, OpenQuestion, QuestionLedgerPacket
from ...process.rules import load_rules
from ._base import EngineError


def _min_cycles() -> int:
    return int(load_rules().get("grillLoop", {}).get("minCycles", 3))


def glim_generate(rounds: list[dict[str, Any]], *, mission_id: str,
                  open_questions: list[dict[str, Any]] | None = None) -> QuestionLedgerPacket:
    """Build a QuestionLedgerPacket from grill rounds. Raises EngineError if fewer than the
    policy minimum cycles, or any round lacks questions/answers (silent ambiguity is a failed gate)."""
    min_n = _min_cycles()
    if len(rounds) < min_n:
        raise EngineError(f"GLIM: need >= {min_n} grill rounds, got {len(rounds)}")

    cycles: list[GrillCycle] = []
    for i, rnd in enumerate(rounds, start=1):
        qs = list(rnd.get("questions", []))
        ans = list(rnd.get("answers", []))
        if not qs or not ans:
            raise EngineError(f"GLIM: round {i} must have non-empty questions AND answers")
        cycles.append(GrillCycle(cycle=rnd.get("cycle", i), questions=qs, answers=ans))

    opens: list[OpenQuestion] = []
    for oq in open_questions or []:
        disposition = str(oq.get("disposition", "")).lower()
        if disposition != "escalated" and not oq.get("escalated_to") and not oq.get("escalatedTo"):
            raise EngineError("GLIM: an open question must be answered or escalated (escalatedTo)")
        opens.append(OpenQuestion(
            id=oq.get("id"), question=oq.get("question"),
            disposition=oq.get("disposition", ""), escalated_to=oq.get("escalated_to") or oq.get("escalatedTo"),
        ))

    return QuestionLedgerPacket(mission_id=mission_id, grill_loops=cycles, open_questions=opens)


__all__ = ["glim_generate", "EngineError"]
