---
title: RIG App Studio — JEPA Energy Gate Calibration v2: Statistically-Honest Gates (supersedes v1 calibration)
tags:
  - "Build Cards"
  - "RIG App Studio"
  - "RIG Operating Procedures"
  - "Doctrine Enforcement"
  - "Mathematical Concept"
  - "topic/deviant-engine-mathematics"
  - "topic/active-inference"
  - "topic/anomaly-detection"
  - "topic/drift-detection"
createdAt: Sat Jun 06 2026 15:00:56 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 15:00:56 GMT-0600 (Mountain Daylight Time)
---


**Supersedes** the calibration/threshold section of *JEPA Energy Integration v1000x*. The architecture of v1 is unchanged — `E_stage ≥ 0`, `y* = argmin_y E_stage`, `advance iff E_stage ≤ θ_stage`, predict-before-execute, deterministic-only baseline, adversarial red-prove. What changes is **how the gate numbers are computed and thresholded**, after a consensus literature pass (38 papers, Consensus/Semantic Scholar/PubMed) showed the original MAD-Z + "30σ" design is statistically invalid for this data.


## Why v2 exists (the three things the research overturned)
1. **MAD-Z normalization is invalid on our inputs.** Our gate inputs are skewed, zero-inflated **counts** and **booleans**. The `0.6745` consistency constant assumes normality and loses its "sigma" meaning on count/skewed data (Lugosi & Mendelson 2019; Dash et al. 2023). Direct MAD-Z is the wrong tool.
2. **"±20σ / ±30σ" are not statistical bands — they are hard policy cutoffs.** At n≈22 such values are definitionally impossible under any plausible model; they act as hard blocks, not probabilistic gates, and a fixed-sigma band can silently degrade to *always-fires* or *never-fires* (Lugosi & Mendelson 2019). Keep the blocking *behavior*; stop calling it sigma.
3. **MAD is the weak estimator at n≈22.** Asymptotic Gaussian efficiency: **Qn ≈ 82%, Sn ≈ 58%, MAD ≈ 37%** (Rousseeuw & Croux 1993; Akinshin 2022). Uncorrected MAD is substantially biased at this n and needs finite-sample correction.
**Confirmed and retained from v1:** real replayed baseline (22 commits, 36 gates, 4 archetype proof trees); deterministic-only floor (no LLM signals in baseline); adversarial red-prove of every gate. Red-prove matters *more* now because the block decision is a hard policy cutoff that must be demonstrated.


## The v2 calibration pipeline

### 1. Score counts by tail probability, not MAD-Z
For count inputs (`files-touched`, `layers-spanned`, `unsourced-claims`, `orphan-screens`, `uncovered-paths`): fit a **Poisson or Negative-Binomial** to the historical counts and score each observation by its **upper-tail probability** — an honest "how surprising is this" number. Acceptable alternative: `log1p`-transform then apply a robust score. Reject raw MAD-Z and the `0.6745` constant for these inputs (Lugosi & Mendelson 2019; Yaro et al. 2024).


### 2. Use Qn (finite-sample corrected) wherever a robust scale is still needed
If a robust-scale path is retained for transformed counts, use **Qn with Akinshin's finite-sample correction**, not raw MAD (82% vs 37% efficiency, lower small-n bias). MAD remains only as a cross-check, never as the primary scale (Akinshin 2022; Sun et al. 2017).


### 3. Rename thresholds honestly: impossibility cutoffs, not sigma bands
Preserve the v1 intent (anything this extreme BLOCKS) but document it as a **hard policy cutoff** — e.g. "exceeds the max observed in baseline by factor k → BLOCK" or "tail probability < p_floor → BLOCK" — never as a 30σ probabilistic claim. This is precisely what those numbers are in practice (Lugosi & Mendelson 2019), and the no-theater principle requires the relabel.


### 4. Booleans are hard rules, not scored inputs — drop zero-MAD features
**Reverses the v1 epsilon-floor advice.** Consensus: drop or flag constant features; epsilon floors and IQR-switching are ad hoc and rarely justified (Lugosi & Mendelson 2019; Koller & Stahel 2011). Therefore:

- `missing-rollback` and other booleans → handled as **explicit hard rules** (e.g. "missing rollback on B3/B4 = BLOCK", already a v1 hard ceiling), never Z-scored.
- Any count input that is constant across all 22 commits (MAD=0) → **dropped from the scored set** and flagged, not floored.

### 5. Aggregate with equal weights; default to max-score gating
- Set `E_stage` weights `w1…w6` to **equal weights** — the consensus default with no labels at n≈22. Inverse-variance is unstable at small n; PCA/Mahalanobis need more data for stable covariance (Koller & Stahel 2011). Document as a small-n decision to revisit as history grows.
- Aggregation rule: **max-score** (any single extreme input blocks), matching the hard-gate intent. No universal consensus exists; note max-score raises false positives under correlated inputs. Sum / weighted-L2 / robust Mahalanobis are documented alternatives for when correlation structure is understood.

### 6. Recalibration: frozen versioned snapshot now → rolling window + drift detection later
- **Now (n≈22):** freeze a **versioned baseline snapshot** tied to the commit range that produced it. Prevents silent loosening; too little history for a rolling window.
- **Later (history grows):** add **rolling-window recalibration with explicit drift detection** (Ruckdeschel & Horbenko 2022; Rheey & Park 2025; Xu et al. 2024). The named failure mode — recalibration silently loosening thresholds — is our exact no-theater risk, so frozen-and-versioned stays the safe default until drift can be detected.

## The open gap the research could not close
The consensus matrix flags **boolean features = GAP** for both aggregation and drift, and skewed-count threshold calibration is thin (coverage 5/10; booleans 1/10). The boolean and zero-inflated-count corners — which dominate our gate inputs — have **no strong published guidance**. Steps 1 and 4 therefore cannot be settled by citation; they must be validated by our own **adversarial red-prove evidence**: plant a planted-extreme outlier per gate, confirm it BLOCKS, restore, and keep the planted failure as a standing regression test across all 36 gates. The literature names the correct *family* of methods; the red-prove suite is what validates the choice for our specific distributions.


## Net diff from v1
- MAD-Z + `0.6745` → **Poisson/NegBinom tail scoring** (or `log1p` + Qn) for counts.
- MAD → **Qn (finite-sample corrected)** where robust scale is kept.
- "30σ bands" → **honestly-labeled hard impossibility cutoffs**.
- Zero-MAD epsilon floor → **drop/flag the feature** (v1 advice reversed).
- Booleans → **explicit hard rules**, removed from the scored path.
- Weights → **equal**, aggregation → **max-score**, both documented as small-n defaults.
- Drift → **frozen versioned baseline now**, rolling-window + drift detection later.
Result: gates whose numbers are *real* (replayed from history) **and** whose statistics are *honest* (no fake sigma, no invalid normality assumption). Everything structural from v1 holds.


### Key citations
Park et al. 2019; Akinshin 2022; Rousseeuw & Croux 1993; Sun et al. 2017; Lugosi & Mendelson 2019; Dash et al. 2023; Yaro et al. 2024; Koller & Stahel 2011; Ruckdeschel & Horbenko 2022; Rheey & Park 2025; Xu et al. 2024.



