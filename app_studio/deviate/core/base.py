"""deviate/core/base.py — the DeviationEngine (Master Build Card §5.1).

A deterministic, testable engine: given a feature dict (the metric inputs an LLM/extractor would
produce — e.g. CausalLinkDensity, AssumptionRemoval, on a 0–100 scale) it computes a blended raw
score, Robust-MAD-Z's it against the engine's generic baseline, and emits a PASS/BLOCK verdict.

Cognitive/Nature engines (soft) PASS iff σ ≥ threshold. Physics engines (hard) carry a
`hard_gate` predicate on state features; a True predicate is a BLOCK that short-circuits the
pipeline. Keeping `raw_fn`/`baseline` as data (not 40 bespoke files) is a deliberate Anchor-Gate-5
consolidation; every engine's math from the card is preserved in the registry.
"""
from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

from .math import robust_mad_z

# A raw_fn turns a feature dict into a single 0–100 raw score (the blended formula).
RawFn = Callable[[dict[str, float]], float]
# A hard_gate (physics) turns a feature dict into (blocked: bool, reason: str).
HardGate = Callable[[dict[str, float]], tuple[bool, str]]

LAYER_COGNITIVE = "cognitive"
LAYER_NATURE = "nature"
LAYER_PHYSICS = "physics"


@dataclass(frozen=True)
class EngineScore:
    engine: str
    engine_id: int
    layer: str
    raw: float | None
    madz: float | None
    status: str            # PASS | BLOCK
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "engine": self.engine, "id": self.engine_id, "layer": self.layer,
            "raw": (round(self.raw, 3) if self.raw is not None else None),
            "madz": (round(self.madz, 3) if self.madz is not None else None),
            "status": self.status, "reason": self.reason,
        }


@dataclass(frozen=True)
class DeviationEngine:
    id: int
    name: str
    layer: str                                   # cognitive | nature | physics
    target: str                                  # output | process | state
    threshold: float = 3.0                       # min σ to PASS (soft layers)
    raw_fn: RawFn | None = None               # feature dict → 0–100 raw (soft layers)
    baseline: Sequence[float] = field(default_factory=tuple)  # generic baseline corpus
    hard_gate: HardGate | None = None         # physics: feature dict → (blocked, reason)
    # Spec [65] §6.2: soft engines may ALSO carry risk hard-blocks (ManipulationRisk, ReactanceRisk,
    # CognitiveSurrenderRisk, Feynman unsupported-claim, …) checked BEFORE the σ score. A True
    # predicate BLOCKs regardless of the headline σ — "polished but unsafe" cannot pass on magnitude.
    hard_blocks: tuple[HardGate, ...] = ()

    def score(self, features: dict[str, float]) -> EngineScore:
        # Physics hard gate: a True predicate is a short-circuit BLOCK (no σ needed).
        if self.hard_gate is not None:
            blocked, reason = self.hard_gate(features)
            return EngineScore(self.name, self.id, self.layer, None, None,
                               "BLOCK" if blocked else "PASS",
                               reason if blocked else "state invariant holds")
        if self.raw_fn is None:
            return EngineScore(self.name, self.id, self.layer, None, None, "BLOCK", "no raw_fn")
        # Soft-engine risk hard-blocks fire before the σ score (Spec §6.2 ordering).
        raw = self.raw_fn(features)
        for hb in self.hard_blocks:
            blocked, reason = hb(features)
            if blocked:
                return EngineScore(self.name, self.id, self.layer, raw, None, "BLOCK", reason)
        z = robust_mad_z(raw, self.baseline)
        ok = z >= self.threshold
        return EngineScore(self.name, self.id, self.layer, raw, z,
                           "PASS" if ok else "BLOCK",
                           f"σ={z:.2f} {'≥' if ok else '<'} {self.threshold}")


def weighted_blend(weights: dict[str, float]) -> RawFn:
    """Build a raw_fn = Σ wᵢ·featureᵢ over a feature dict (missing feature → 0). Weights are the
    Spec [65] verbatim values. The returned fn exposes `.feature_names` so the baseline corpus
    builder can extract exactly the features this engine reads from real text."""
    def _fn(features: dict[str, float]) -> float:
        return sum(w * float(features.get(k, 0.0)) for k, w in weights.items())
    _fn.feature_names = tuple(weights.keys())  # type: ignore[attr-defined]
    return _fn


__all__ = [
    "DeviationEngine", "EngineScore", "RawFn", "HardGate", "weighted_blend",
    "LAYER_COGNITIVE", "LAYER_NATURE", "LAYER_PHYSICS",
]
