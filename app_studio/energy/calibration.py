"""energy/calibration.py — Calibration v2 honest statistics (supersedes MAD-Z).

Implements the math mandated by the *JEPA Energy Gate Calibration v2* card after its
38-paper consensus pass found MAD-Z + "30σ" statistically invalid for our inputs (skewed,
zero-inflated counts + booleans). What changed vs v1:

  - Counts  → scored by UPPER-TAIL PROBABILITY under a fitted Poisson / Negative-Binomial
              (honest "how surprising is this count"), NOT MAD-Z / 0.6745 (invalid on
              skewed counts — Lugosi & Mendelson 2019; Dash et al. 2023).
  - Robust scale, when still needed on log1p-transformed counts → Qn with Akinshin's
              finite-sample correction (≈82% efficiency vs MAD's ≈37% at n≈22; Rousseeuw &
              Croux 1993; Akinshin 2022). MAD kept only as a cross-check, never primary.
  - Thresholds → HONEST HARD CUTOFFS ("tail prob < p_floor → BLOCK", "> k× baseline max →
              BLOCK"), never "σ bands" (those are policy cutoffs, not probabilistic — relabel
              required by the no-theater principle).
  - Zero-MAD / constant features → DROPPED + flagged (v1 epsilon-floor advice reversed).
  - Booleans → hard rules elsewhere (gate.py), never Z-scored here.

Pure stdlib (math, statistics). Counts are small, so the Poisson/NB survival sums are exact
and cheap — no scipy. Every number here is replayable from the frozen baseline.
"""
from __future__ import annotations

import math
import statistics
from dataclasses import dataclass
from typing import Optional, Sequence

# ── distribution fits + upper-tail survival (counts) ────────────────────────────────────────


def poisson_sf_ge(k: int, lam: float) -> float:
    """Upper-tail P(X >= k) for X~Poisson(lam). Exact via the complementary CDF sum;
    stdlib-only, fine because our counts are small."""
    if lam <= 0:
        return 1.0 if k <= 0 else 0.0
    if k <= 0:
        return 1.0
    # P(X <= k-1) = sum_{i=0}^{k-1} e^-lam lam^i / i!
    cdf = 0.0
    term = math.exp(-lam)  # i = 0
    for i in range(0, k):
        if i > 0:
            term *= lam / i
        cdf += term
    return max(0.0, min(1.0, 1.0 - cdf))


def negbinom_sf_ge(k: int, r: float, p: float) -> float:
    """Upper-tail P(X >= k) for X~NegBinom(r, p), pmf P(X=i)=C(i+r-1,i) p^r (1-p)^i (number
    of failures before r successes). Uses lgamma for non-integer r. Exact summation to k-1."""
    if k <= 0:
        return 1.0
    if not (0.0 < p < 1.0) or r <= 0:
        return 1.0
    log_p = math.log(p)
    log_q = math.log1p(-p)
    cdf = 0.0
    for i in range(0, k):
        log_coeff = math.lgamma(i + r) - math.lgamma(r) - math.lgamma(i + 1)
        cdf += math.exp(log_coeff + r * log_p + i * log_q)
    return max(0.0, min(1.0, 1.0 - cdf))


@dataclass(frozen=True)
class CountFit:
    """A fitted count model + its honest dispersion verdict."""
    mean: float
    var: float
    model: str  # "poisson" | "negbinom"
    r: Optional[float] = None
    p: Optional[float] = None

    def sf_ge(self, k: int) -> float:
        if self.model == "negbinom" and self.r is not None and self.p is not None:
            return negbinom_sf_ge(k, self.r, self.p)
        return poisson_sf_ge(k, self.mean)


def fit_counts(counts: Sequence[int]) -> CountFit:
    """Fit Poisson by default; switch to Negative-Binomial when the data is overdispersed
    (var > mean), which Poisson cannot represent. Method-of-moments NB:
        r = mean^2 / (var - mean),  p = r / (r + mean).
    """
    vals = [float(c) for c in counts]
    if not vals:
        return CountFit(0.0, 0.0, "poisson")
    mean = statistics.fmean(vals)
    var = statistics.pvariance(vals) if len(vals) > 1 else 0.0
    # Overdispersed + non-degenerate → NB; else Poisson.
    if var > mean and mean > 0:
        r = mean * mean / (var - mean)
        p = r / (r + mean)
        if r > 0 and 0.0 < p < 1.0:
            return CountFit(mean, var, "negbinom", r=r, p=p)
    return CountFit(mean, var, "poisson")


# ── robust scale cross-check (Qn, Akinshin-corrected) ───────────────────────────────────────

_QN_ASYMPTOTIC = 2.2219  # Rousseeuw & Croux 1993 consistency constant for Qn under normality


def _qn_finite_sample_factor(n: int) -> float:
    """Akinshin (2022) / Rousseeuw-Croux finite-sample correction d_n for Qn. Uses the
    standard tabulated small-n factors and the n>=10 asymptotic forms (odd/even)."""
    table = {2: 0.399, 3: 0.994, 4: 0.512, 5: 0.844, 6: 0.611, 7: 0.857, 8: 0.669, 9: 0.872}
    if n in table:
        return table[n]
    if n % 2:  # odd
        return n / (n + 1.4)
    return n / (n + 3.8)


def qn_scale(values: Sequence[float]) -> float:
    """Qn robust scale estimate (Rousseeuw-Croux), finite-sample corrected. ~82% Gaussian
    efficiency vs MAD's ~37% at small n. Used only as a cross-check on log1p-transformed
    counts; never the primary gate signal."""
    vals = list(values)
    n = len(vals)
    if n < 2:
        return 0.0
    diffs = sorted(abs(vals[i] - vals[j]) for i in range(n) for j in range(i + 1, n))
    h = n // 2 + 1
    k = h * (h - 1) // 2  # k-th order statistic (1-indexed)
    if k < 1 or k > len(diffs):
        return 0.0
    return diffs[k - 1] * _QN_ASYMPTOTIC * _qn_finite_sample_factor(n)


def mad(values: Sequence[float]) -> float:
    """Raw median absolute deviation — retained ONLY as a cross-check (card §2), never the
    primary scale. A value of 0 means a constant feature (drop it; do not epsilon-floor)."""
    vals = list(values)
    if not vals:
        return 0.0
    med = statistics.median(vals)
    return statistics.median([abs(x - med) for x in vals])


def is_constant_feature(values: Sequence[float]) -> bool:
    """Card §4: a feature constant across baseline (MAD=0) is DROPPED + flagged, not floored."""
    return mad(values) == 0.0


__all__ = [
    "poisson_sf_ge", "negbinom_sf_ge", "CountFit", "fit_counts",
    "qn_scale", "mad", "is_constant_feature",
]
