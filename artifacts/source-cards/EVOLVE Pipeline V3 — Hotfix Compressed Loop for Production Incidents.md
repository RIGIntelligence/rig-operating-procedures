---
title: EVOLVE Pipeline V3 — Hotfix: Compressed Loop for Production Incidents
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "DevOps"
  - "Doctrine Enforcement"
  - "RIG Operating Procedures"
createdAt: Sat Jun 06 2026 12:37:18 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:37:18 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *EVOLVE Build Loop*, *Agent Roster & Routing Matrix*. A **time-compressed** EVOLVE for live production incidents. Speed is allowed to raise risk tolerance — but rigor is *deferred, never skipped*.


## When this pipeline fires
- Active production incident: outage, data risk, security exposure, broken critical path.
- Goal: smallest safe change to restore service. Build energy may be high but urgency overrides — with mandatory post-hoc reconciliation.

## EVOLVE spine — hotfix (compressed front, mandatory tail)
```text
E Establish    → confirm incident, severity, current blast; open incident ProofPacket
V Verify-intent→ ONE fast grill pass: what is the minimal safe fix? what could it worsen?
O Outline      → minimal-diff plan + explicit rollback (rollback defined BEFORE fix)
L Lay tests    → one failing test reproducing the incident (regression seed) — mandatory
V Vet (energy) → fast E_build; HARD CEILING still applies (no irreversible change w/o backup)
E Execute      → minimal reversible patch in worktree; deploy via fast-track canary
--- MANDATORY TAIL (after service restored) ---
P Post-hoc grill→ full triple Q/R grill-loop on root cause (no waiver)
R Retro        → 5-whys, incident write-up, permanent regression test, drift-weight update
```


## E_build weight profile (hotfix — reversibility above all)
```text
E_build = 0.45·rollback_difficulty + 0.30·blast_radius + 0.25·incident_worsening_risk
# complexity/spec_drift de-prioritized; the fix is minimal by mandate
```

The only energy that can override urgency to a BLOCK is the hard ceiling: **no irreversible action without a tested rollback/backup**, even mid-incident.


## Hotfix-specific gates
1. **Incident reproduction test** — a failing test that captures the bug; becomes permanent regression.
2. **Rollback-first** — rollback path defined and tested before the fix deploys.
3. **Minimal diff** — verifier rejects scope creep; fix only, refactors deferred.
4. **Fast-track canary** — deploy to a slice, watch error budget, then widen.
5. **Mandatory tail** — incident is NOT closed until post-hoc grill + retro + permanent test land. Skipping the tail is a doctrine violation.
6. **Human notified** — incident commander / Mike informed; approval async but logged.

## DevOps lifecycle
Fast-track promotion with canary + auto-rollback armed; full observability on the patched path; error-budget watch for the window post-deploy.


## Definition of Done
```text
[ ] Service restored · incident reproduced by test · rollback was tested before deploy
[ ] Minimal diff · no hard-ceiling breach · canary clean
[ ] TAIL COMPLETE: post-hoc grill done · retro written · permanent regression test merged
[ ] Drift weights updated (what broke in our stack) · incident ProofPacket sealed
```



