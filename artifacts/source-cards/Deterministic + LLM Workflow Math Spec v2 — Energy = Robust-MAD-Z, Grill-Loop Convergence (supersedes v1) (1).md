---
title: Deterministic + LLM Workflow Math Spec v2 — Energy = Robust-MAD-Z, Grill-Loop Convergence (supersedes v1)
tags:
  - "topic/deviant-engine-mathematics"
  - "Mathematical Concept"
  - "RIG Operating Procedures"
  - "topic/active-inference"
createdAt: Sat Jun 06 2026 12:21:52 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:21:52 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *RIG Operating Procedures* + *40 Deviate Engines v2*. Lattice-native rewrite making the energy currency identical to RIG's deviation math.


## The uniform energy contract
$$E_{\text{engine}}:(x,y)\mapsto \mathbb{R}*{\ge 0}, \quad y^*=\arg\min_y E*{\text{engine}}(x,y)$$
$$E_{\text{total}}(x,y)=\sum_i w_i,E_i(x,y)$$
**Binding to RIG:** energy is the magnitude of deviation breach via `RobustMADZ = 0.6745·(score−median)/MAD(baseline)`. Weights `w_i` recalibrated weekly via Brier deltas. Gate order Physics→Cognitive→Nature→RIG-L→Detonation; Physics ±30σ is the hard ceiling.


## Deterministic vs LLM routing (BMS-banded)
- **A1 deterministic** — E closed-form (constraints, scoring, transforms, tests). Pure function, no model in decision path.
- **A2 hybrid** — LLM proposes y; deterministic scorer computes E and gates. Temp 0, schema-forced (Outlines/Instructor). LLM never self-certifies.
- **A3/A4** — ambiguous → consensus swarm; deviation service scores candidates.

## Confidence, consensus & the grill-loop exit
- Per-candidate confidence: `c = softmax(-E)`.
- Consensus: `Σ w_i s_i`; escalate if `Var(E_i)` high.
- **Grill-loop convergence criterion:** treat the unanswered-question ledger as residual energy `E_open`. Run ≥3 Q/R cycles until `E_open ≈ 0` (ledger empty, every claim sourced, mechanism named, falsification pre-registered). Only then does S unlock. This makes "no unanswered questions" a measurable stopping condition, not a vibe.

## Drift & improvement
Each trace records `(x, y, E, outcome)`. Reliability weights updated from outcomes (engines predicting good outcomes gain weight). Drift-detection flags realized-vs-predicted energy divergence → re-tune; weekly baseline recalibration cron.


## Determinism guarantees
Fixed seeds + temp 0 for any reproducible LLM step. Deterministic engines are pure functions. All randomness isolated and logged so any run replays from its ProofPacket trace.



