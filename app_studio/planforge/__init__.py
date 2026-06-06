"""PLANFORGE — computable plan-risk gating for RIG App Studio builds.

Complements the v1000 packet harness (which checks plan-chunk *fields*) with a computable
plan-chunk *risk magnitude* (E_plan): a structurally-valid chunk that is too fat (spans many
layers/files, edits contracts, lacks tests/rollback) must be split before it is built. This is
the anti-big-bang gate. Heuristic weights (NOT JEPA/Brier-tuned — that's deferred); thresholds
are tunable constants, not learned."""
from .energy import PlanChunk, EnergyResult, chunk_energy, plan_energy, e_plan_gate, DEFAULT_THRESHOLD

__all__ = ["PlanChunk", "EnergyResult", "chunk_energy", "plan_energy", "e_plan_gate", "DEFAULT_THRESHOLD"]
