---
description: Calibration-v2 energy gate — honest count-surprise scoring (Poisson/NegBinom tail + hard cutoffs), no sigma theater.
---

Score a plan/mission's structural counts against the frozen, versioned energy baseline.

1. `rigapp energy baseline` — show the frozen baseline (version, n, per-feature model + max).
   It is a deterministic replay of `spec_parser` over a fixed corpus (real counts, honest n).
2. `rigapp energy score --count pages=4 --count integrations=2 [--route B3 --no-rollback]`
   — returns per-feature verdicts + the gate decision. A feature BLOCKS iff it is
   `> k×` the baseline max (primary, robust at any n) OR its fitted upper-tail probability is
   `< p_floor` (refining). Booleans (e.g. missing rollback on B3/B4) are **hard rules**, never
   scored. Aggregate is **max-score** — any single extreme input blocks. Exit 0 PASS / 1 BLOCK.

Honest-by-construction (Calibration v2): NO MAD-Z, NO "σ bands" — those are statistically invalid
on skewed zero-inflated counts. Thresholds are honestly-labeled hard cutoffs. The baseline is
frozen + content-hashed so it cannot be silently loosened; rolling-window recalibration is deferred
until there's enough history to detect drift.
