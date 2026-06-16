"""deviate/core/math.py — DES core math primitives (Phase 7).

Faithful port of the Deviate Engine System core (Master Build Card §2, reference impl in
rodgemd1-lgtm/rig-deviator/core). Consolidated into one module (Anchor Gate-5 consolidate-don't-
proliferate) rather than seven tiny files; every formula is verbatim to the card.

  RobustMADZ = 0.6745 · (score − median(baseline)) / rawMAD      (§2.1, MAD-floored)
  SigmaScore = 0.3·structural + 0.7·behavior                     (§2.2, patent trigger ≥5σ)
  escalation = 2^|n| / 1024·3^(n−10) / 1024·3^10·5^(n−20)        (§2.3)
  BDF        = intent · |MADZ| · craft · restraint               (§2.4)
  RIG-L      = top-6 |σ| pulls, mean, risk-penalised              (§2.5)
  THRESHOLDS + detonation_gate                                    (§2.6, §4.1)

DOMAIN BOUNDARY (resolves the MAD-Z vs Calibration-v2 tension — read this):
  DES scores CONTINUOUS BOUNDED QUALITY scores (0–100 per engine) against a generic-baseline
  corpus. Robust-MAD-Z is appropriate HERE — it is the robust-z's native domain, and the σ values
  are ORDINAL TIER ANCHORS (+3 pass, +5 signature, +10 doctrine), NOT Gaussian tail-probability
  claims. The Calibration-v2 critique ("MAD-Z + 30σ is invalid") targets SKEWED ZERO-INFLATED
  COUNTS (page/file counts) — a different surface, handled by app_studio.energy (Poisson/NegBinom
  tail-prob). Neither metric is substituted for the other; each stays in its valid domain. The
  MAD_FLOOR here is the documented engineering analogue of v2's zero-MAD handling for the 0–100
  score domain (baselines vary by ≥5 points either side).
"""
from __future__ import annotations

import statistics
from collections.abc import Sequence
from typing import Any

# ── §2.1 Robust-MAD-Z ───────────────────────────────────────────────────────────────────────
NORMALITY_CONSTANT = 0.6745   # Φ⁻¹(0.75): restores standard-normal scale under MAD
MAD_FLOOR = 5.0               # 0–100 score domain: baselines vary by ≥5 points either side


def mad(values: Sequence[float]) -> float:
    """Median absolute deviation from the median (raw, no floor). 0.0 for identical inputs."""
    if not values:
        return 0.0
    med = statistics.median(values)
    return statistics.median([abs(x - med) for x in values])


def robust_mad_z(score: float, baseline_scores: Sequence[float]) -> float:
    """Robust-MAD-Z of `score` vs `baseline_scores` (the engine σ rating). MAD-floored to avoid
    division-by-zero and tiny-MAD blow-ups. No baseline → 0σ (cannot deviate from nothing)."""
    if not baseline_scores:
        return 0.0
    baseline_median = statistics.median(baseline_scores)
    raw_mad = max(mad(baseline_scores), MAD_FLOOR)
    return NORMALITY_CONSTANT * (score - baseline_median) / raw_mad


# ── §2.2 Sigma score (structural + behavioral blend) ───────────────────────────────────────
PATENT_EXAMINER_SIGMA = 5.0


def sigma_score(structural: float, behavior: float) -> float:
    """Blend structural + behavioral σ (§2.2): 0.3·structural + 0.7·behavior."""
    return 0.3 * structural + 0.7 * behavior


def triggers_patent_examiner(sigma: float) -> bool:
    return abs(sigma) >= PATENT_EXAMINER_SIGMA


# ── §2.3 Escalation ladder ─────────────────────────────────────────────────────────────────
_T_LOW, _T_MID, _T_HIGH = 10, 20, 30
_C_1024 = 2 ** _T_LOW          # 1024
_C_3_10 = 3 ** _T_LOW          # 59049


def escalation_cost(sigma: float) -> int:
    """Review cost scaling with |σ| (§2.3). Capped at σ=30 (physics hard limit)."""
    n = abs(sigma)
    if n <= _T_LOW:
        return int(2 ** n)
    if n <= _T_MID:
        return int(_C_1024 * (3 ** (n - _T_LOW)))
    n_capped = min(n, _T_HIGH)
    return int(_C_1024 * _C_3_10 * (5 ** (n_capped - _T_MID)))


# ── §2.4 BDF composite ──────────────────────────────────────────────────────────────────────
BDF_ZERO_FLOOR = 0.01


def bdf(intent: float, madz: float, craft: float, restraint: float) -> float:
    """Build/Defend/Falsify composite (§2.4): intent·|MADZ|·craft·restraint. Any of
    {intent, craft, restraint} below the zero floor blocks (returns 0.0)."""
    if intent < BDF_ZERO_FLOOR or craft < BDF_ZERO_FLOOR or restraint < BDF_ZERO_FLOOR:
        return 0.0
    return intent * abs(madz) * craft * restraint


# ── §2.5 RIG-L composite ────────────────────────────────────────────────────────────────────
def rig_l_composite(layer_sigmas: dict[str, list[float]], hard_blocks: int = 0) -> float:
    """Composite RIG-L (§2.5): mean of the top-6 |σ| pulls (sign preserved), minus a risk
    penalty of 30% per physics hard-block (capped 90%)."""
    all_sigmas: list[float] = []
    for sigmas in layer_sigmas.values():
        all_sigmas.extend(sigmas)
    if not all_sigmas:
        return 0.0
    top = sorted(all_sigmas, key=lambda s: -abs(s))[:6]
    mean_pull = sum(top) / len(top)
    risk_penalty = min(0.9, hard_blocks * 0.3)
    return round(mean_pull * (1 - risk_penalty), 2)


def rig_l_label(rig_l: float) -> str:
    if rig_l < 3.0:
        return "block"
    if rig_l < 4.0:
        return "pass_needs_strengthening"
    if rig_l < 5.0:
        return "category_rupture"
    if rig_l < 8.0:
        return "rig_signature"
    if rig_l < 10.0:
        return "frontier_artifact"
    return "doctrine_artifact"


# ── §2.6 + §4.1 Thresholds + detonation gate ───────────────────────────────────────────────
THRESHOLDS: dict[str, dict[str, Any]] = {
    "internal_note":     {"minSigma": 1,  "requiresPatentExaminer": False,        "requiresDoctrineCouncil": False},
    "internal_artifact": {"minSigma": 3,  "requiresPatentExaminer": False,        "requiresDoctrineCouncil": False},
    "client":            {"minSigma": 3,  "requiresPatentExaminer": "conditional", "requiresDoctrineCouncil": False},
    "published":         {"minSigma": 5,  "requiresPatentExaminer": True,         "requiresDoctrineCouncil": False},
    "doctrine":          {"minSigma": 8,  "requiresPatentExaminer": True,         "requiresDoctrineCouncil": True},
    "civilization":      {"minSigma": 10, "requiresPatentExaminer": True,         "requiresDoctrineCouncil": True},
}


def detonation_gate(robust_mad_z_value: float, *, patent_verdict: str = "not_required",
                    tier: str = "client") -> dict[str, Any]:
    """Tier-graded ship gate (§4.1). BLOCK below the tier's minSigma, or if a required Patent
    Examiner verdict isn't 'novel'. Returns {status, reason}."""
    if tier not in THRESHOLDS:
        return {"status": "BLOCK", "reason": f"unknown tier {tier!r}"}
    t = THRESHOLDS[tier]
    if abs(robust_mad_z_value) < t["minSigma"]:
        return {"status": "BLOCK", "reason": f"below {t['minSigma']}σ for tier {tier}"}
    if t.get("requiresPatentExaminer") is True and patent_verdict != "novel":
        return {"status": "BLOCK", "reason": "Patent Examiner verdict (novel) required"}
    return {"status": "PASS", "reason": f"meets {tier} tier"}


__all__ = [
    "NORMALITY_CONSTANT", "MAD_FLOOR", "mad", "robust_mad_z",
    "PATENT_EXAMINER_SIGMA", "sigma_score", "triggers_patent_examiner",
    "escalation_cost", "BDF_ZERO_FLOOR", "bdf",
    "rig_l_composite", "rig_l_label",
    "THRESHOLDS", "detonation_gate",
]
