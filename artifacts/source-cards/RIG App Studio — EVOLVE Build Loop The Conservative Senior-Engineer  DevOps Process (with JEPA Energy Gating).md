---
title: RIG App Studio — EVOLVE Build Loop: The Conservative Senior-Engineer / DevOps Process (with JEPA Energy Gating)
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "RIG Operating Procedures"
  - "Software Development"
  - "DevOps"
  - "Doctrine Enforcement"
  - "topic/deviant-engine-mathematics"
createdAt: Sat Jun 06 2026 12:30:22 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:30:22 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *RIG Operating Procedures*, *RIG App Studio Master Build Card*, *RIGForge GEV Buildout*, *Agent Roster & Routing Matrix*. This card defines the **build-time** process — the engineering counterpart to IQRSQPI. IQRSQPI decides *what should exist and why*; EVOLVE governs *how it gets built safely*. IQRSQPI's Solution (S) step hands the approved spec + DoneContract to EVOLVE.


## Why a separate loop (and why several)
IQRSQPI is a reasoning/decision loop. Building software needs an engineering loop with different invariants: reversibility, blast-radius control, test-first discipline, staged promotion. Senior engineers don't use one process — they use a **family of processes keyed to change risk**. So EVOLVE has one spine and four **risk profiles** (the build-time analogue of BMS A1–A4):

| Profile | Change type | Rigor |
| --- | --- | --- |
| **B1 Trivial** | config, copy, docs, isolated pure fn | fast path: spec→test→impl→verify |
| **B2 Feature (greenfield)** | new module, additive | full EVOLVE, standard gates |
| **B3 Brownfield change** | touches existing code/contracts | full EVOLVE + contract/regression + blast-radius map |
| **B4 High-blast** | schema migration, auth, payments, infra, public API | full EVOLVE + change-advisory gate + mandatory human approval + rollback rehearsal |

Risk profile is computed, not guessed (see Build Energy below).


## The EVOLVE spine (each stage emits a typed packet + ProofPacket entry)
```text
E  Establish   → load DoneContract, repo state, constraints; resolve risk profile B1–B4
V  Verify-intent→ triple Q/R grill-loop on the SPEC (no code until question-ledger empty)
O  Outline     → design: architecture, interfaces, data contracts, blast-radius map, test plan
L  Lay tests   → write failing tests FIRST (TDD); define DoneContract acceptance as executable
V  Vet (energy)→ predict build energy of the plan BEFORE implementing; reject high-energy designs
E  Execute     → implement in an isolated worktree; smallest reversible commits
(then) Validate → Evaluate → Verify → Promote (the existing GEV + DevOps lifecycle)
```

Maps onto your existing roster: **PyCode/Claude Code = Generator**, **Claude Code = Evaluator**, **Codex = Verifier**, **Hermes = Conductor/Judge**, **Archon = process order**, **AionUI = approval**. No generator verifies itself.


## Senior-engineer practices encoded as gates
1. **Spec before code** — EVOLVE blocks implementation until the grill-loop ledger is empty (kills vibe-coding).
2. **Tests first** — acceptance criteria are executable before a line of impl; tests ARE the energy function.
3. **Smallest reversible step** — commits are atomic and revertible; no big-bang merges.
4. **Blast-radius map** — every brownfield change enumerates affected modules/contracts/services before editing.
5. **Isolation** — each mission runs in a containerized git worktree (Coasts/Sysbox), isolated ports/networks/db.
6. **Staged promotion** — Plan→Code→Build→Test→Release→Deploy→Operate→Monitor; no skipping.
7. **Reversibility first** — every B3/B4 change ships with a tested rollback + backup before apply.
8. **No secrets, no untested path to prod, no irreversible migration without backup** — hard blocks.

## Where JEPA / energy-based models actually help
**1. Build energy = a senior engineer's instinct, made computable.** A senior dev predicts "this will break" before running anything — an internal world model. Implement it as a composite energy over a candidate change:

```text
E_build = w1·test_risk + w2·blast_radius + w3·complexity_delta
        + w4·spec_drift + w5·rollback_difficulty + w6·review_history_risk
```

Low E = ship-safe; high E = slow down / escalate / decompose. Weights tuned from outcome traces (Brier). This is the build-time energy contract `argmin_y E_build(x,y)`.

**2. Predict-before-execute (the JEPA latent move).** Instead of generate→run→fail (token-style trial-and-error), the world model predicts the *outcome representation* of a change first — which tests/contracts/services it perturbs — and only executes the lowest-predicted-energy candidate. Stops agent thrashing; this is JEPA predicting in representation space rather than reconstructing every token.

**3. Risk profile = energy band.** B1–B4 are computed by thresholding E_build, exactly as BMS A1–A4 thresholds decision confidence. High predicted blast-radius auto-routes to B4 + human approval.

**4. Conservatism = hard energy ceiling.** DevOps non-negotiables (irreversible migration w/o backup, secret in commit, untested prod path) = infinite energy = blocked before execution. The "senior engineer says no" reflex, deterministic.

**5. Drift = energy divergence.** When realized post-deploy energy (incidents, rollbacks) diverges from predicted, the world model re-tunes — the system learns what actually breaks in *your* stack, getting more conservative where it has been burned.


## Multiple proprietary processes (how to add them cleanly)
Each proprietary process = a **risk profile + gate set + engine pack** over the same EVOLVE spine. Examples to encode as variants:

- **Greenfield Feature Pipeline** (B2)
- **Brownfield Change Pipeline** (B3) — adds contract tests, regression replay, blast-radius map
- **Hotfix Pipeline** — compressed EVOLVE, mandatory post-hoc full grill + retro
- **Migration/Refactor Pipeline** (B4) — expand-contract migrations, dual-write, backfill, rollback rehearsal
They share the spine, packets, GEV roster, and energy contract — they differ only in gates and engine weights. Register each as an Archon workflow YAML (like the studios).

## Definition of Done (any EVOLVE run)
```text
[ ] Risk profile resolved (B1–B4) from build energy
[ ] Grill-loop ledger empty before code; spec + DoneContract executable as tests
[ ] All tests green; blast-radius covered; no forbidden files touched; no secrets
[ ] Build energy below ship threshold; no hard-ceiling breach
[ ] Rollback tested for B3/B4; staged promotion complete
[ ] ProofPacket sealed (DoneContract + diffs + test results + verifier report, hash-chained)
[ ] Human approval for any external side effect / B4
```



