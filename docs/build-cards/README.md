# Governance Build Cards (Proposed)

Architecture proposals for governance and self-improvement subsystems that bolt onto the
RIG Operating Procedures spine. These are **conceptual build cards** — the "why / mechanism /
math / RIG mapping" form — not the machine-readable generator cards in [`/cards`](../../cards).
Status for all four: **Potential / not yet built.**

Each card follows the same shape: the transformation it authors, the mechanism, the math that
makes it honest, why it's defensible vs. commodity, and how it maps onto the existing RIG stack
(ProofPacket / RevokePacket, GEV separation, EVOLVE crews, the deviation-engine rack).

| Card | What it governs | Closes |
|------|-----------------|--------|
| [Blast-Radius Reconciler](blast-radius-reconciler.md) | Effect-time action safety for the GEV fleet — idempotency keys, saga compensation pairs, concurrency/rate ceilings, reconciliation loop | The gap between verifier-PASS and real-world side effect |
| [Blend Search Governor](blend-search-governor.md) | Conceptual blending as a scored, reproducible engine — anti-unification + measurable F-T optimality + MAP-Elites + GEV certification | The two open problems: optimality principles weren't measurable; no search to prune the blend space |
| [Crystallization Verifier](crystallization-verifier.md) | Autonomous L3→L4 skill promotion without the A1 human gate — six proof obligations, counterfactual delta, boundary re-derivation | The bottleneck where L3 observations can't become L4 skills without Mike's approval |
| [Live-Drift Sentinel](live-drift-sentinel.md) | Streaming changepoint detection over the deviation-engine trace bus — keeps energy-gate thresholds honest as the world moves | The dangling wire: per-engine drift traces were logged but nothing consumed them |

## Common spine

All four assume the RIG invariants already in `docs/process/`:

- **GEV separation** — generator, evaluator, verifier are distinct model families ([ADVERSARIAL-VERIFICATION](../process/ADVERSARIAL-VERIFICATION.md)).
- **Proof or it didn't happen** — hash-chained ProofPacket, with a RevokePacket rollback path ([PROOF-OR-IT-DIDNT-HAPPEN](../process/PROOF-OR-IT-DIDNT-HAPPEN.md)).
- **Nothing ships at 0σ** — including skills, blends, and recalibrated gates themselves.
- **Gate-D** — destructive / payment / external-send / public actions stay behind a human approval token ([GATE-D](../process/GATE-D.md)).
