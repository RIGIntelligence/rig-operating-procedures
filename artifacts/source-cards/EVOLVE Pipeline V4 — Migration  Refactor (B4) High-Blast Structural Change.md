---
title: EVOLVE Pipeline V4 — Migration / Refactor (B4): High-Blast Structural Change
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Software Development"
  - "DevOps"
  - "Doctrine Enforcement"
createdAt: Sat Jun 06 2026 12:37:19 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:37:19 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *EVOLVE Build Loop*, *RIG App Studio Master Build Card* (IaC/DevOps). Risk profile **B4** — the most conservative pipeline. Use for schema migrations, auth/payments changes, infra changes, public-API breaks, large refactors. Mandatory human approval + rollback rehearsal.


## When this pipeline fires
- Database schema migration, data backfill, auth/identity, payments, infra/IaC, public API break, cross-cutting refactor.
- Build energy resolves to B4 (high blast-radius and/or hard reversibility cost).

## EVOLVE spine — B4 gate set (expand-contract + rehearsal + advisory)
```text
E Establish     → DoneContract + full system snapshot + backup verified restorable
V Verify-intent → deep grill-loop (5–7 cycles): domain + global; every consumer enumerated
O Outline       → EXPAND-CONTRACT plan: additive expand → dual-write/backfill → cutover → contract
                  + full blast-radius map + change-advisory brief
L Lay tests     → migration tests, data-integrity invariants, contract tests, rollback tests
V Vet (energy)  → predict E_build; B4 ceiling; ANY irreversible-without-backup = infinite energy = BLOCK
E Execute       → phased: expand (additive, reversible) → verify → dual-write → backfill → verify
                  → cutover behind flag → monitor → contract (remove old) only after soak
G Validate/GEV  → Generator → Evaluator → Verifier(data-integrity+rollback) → Hermes → AionUI approval
  Promote       → each phase independently promotable & reversible; long soak between phases
```


## E_build weight profile (B4 — reversibility + integrity dominate)
```text
E_build = 0.30·rollback_difficulty + 0.25·data_integrity_risk + 0.20·blast_radius
        + 0.15·irreversibility + 0.10·complexity_delta
```

Predict-before-execute is mandatory and phase-gated: the world model predicts integrity/consumer impact of each phase before it runs; a phase cannot start until the prior phase's predicted-vs-realized energy reconciles.


## B4-specific gates (the non-negotiables)
1. **Backup verified restorable** — not just taken; a test restore must succeed before any change.
2. **Expand-contract only** — no destructive in-place migration; old + new coexist until cutover proven.
3. **Dual-write + backfill + verify** — data parity checked before cutover.
4. **Rollback rehearsal** — rollback executed in staging on production-shaped data and proven.
5. **Change-advisory gate** — advisory brief reviewed; mandatory human approval (AionUI).
6. **Soak windows** — each phase soaks under monitoring before the next; no same-day expand→contract.
7. **Hard ceiling** — irreversible action without verified backup is BLOCKED regardless of urgency.

## DevOps lifecycle
IaC-described (Terraform/Helm), Git-reviewed; phased promotion with independent rollback per phase; full observability + data-integrity dashboards; error-budget + parity monitors gate each cutover.


## Definition of Done
```text
[ ] Backup verified restorable · deep grill-ledger empty · all consumers enumerated
[ ] Expand-contract phases each reversible · dual-write parity verified · rollback rehearsed
[ ] Migration + integrity + contract tests green · no hard-ceiling breach
[ ] Each phase soaked clean · human approval recorded · advisory brief archived
[ ] ProofPacket sealed (snapshot + plan + parity + rollback evidence, hash-chained)
```



