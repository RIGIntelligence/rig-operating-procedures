---
title: RIG App Studio — JEPA Energy Integration v1000x: The Unified Energy Layer Over Every Proprietary Process
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "topic/deviant-engine-mathematics"
  - "Mathematical Concept"
  - "topic/active-inference"
  - "RIG Operating Procedures"
  - "Doctrine Enforcement"
createdAt: Sat Jun 06 2026 12:56:21 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:56:21 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *IQRSQPI v3*, *GLIM*, *ESC*, *SPECTRA*, *PLANFORGE*, *FLOWFRAME*, *VERIFY-UX*, *EVOLVE Build Loop*, *RIG Operating Procedures*. This card is the upgrade that makes every proprietary App Studio process run on one mathematically grounded, JEPA-native energy currency. Prose checklists become measurable energy functions with predict-before-execute and explicit convergence math.


## The core idea (why this is the 1000x move)
Every process stage stops being "a checklist an agent might skip" and becomes **an energy minimization with a hard stopping criterion**. JEPA's two principles do the work:

1. **Predict in representation space before acting** — each process predicts the *outcome embedding* of the next step and only executes the lowest-energy candidate (no thrash, no big-bang).
2. **Energy = residual risk/deviation** — unanswered questions, spec gaps, blast-radius, test risk, UX confusion all reduce to one scalar `E`. A stage may only advance when `E` falls below its gate.
```text
Global contract:  E_stage(x, y) >= 0 ;  y* = argmin_y E_stage(x, y) ;  advance iff E_stage <= θ_stage
Residual energy = open risk. Zero residual = ready to proceed. Hard ceiling = infinite energy = BLOCK.
```


## Per-process energy functions

### GLIM (Question) — E_question
Residual = unanswered/under-confident questions weighted by impact.

```text
E_question = Σ_q impact(q) · (1 − answered(q)) · (1 − confidence(q))
```

World-model step: predict which *future* build failures each open question maps to; prioritize questions with highest predicted failure energy. Gate: `E_question ≈ 0` (ledger empty or escalated). Minimum 3 grill cycles; cycle count rises until convergence.


### ESC (Research) — E_research
Residual = claims without sources + constraints still unknown + contradictions unresolved.

```text
E_research = w1·unsourced_claims + w2·unknown_constraints + w3·contradiction_count + w4·domain_gap
```

World-model step: predict the spec deltas this research will force; if predicted delta is large, research is incomplete (high energy). Gate: research must *lower* `E_spec` measurably or it wasn't research.


### SPECTRA (Spec) — E_spec
Residual = ambiguity an agent would have to invent away.

```text
E_spec = w1·undefined_roles + w2·stateless_objects + w3·failureless_workflows
       + w4·untested_routes + w5·unaudited_mutations + w6·missing_rollback(B3/B4)
```

World-model step: simulate "what would a coding agent guess here?" for each ambiguous point; each forced guess is positive energy. Gate: `E_spec <= θ_spec` (near-zero forced guesses). Hard ceiling: external side effect without approval gate = BLOCK.


### PLANFORGE (Plan) — E_plan (the highest-leverage gate)
Residual = chunk risk that predicts build failure.

```text
E_chunk = w1·layers_spanned + w2·files_touched + w3·missing_tests
        + w4·missing_rollback + w5·predicted_blast_radius + w6·ambiguity_inherited
E_plan  = max_chunk(E_chunk)        # a plan is only as safe as its riskiest chunk
```

World-model step (the anti-big-bang core): for each candidate chunking, JEPA predicts the build-success probability and downstream test perturbation *before any code*. Choose the chunking with minimum `E_plan`. **A chunk above** **θ_chunk** **must be split or escalated** — this is mathematically how the agent is prevented from building everything at once. Gate: every chunk `E_chunk <= θ_chunk` AND independently verifiable.


### FLOWFRAME (UX/Workflow) — E_ux
Residual = predicted user confusion + unsafe transitions.

```text
E_ux = w1·orphan_screens + w2·unreachable_states + w3·irreversible_unconfirmed_actions
     + w4·missing_empty/error/loading + w5·predicted_confusion + w6·a11y_gaps
```

World-model step: simulate the target user completing each task; predict drop-off/confusion per transition. A screen that doesn't map to a workflow state = orphan = positive energy = removed. Gate: every screen traces to a state transition; `E_ux <= θ_ux`.


### VERIFY-UX (Testing) — E_test (the build energy)
Residual = untested failure surface.

```text
E_test = w1·uncovered_paths + w2·uncovered_failure_states + w3·missing_regression
       + w4·missing_contract_tests + w5·a11y_unverified + w6·user_test_gap
```

Tests ARE the energy function: failing/absent tests = high energy = not shippable. World-model step: predict which untested paths are most likely to break in *your* stack from incident history; weight those highest. Gate: `E_test <= θ_test` at the tier required by risk profile.


## The composite mission energy
```text
E_mission = α·E_question + β·E_research + γ·E_spec + δ·E_plan + ε·E_ux + ζ·E_test + η·E_build
Proceed to EVOLVE execution iff each component <= its gate AND no hard-ceiling breach.
```

This is the single comparable scalar across the entire pre-build + build stack — the structural-reasoning equivalent of one typed return value for the whole factory.


## Predict-before-execute, everywhere (the JEPA discipline)
At every stage transition the agent must emit a **prediction packet** before acting:

```yaml
PredictionPacket:
  stage:
  candidate_action:
  predicted_outcome_embedding:   # what state this produces
  predicted_energy_after:        # E if we do this
  predicted_blast_radius:
  predicted_failure_modes:
  chosen: true|false             # only the argmin-energy candidate is chosen
```

The agent picks the **argmin-energy candidate**, never the first plausible one. This replaces token-style trial-and-error with latent-space planning.


## Drift = realized vs predicted energy (the learning loop)
After each run, compare predicted energy to realized outcome (incidents, rollbacks, failed tests, user confusion):

```text
drift = | E_predicted − E_realized |
If drift high → re-tune weights w_i (Brier-calibrated). The world model learns what actually
breaks in YOUR stack and gets more conservative where it has been burned.
```


## Convergence math the agent must obey (stop conditions)
```text
GLIM:     stop when E_question ≈ 0 (≥3 cycles)
ESC:      stop when research no longer lowers E_spec
SPECTRA:  stop when E_spec <= θ_spec (forced-guess count ≈ 0)
PLANFORGE:stop when max chunk E_chunk <= θ_chunk (no big-bang chunk remains)
FLOWFRAME:stop when E_ux <= θ_ux (no orphan screen, no unreachable state)
VERIFY-UX:stop when E_test <= θ_test at risk tier
EVOLVE:    execute only when E_mission below gate and hard ceiling clear
```


## Claude/Hermes operating prompt (energy-native)
```text
You operate the RIG App Studio energy layer. For every stage (GLIM, ESC, SPECTRA, PLANFORGE,
FLOWFRAME, VERIFY-UX, EVOLVE):
1. Compute the stage residual energy from its formula.
2. Emit a PredictionPacket for each candidate next action; choose the argmin-energy candidate.
3. Do NOT advance until residual energy is at or below the stage gate.
4. If a hard-ceiling condition exists (no rollback on B3/B4, secret, untested prod path,
   side effect without approval), set energy to infinite and BLOCK.
5. Never write code while E_plan has any chunk above θ_chunk — split or escalate instead.
6. After the run, record predicted vs realized energy for drift re-tuning.
Your objective is minimum mission energy at maximum documented quality, not maximum code.
```


## Why this is 1000x and not 2x
- Every process gate is now **measurable**, not a vibe — "done" has a number.
- One scalar (`E`) ranks questions, research, spec, plan, UX, tests, and build uniformly.
- Predict-before-execute kills agent thrash and big-bang builds at the math level.
- The system **learns from its own incidents** via energy-drift re-tuning — compounding conservatism exactly where the stack has failed before.
- The whole factory becomes a single energy-minimization machine wrapping deterministic gates around probabilistic LLM steps.


