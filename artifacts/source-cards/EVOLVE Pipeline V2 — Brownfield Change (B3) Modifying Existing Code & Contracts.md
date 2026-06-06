---
title: EVOLVE Pipeline V2 — Brownfield Change (B3): Modifying Existing Code & Contracts
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Software Development"
  - "DevOps"
  - "topic/deviant-engine-mathematics"
createdAt: Sat Jun 06 2026 12:37:17 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:37:17 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *EVOLVE Build Loop*, *RIGForge GEV Buildout*. Risk profile **B3**. Use when a change touches existing code, contracts, or behavior — the most dangerous everyday work and where senior discipline matters most.


## When this pipeline fires
- Edits to existing modules, public APIs, shared data contracts, or behavior.
- Anything with downstream consumers. Build energy resolves to B3.

## EVOLVE spine — B3 gate set (adds blast-radius + regression)
```text
E Establish    → load DoneContract; snapshot current behavior as a baseline
V Verify-intent→ grill-loop on spec AND on the existing system (what depends on this?)
O Outline      → BLAST-RADIUS MAP: enumerate every module/contract/service/consumer affected
L Lay tests    → characterization tests on current behavior FIRST (lock what works),
                 then failing tests for the new behavior; contract tests for changed APIs
V Vet (energy) → predict E_build; blast_radius dominates; high → decompose or reroute B4
E Execute      → isolated worktree; change behind compatibility shim where possible; tiny commits
G Validate/GEV → Generator → Evaluator(scope/maintainability) → Verifier(regression+contract) → Hermes
  Promote      → staged; canary before full rollout
```


## E_build weight profile (B3 — blast-radius is king)
```text
E_build = 0.35·blast_radius + 0.25·regression_risk + 0.15·rollback_difficulty
        + 0.15·spec_drift + 0.10·complexity_delta
```

The JEPA predict-before-execute step is critical here: the world model predicts which downstream tests/consumers a change perturbs *before editing*, and rejects designs whose predicted blast-radius exceeds the B3 ceiling (auto-reroute to B4).


## B3-specific gates
1. **Characterization tests first** — lock existing behavior before changing it; no silent behavior drift.
2. **Blast-radius map required** — verifier rejects if the map is missing or incomplete.
3. **Contract tests on changed APIs** — backward-compat checked; breaking change → reroute B4.
4. **Regression replay** — historical bad-trace / incident replay must pass.
5. **Compatibility shim / deprecation path** — prefer non-breaking; if breaking, version it.
6. **Canary** — partial rollout + monitor before full.
7. **Rollback tested** before deploy.

## DevOps lifecycle
Staged promotion with canary; CI runs full regression + contract suites; monitor error budget post-canary; auto-rollback trigger on regression.


## Definition of Done
```text
[ ] Characterization tests captured baseline · blast-radius map complete
[ ] New + contract + regression tests green · no unintended behavior change
[ ] E_build below B3 ceiling · rollback tested · canary clean
[ ] ProofPacket sealed (baseline + map + diffs + regression report)
[ ] Approval for any consumer-facing contract change
```



