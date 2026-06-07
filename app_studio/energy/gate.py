"""energy/gate.py — the Calibration v2 energy gate (max-score, equal weights, hard cutoffs).

Scores an OBSERVED set of plan/mission counts against the frozen baseline and returns a
`proof.GateResult` so it composes into `compute_dod` like every other blocking gate.

Decision (card §3/§5):
  - per count feature, two HONEST hard cutoffs (no σ language):
      * factor-k-over-max (PRIMARY, robust at any n): observed > k_factor · baseline_max → BLOCK
      * tail-probability (REFINING): P(X ≥ observed) < p_floor under the fitted model → BLOCK
  - booleans → HARD RULES, never scored: e.g. missing rollback on a B3/B4 route → BLOCK.
  - aggregate → MAX-SCORE: any single input that blocks fails the gate (equal weights; a small-n
    default the card says to revisit as history grows).
  - a feature dropped as constant in the baseline is not scored (card §4).

E_energy is reported as the worst (lowest) tail probability among scored features, so the gate
surfaces "how surprising is the most extreme input" — but the BLOCK decision is the hard-cutoff
OR, not a magnitude threshold dressed up as sigma.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

from ..proof import STATUS_FAIL, STATUS_PASS, GateResult, evidence_hash
from .baseline import load_baseline

GATE_ID = "g_energy_calibration_v2"
GATE_VERSION = "2.0.0"

# Honest hard cutoffs (documented policy values, NOT statistical bands).
DEFAULT_K_FACTOR = 3.0      # observed > 3× the max ever seen in baseline → BLOCK
DEFAULT_P_FLOOR = 0.01      # fitted upper-tail prob < 1% → BLOCK (genuinely surprising count)

# Boolean hard rules: route -> set of boolean inputs that MUST be present (True) or it BLOCKS.
# Mirrors the v1000 doctrine ceiling "missing rollback on B3/B4 = BLOCK".
ROUTE_REQUIRES_ROLLBACK = {"B3", "B4"}


@dataclass(frozen=True)
class FeatureVerdict:
    feature: str
    observed: int
    baseline_max: int
    tail_prob: float
    blocked: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "feature": self.feature, "observed": self.observed, "baselineMax": self.baseline_max,
            "tailProb": round(self.tail_prob, 6), "blocked": self.blocked, "reason": self.reason,
        }


def _score_feature(feature: str, observed: int, fmeta: dict[str, Any],
                   k_factor: float, p_floor: float) -> FeatureVerdict:
    from .calibration import CountFit

    baseline_max = int(fmeta["max"])
    fit = CountFit(
        mean=float(fmeta["mean"]), var=float(fmeta["var"]), model=str(fmeta["model"]),
        r=(float(fmeta["r"]) if fmeta.get("r") is not None else None),
        p=(float(fmeta["p"]) if fmeta.get("p") is not None else None),
    )
    tail = fit.sf_ge(int(observed))

    over_max = observed > k_factor * baseline_max
    surprising = tail < p_floor
    blocked = over_max or surprising
    if over_max:
        reason = f"{observed} > {k_factor}× baseline max ({baseline_max}) — hard cutoff BLOCK"
    elif surprising:
        reason = f"tail prob {tail:.4f} < p_floor {p_floor} — surprising-count BLOCK"
    else:
        reason = f"within baseline (tail {tail:.3f}, ≤ {k_factor}× max {baseline_max})"
    return FeatureVerdict(feature, observed, baseline_max, tail, blocked, reason)


@dataclass(frozen=True)
class EnergyReport:
    ok: bool
    e_energy: float                       # worst (lowest) tail prob among scored features
    verdicts: tuple[FeatureVerdict, ...]
    boolean_blocks: tuple[str, ...]
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok, "eEnergy": round(self.e_energy, 6),
            "verdicts": [v.to_dict() for v in self.verdicts],
            "booleanBlocks": list(self.boolean_blocks), "detail": self.detail,
        }


def score_energy(
    observed_counts: dict[str, int],
    *,
    route: Optional[str] = None,
    has_rollback: bool = True,
    k_factor: float = DEFAULT_K_FACTOR,
    p_floor: float = DEFAULT_P_FLOOR,
    baseline: Optional[dict[str, Any]] = None,
) -> EnergyReport:
    """Score observed counts + boolean route rules against the frozen baseline (max-score)."""
    base = baseline if baseline is not None else load_baseline()
    features = base.get("features", {})

    verdicts: list[FeatureVerdict] = []
    for feature, fmeta in features.items():
        observed = int(observed_counts.get(feature, 0))
        verdicts.append(_score_feature(feature, observed, fmeta, k_factor, p_floor))

    # Boolean HARD RULES (never scored): missing rollback on a high-blast route blocks.
    boolean_blocks: list[str] = []
    if route in ROUTE_REQUIRES_ROLLBACK and not has_rollback:
        boolean_blocks.append(f"missing rollback on route {route} — hard rule BLOCK")

    any_count_block = any(v.blocked for v in verdicts)
    ok = not any_count_block and not boolean_blocks
    e_energy = min((v.tail_prob for v in verdicts), default=1.0)  # worst = most surprising
    if ok:
        detail = f"energy GREEN: {len(verdicts)} features within baseline, no boolean blocks"
    else:
        blocked_feats = [v.feature for v in verdicts if v.blocked]
        detail = "energy BLOCK: " + "; ".join(
            [f"counts={blocked_feats}"] * bool(blocked_feats) + list(boolean_blocks)
        )
    return EnergyReport(ok, e_energy, tuple(verdicts), tuple(boolean_blocks), detail)


def energy_gate_result(report: EnergyReport, *, bound_to: str = "") -> GateResult:
    """Wrap an EnergyReport as a blocking proof.GateResult for compute_dod composition."""
    status = STATUS_PASS if report.ok else STATUS_FAIL
    evidence = evidence_hash(
        GATE_ID, GATE_VERSION, status,
        *(f"{v.feature}:{v.observed}:{v.blocked}" for v in report.verdicts),
        *report.boolean_blocks,
    )
    return GateResult(
        gate_id=GATE_ID,
        gate_version=GATE_VERSION,
        status=status,
        blocking=True,
        exit_code=0 if report.ok else 1,
        bound_to=bound_to,
        evidence_sha256=evidence,
    )


__all__ = [
    "GATE_ID", "GATE_VERSION", "DEFAULT_K_FACTOR", "DEFAULT_P_FLOOR",
    "FeatureVerdict", "EnergyReport", "score_energy", "energy_gate_result",
]
