---
title: EVOLVE Pipeline V1 — Greenfield Feature (B2): Additive New-Module Build
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Software Development"
  - "DevOps"
  - "RIG Operating Procedures"
createdAt: Sat Jun 06 2026 12:37:16 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:37:16 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *EVOLVE Build Loop*, *RIGForge GEV Buildout*, *Agent Roster & Routing Matrix*. Risk profile **B2**. Use when building a net-new module/feature that does not alter existing contracts (additive only).


## When this pipeline fires
- New module, endpoint, screen, or service that is purely additive.
- No edits to existing public contracts, schemas, or auth.
- Build energy resolves to B2 (moderate, low blast-radius).

## EVOLVE spine — B2 gate set
```text
E Establish    → load DoneContract + repo state; confirm additive-only (no existing-contract edits)
V Verify-intent→ triple Q/R grill-loop on spec; ledger empty before code
O Outline      → module boundaries, public interface, data contracts (new only), test plan
L Lay tests    → write failing acceptance + unit tests FIRST; DoneContract = executable
V Vet (energy) → predict E_build; confirm B2 band; reject design if blast-radius spikes → reroute B3
E Execute      → implement in isolated worktree; smallest reversible commits
G Validate/GEV → Generator(PyCode/Claude) → Evaluator(Claude) → Verifier(Codex) → Hermes judge
  Promote      → Plan→Code→Build→Test→Release→Deploy→Operate→Monitor
```


## E_build weight profile (B2 — favor velocity, guard interface cleanliness)
```text
E_build = 0.30·complexity_delta + 0.25·test_risk + 0.20·spec_drift
        + 0.15·interface_quality + 0.10·rollback_difficulty
# blast_radius low by definition; weight near 0
```

Ship threshold: standard. High `interface_quality` energy (leaky/ill-defined public API) blocks — a senior engineer protects boundaries on new code because they become tomorrow's legacy.


## B2-specific gates
1. **Additive-only assertion** — verifier confirms zero edits to existing contracts/schemas; any breach → reroute to B3.
2. **Interface review** — public surface reviewed before impl (naming, types, error model).
3. **Test coverage floor** — new code meets coverage bar; happy + error paths.
4. **Feature flag** — ship behind a flag; default off until smoke passes.
5. **No secrets, no untested path to prod** (hard ceiling).

## DevOps lifecycle
Standard staged promotion; CI lint + security scan (Arcjet); feature-flagged release; smoke test in staging worktree before prod flag flip.


## Definition of Done
```text
[ ] Additive-only verified · grill-ledger empty · tests green · coverage floor met
[ ] E_build below ship threshold · interface reviewed · flag wired
[ ] ProofPacket sealed (DoneContract + diffs + tests + verifier report)
[ ] Approval only if external side effect
```



