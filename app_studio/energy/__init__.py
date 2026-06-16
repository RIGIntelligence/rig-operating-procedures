"""app_studio.energy — Calibration v2 honest energy gates (Phase 4).

Poisson/NegBinom tail-prob + Qn cross-check (calibration), a frozen versioned baseline
(baseline), and the max-score/equal-weight gate with boolean hard rules (gate)."""
from .baseline import (
    BASELINE_CORPUS,
    BASELINE_VERSION,
    COUNT_FEATURES,
    baseline_path,
    compute_baseline,
    freeze_baseline,
    load_baseline,
)
from .calibration import (
    CountFit,
    fit_counts,
    is_constant_feature,
    mad,
    negbinom_sf_ge,
    poisson_sf_ge,
    qn_scale,
)
from .gate import (
    DEFAULT_K_FACTOR,
    DEFAULT_P_FLOOR,
    GATE_ID,
    GATE_VERSION,
    EnergyReport,
    FeatureVerdict,
    energy_gate_result,
    score_energy,
)

__all__ = [
    "poisson_sf_ge", "negbinom_sf_ge", "CountFit", "fit_counts", "qn_scale", "mad",
    "is_constant_feature",
    "BASELINE_VERSION", "BASELINE_CORPUS", "COUNT_FEATURES",
    "compute_baseline", "freeze_baseline", "load_baseline", "baseline_path",
    "GATE_ID", "GATE_VERSION", "DEFAULT_K_FACTOR", "DEFAULT_P_FLOOR",
    "FeatureVerdict", "EnergyReport", "score_energy", "energy_gate_result",
]
