"""app_studio.deviate — the Deviate Engine System (DES): 40 engines × 3 layers.

The quality-pressure substrate (Master Build Card): every artifact is forced to escape generic
gravity (L1 Cognitive), prove an adaptive process (L2 Nature), and obey physics-derived state
invariants (L3 Physics, hard short-circuit gates) → composite RIG-L → tier detonation gate.

DOMAIN BOUNDARY (no metric substitution): DES scores continuous bounded QUALITY (Robust-MAD-Z, its
native domain; σ are ordinal tier anchors). app_studio.energy scores skewed COUNTS (Poisson/NegBinom
tail-prob, Calibration v2). Different surfaces — see deviate/core/math.py header.
"""
from .core import (
    THRESHOLDS,
    DeviationEngine,
    EngineScore,
    bdf,
    detonation_gate,
    escalation_cost,
    rig_l_composite,
    rig_l_label,
    robust_mad_z,
)
from .engines import ALL_ENGINES, ENGINES_BY_ID, ENGINES_BY_NAME, resolve_engines
from .orchestrator import DESResult, run_des

__all__ = [
    "robust_mad_z", "bdf", "rig_l_composite", "rig_l_label", "escalation_cost",
    "detonation_gate", "THRESHOLDS", "DeviationEngine", "EngineScore",
    "ALL_ENGINES", "ENGINES_BY_ID", "ENGINES_BY_NAME", "resolve_engines",
    "DESResult", "run_des",
]
