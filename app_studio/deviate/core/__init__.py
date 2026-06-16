"""deviate.core — DES math primitives + the DeviationEngine base."""
from .base import (
    LAYER_COGNITIVE,
    LAYER_NATURE,
    LAYER_PHYSICS,
    DeviationEngine,
    EngineScore,
    weighted_blend,
)
from .math import (
    MAD_FLOOR,
    NORMALITY_CONSTANT,
    PATENT_EXAMINER_SIGMA,
    THRESHOLDS,
    bdf,
    detonation_gate,
    escalation_cost,
    mad,
    rig_l_composite,
    rig_l_label,
    robust_mad_z,
    sigma_score,
    triggers_patent_examiner,
)

__all__ = [
    "robust_mad_z", "mad", "sigma_score", "triggers_patent_examiner", "escalation_cost", "bdf",
    "rig_l_composite", "rig_l_label", "THRESHOLDS", "detonation_gate",
    "NORMALITY_CONSTANT", "MAD_FLOOR", "PATENT_EXAMINER_SIGMA",
    "DeviationEngine", "EngineScore", "weighted_blend",
    "LAYER_COGNITIVE", "LAYER_NATURE", "LAYER_PHYSICS",
]
