"""evolution.py — RIG OP Standard v2 Component 6, operational.

Two loops: a fast self-healing repair ladder (run-time) and a slow self-learning improvement
contract (weekly +5x). This is the runnable core; the live signal capture (OTel/Langfuse) and
the cron are infra seams the runtime wires in. Doctrine: docs/process/RIG-OP-STANDARD-v2.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional

# The repair ladder (Component 6 self_healing) and its inviolable laws.
REPAIR_LADDER: tuple[str, ...] = (
    "run verification", "read failures", "write diagnosis", "identify minimal patch",
    "write rollback plan", "apply smallest safe fix", "re-run failed tests",
    "re-run full verification", "write ProofPacket", "write handoff",
)
LAWS: tuple[str, ...] = (
    "never hide failures", "never broaden scope", "never delete tests to pass",
)

# Component 6 improvement-contract metric pack.
METRIC_PACK: tuple[str, ...] = (
    "solve_rate", "tokens_per_solve", "p50_latency", "eval_pass_rate",
    "deviation_sigma", "escalation_rate",
)


class LawViolation(RuntimeError):
    """A proposed fix violates a self-healing law (hide failure / broaden scope / delete tests)."""


@dataclass(frozen=True)
class RepairResult:
    trigger: str
    healed: bool
    steps_run: tuple[str, ...]
    diagnosis: str
    rollback_invoked: bool
    proofpacket: Optional[dict]
    note: str


def run_repair(
    trigger: str,
    *,
    verify: Callable[[], bool],
    diagnose: Callable[[], str],
    apply_fix: Callable[[], None],
    rollback: Callable[[], None],
    deletes_tests: bool = False,
    broadens_scope: bool = False,
) -> RepairResult:
    """Walk the repair ladder. `verify()` returns True when healthy. A fix that would delete
    tests or broaden scope is refused before it runs (laws are not negotiable). If the fix does
    not restore green, rollback is invoked — degradation never reaches the operator silently."""
    if deletes_tests:
        raise LawViolation("fix deletes tests to pass — refused (law: never delete tests to pass)")
    if broadens_scope:
        raise LawViolation("fix broadens scope — refused (law: never broaden scope)")

    steps: list[str] = []
    steps.append(REPAIR_LADDER[0])  # run verification
    if verify():
        return RepairResult(trigger, healed=True, steps_run=tuple(steps),
                            diagnosis="no failure on verification", rollback_invoked=False,
                            proofpacket=None, note="nothing to heal")
    steps.append(REPAIR_LADDER[1])  # read failures
    dx = diagnose()
    steps.append(REPAIR_LADDER[2])  # write diagnosis
    steps.append(REPAIR_LADDER[3])  # identify minimal patch
    steps.append(REPAIR_LADDER[4])  # write rollback plan
    apply_fix()
    steps.append(REPAIR_LADDER[5])  # apply smallest safe fix
    steps.append(REPAIR_LADDER[6])  # re-run failed tests
    healed = verify()
    steps.append(REPAIR_LADDER[7])  # re-run full verification
    if not healed:
        rollback()
        return RepairResult(trigger, healed=False, steps_run=tuple(steps), diagnosis=dx,
                            rollback_invoked=True, proofpacket=None,
                            note="fix did not restore green — rolled back (degradation contained)")
    packet = {"trigger": trigger, "diagnosis": dx, "ladder": list(steps), "verified": True}
    steps.append(REPAIR_LADDER[8])  # write ProofPacket
    steps.append(REPAIR_LADDER[9])  # write handoff
    return RepairResult(trigger, healed=True, steps_run=tuple(steps), diagnosis=dx,
                        rollback_invoked=False, proofpacket=packet, note="healed + sealed")


# ----- self-learning / improvement contract (the weekly +5x engine) -----

@dataclass(frozen=True)
class ImprovementProofPacket:
    primary_metric: str
    before: float
    after: float
    factor: float
    target_factor: float
    met: bool

    def summary(self) -> str:
        verb = "MET" if self.met else "MISSED"
        return (f"{self.primary_metric}: {self.before:g} -> {self.after:g} "
                f"({self.factor:.2f}x vs {self.target_factor:g}x target) — {verb}")


def improvement_factor(before: float, after: float) -> float:
    """How much the primary metric moved. Higher-is-better metrics only; invert before calling
    for lower-is-better metrics (latency, tokens, escalation)."""
    if before <= 0:
        return float("inf") if after > 0 else 1.0
    return after / before


def seal_improvement(primary_metric: str, before: float, after: float,
                     target_factor: float = 5.0) -> ImprovementProofPacket:
    f = improvement_factor(before, after)
    return ImprovementProofPacket(primary_metric, before, after, f, target_factor, met=f >= target_factor)


def flag_for_redesign(weekly_packets: list[ImprovementProofPacket], consecutive: int = 2) -> bool:
    """A procedure that does not improve >= its target for N consecutive weeks is flagged for
    redesign. Looks at the most recent `consecutive` weeks."""
    if len(weekly_packets) < consecutive:
        return False
    return all(not p.met for p in weekly_packets[-consecutive:])
