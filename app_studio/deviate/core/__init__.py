"""deviate.core — DES math primitives + the DeviationEngine base."""
from .math import (
    robust_mad_z, mad, sigma_score, triggers_patent_examiner, escalation_cost, bdf,
    rig_l_composite, rig_l_label, THRESHOLDS, detonation_gate,
    NORMALITY_CONSTANT, MAD_FLOOR, PATENT_EXAMINER_SIGMA,
)
from .base import (
    DeviationEngine, EngineScore, weighted_blend,
    LAYER_COGNITIVE, LAYER_NATURE, LAYER_PHYSICS,
)

__all__ = [
    "robust_mad_z", "mad", "sigma_score", "triggers_patent_examiner", "escalation_cost", "bdf",
    "rig_l_composite", "rig_l_label", "THRESHOLDS", "detonation_gate",
    "NORMALITY_CONSTANT", "MAD_FLOOR", "PATENT_EXAMINER_SIGMA",
    "DeviationEngine", "EngineScore", "weighted_blend",
    "LAYER_COGNITIVE", "LAYER_NATURE", "LAYER_PHYSICS",
]
