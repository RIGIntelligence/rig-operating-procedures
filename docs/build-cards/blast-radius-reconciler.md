---
title: BUILD CARD — The Blast-Radius Reconciler: A Machine-Speed Action Governor for the GEV Fleet (Idempotency Keys, Saga Compensation & Concurrency Ceilings)
tags:
  - "Build Cards"
  - "RIG Architecture"
  - "AI Safety"
  - "TRiSM Governance"
  - "Multi-Agent Systems"
  - "Doctrine Enforcement"
  - "Potential Build Cards"
createdAt: Fri Jun 19 2026 06:55:23 GMT-0500 (Central Daylight Time)
updatedAt: Fri Jun 19 2026 06:55:23 GMT-0500 (Central Daylight Time)
---



## The Transformation We're Authoring
The Trezalabs six-pillar card named the unit of risk for 2026 precisely: *not a bad sentence — a bad ACTION executed at machine speed, thousands of times before anyone notices.* Every governance card defends the **decision** (GEV, Tribunal, witness-signing). None defends the **side-effect after the decision**. This card is the missing seatbelt: a runtime governor that bounds the blast radius of concurrent, irreversible actions across the ≤16-concurrent / ≤1000-per-run fleet.

Felt transformation: the operator sleeps while 50 CLI agents run overnight [3am doctrine] — and wakes to a system that *physically could not* compound a single error into a thousand.


## The Mechanism — Four Layers Between Verifier-PASS and Real-World Effect
Every effectful action passes through a typed, hash-chained packet gate:

1. **Idempotency keys** — each action carries a deterministic key; the executor dedupes. A retried/looped action is a no-op, not a re-charge. (Directly kills the "thousands of times" failure mode.)
2. **Saga compensation pairs** — every forward action registers its inverse at declaration time. No action is admitted without a registered compensating transaction → RevokePacket becomes executable, not just an audit receipt.
3. **Concurrency + rate ceilings** — per-resource token buckets; blast-radius budget `B` per run. When projected cumulative effect > B → freeze, escalate. Mirrors the Budget harness's pre-flight credit simulation, applied to *world-state* not just spend.
4. **Reconciliation loop** — a stateless reconciler (cross-family, never the actor) diffs intended-state vs. observed-state on an interval; divergence beyond θ triggers compensation + HALT.

## The Math
Blast radius as a composite energy with a hard physics ceiling:

$E_{\text{blast}} = \sum_i w_i\, E_i,\qquad \text{admit} \iff E_{\text{blast}} \leq \theta_{B}$

Use honest count statistics on action volume — Poisson / NegBin upper-tail p-value on actions-per-window (consistent with the JEPA gate v2 retirement of MAD-Z). A ≥5σ surprisal in action volume → deep review before any further effect commits. Physics-class irreversible actions (payment, deletion, external send) gated at ±30σ and routed to Mike regardless.


## Why It's Defensible
- Commodity: idempotency and sagas are known distributed-systems patterns.
- Moat: wiring them as a **mandatory governed path for autonomous agents** — where the compensating transaction is a proof obligation and the reconciler is GEV-separated — is the novel synthesis. It converts "agent governance" from decision-time to effect-time, which is where 2026 risk actually lives.

## Honest Stats, Not Vibes
Reconciler decisions logged as `(intended, observed, E_blast, decision)` into the evolution loop; reliability weights recalibrate weekly. No hidden retries — a swallowed retry is the exact thing this kills.


## Maps Onto RIG
- Bolt-on: **seatbelts + airbags at the actuator**, not the brain.
- Consumes: ProofPacket/RevokePacket, the EVOLVE B1–B4 risk crews, Budget harness.
- Feeds: Supacode Execution Floor (safe 50-agent parallelism), SHIPLOCK release swarm (revocable rollback proven, not hoped).


