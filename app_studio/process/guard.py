"""process/guard.py — fail-closed stage-order guard (Phase 2).

The packet chain has ONE legal order (`rules.json` packetOrder). The guard is the gate that
decides whether a stage may be sealed *now*. It is **default-deny**: an unknown stage, a
re-seal, a skip, or any out-of-order seal is refused with a reason. The harness validates a
finished chain after the fact; the guard prevents an illegal chain from forming in the first
place. Both read the SAME packetOrder (no second order to drift).

Decision rule (a stage may seal iff ALL hold):
  - it is a known stage in packetOrder            (else: unknown -> deny)
  - it is not already sealed                      (else: append-only -> deny)
  - it is exactly the next unsealed stage         (else: out-of-order/skip -> deny)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from .rules import packet_order


@dataclass(frozen=True)
class GuardDecision:
    allowed: bool
    reason: str
    expected: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {"allowed": self.allowed, "reason": self.reason, "expected": self.expected}


class Guard:
    """Stage-order gate over a fixed packetOrder. Pass an explicit order for tests; defaults
    to rules.json (the production order)."""

    def __init__(self, order: Optional[list[str]] = None) -> None:
        self.order = list(order) if order is not None else packet_order()

    def next_stage(self, sealed: list[str]) -> Optional[str]:
        """The first stage not yet sealed, or None when the chain is complete."""
        sealed_set = set(sealed)
        for stage in self.order:
            if stage not in sealed_set:
                return stage
        return None

    def can_seal(self, stage: str, sealed: list[str]) -> GuardDecision:
        if stage not in self.order:
            return GuardDecision(False, f"unknown stage {stage!r} — default-deny")
        if stage in sealed:
            return GuardDecision(False, f"{stage} already sealed — append-only, no re-seal")
        expected = self.next_stage(sealed)
        if stage != expected:
            return GuardDecision(
                False,
                f"out of order: expected {expected!r}, got {stage!r} — no skip, no reorder",
                expected,
            )
        return GuardDecision(True, f"{stage} is the next legal stage", expected)


__all__ = ["Guard", "GuardDecision"]
