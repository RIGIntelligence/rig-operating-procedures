---
title: BUILD CARD — The Live-Drift Sentinel: Closing the Open Loop on the 40 Deviation Engines (Streaming Changepoint Detection over the Engine Trace Bus)
tags:
  - "Build Cards"
  - "RIG Architecture"
  - "topic/deviant-engine-mathematics"
  - "topic/drift-detection"
  - "topic/changepoint-detection"
  - "Mathematical Concept"
  - "topic/active-inference"
  - "Potential Build Cards"
createdAt: Fri Jun 19 2026 06:55:24 GMT-0500 (Central Daylight Time)
updatedAt: Fri Jun 19 2026 06:55:24 GMT-0500 (Central Daylight Time)
---



## The Transformation We're Authoring
Two cards leave the same wire dangling. The JEPA Energy Gate v2 made the gates statistically honest (Poisson/NegBin upper-tail, Qn + Akinshin) but **explicitly deferred live drift to a frozen versioned baseline + future rolling window.** The Deviation Engine Rack logs a per-engine `trace = (input, energy, decision, source)` *for drift-detection* — but **nothing consumes that trace.** This card is the consumer: a streaming sentinel that turns 40 silent trace logs into a live calibration organ.

Felt transformation: the energy gates stop being a snapshot and become a living thing — the OS *feels* when its own thresholds have gone stale.


## The Mechanism
The Deviation Service already emits a unified trace bus. The Sentinel subscribes and runs three nested clocks:

1. **Per-engine changepoint detection** — Bayesian Online Changepoint Detection (BOCPD) on each engine's energy stream. A detected changepoint = the engine's input distribution shifted; its frozen θ is now lying.
2. **Rolling robust re-scale** — maintain a rolling-window Qn (finite-sample corrected) per engine; when window scale diverges from the frozen baseline beyond tolerance, flag **stale calibration** (not an anomaly — a gate that needs re-fitting).
3. **Distinguish drift from anomaly** — the critical separation. High energy on a *stable* distribution = genuine deviation (gate works, do nothing). High energy on a *shifted* distribution = drift (gate is miscalibrated, recalibrate). Conflating these is why static gates rot.

## The Math
Surprisal under the *current* model, not the frozen one:

$S(o) = -\ln P_{t}(o),\qquad P_t = \text{rolling fit (Poisson/NegBin for counts)}$

Drift signal as KL divergence between frozen baseline and rolling window:

$D_{\text{drift}} = D_{KL}(q_{\text{window}} \,\|\, p_{\text{baseline}})$

Recalibration is itself gated: a proposed new θ must pass a golden-run regression (no loss on historical correct decisions) before it replaces the frozen value. Drift never silently moves a gate — it *proposes* a move that the verifier certifies. This keeps "nothing ships at 0σ" intact even for the gates themselves.


## Why It's Defensible
- Commodity: changepoint detection and KL drift are standard.
- Moat: applying them *to the agent's own evaluation gates* — making the deviation engines self-aware of their staleness, with recalibration itself behind a GEV-certified golden-run — closes a loop no off-the-shelf observability stack closes. This is the engine that keeps the ±20σ/±30σ bands honest over time instead of letting them ossify.

## Evolution Loop Integration
Sentinel writes `(engine_id, changepoint, D_drift, recal_proposed, recal_certified)` to the weekly recalibration log. Fix the worst-drifting engine first.


## Maps Onto RIG
- Bolt-on: the **navigation/observability system** wired to actually steer, not just display.
- Consumes: Deviation Engine Rack trace bus, JEPA Gate v2 baselines, Qn/Akinshin scale.
- Feeds: every harness whose `advance iff E_stage ≤ θ` gate now stays valid as the world moves.


