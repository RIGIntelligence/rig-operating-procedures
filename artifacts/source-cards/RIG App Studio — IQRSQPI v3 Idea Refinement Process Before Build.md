---
title: RIG App Studio — IQRSQPI v3 Idea Refinement Process Before Build
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "RIG Architecture"
  - "Doctrine Enforcement"
createdAt: Sat Jun 06 2026 12:52:31 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:52:31 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This is the pre-build operating process for turning raw ideas into build-ready missions. It strengthens IQRSQPI specifically for application development so Claude Code, Hermes, PyCode, and Codex do not jump from vague intent to code.


## Prime law
No app build starts from an idea. Every app build starts from a **refined mission** with a typed IntentPacket, QuestionPacket, ResearchPacket, SpecPacket, PlanPacket, DoneContract, and ProofPacket folder.

IQRSQPI remains the reasoning chain:

```text
I1 Intent → Q1 Question → R Research → S Spec/Solution → Q2 Quality → P Proof → I2 Integrate
```

For App Studio, the **S step is split into Spec + Plan** before EVOLVE begins:

```text
Idea
→ IntentPacket
→ QuestionPacket
→ ResearchPacket
→ SpecPacket
→ PlanPacket
→ DoneContract
→ EVOLVE build loop
```


## I1 — Intent refinement
The idea must become a bounded mission.

Required outputs:

- app_name
- target_user
- user_wound
- job_to_be_done
- desired_outcome
- non_goals
- constraints
- success_definition
- risk_level
- proposed EVOLVE profile: B1/B2/B3/B4
Hard blocks:

- target user unclear
- wound generic
- success definition vague
- no non-goals
- unknown data/security implications

## Q1/R — Triple grill-loop
Before spec or plan, the idea must survive at least **three Question↔Research grill cycles**:

```text
Q/R-1: obvious questions
Q/R-2: domain expert objections
Q/R-3: global / architecture / user / DevOps concerns
```

Each cycle updates the unanswered-question ledger. No SpecPacket may be produced until the ledger is empty or explicitly escalated.


## S — Spec + Plan split
For App Studio, Solution is not “build the app.” Solution means:

1. **SpecPacket** — what should be built.
2. **PlanPacket** — how it should be built safely.
3. **DoneContract** — what proves the build is done.

## Q2 — Quality gate before EVOLVE
Run quality checks before handing to the coding agents:

- clarity gate
- feasibility gate
- dependency gate
- UX/workflow gate
- testing gate
- security/privacy gate
- deployment gate
- rollback gate
- proof gate

## P — ProofPacket
The pre-build ProofPacket must contain:

- intent summary
- question ledger
- research sources
- spec version
- plan version
- risk profile
- DoneContract
- approval state

## I2 — Integrate into EVOLVE
Only after the above does Hermes route to EVOLVE:

```text
IQRSQPI complete → EVOLVE router → B1/B2/B3/B4 pipeline → GEV execution
```


## Definition of ready for build
```text
[ ] IntentPacket complete
[ ] Triple Q/R grill-loop complete
[ ] Question ledger empty or escalated
[ ] ResearchPacket source-backed
[ ] SpecPacket approved
[ ] PlanPacket chunked into management units
[ ] DoneContract executable as tests
[ ] EVOLVE risk profile selected
[ ] ProofPacket folder initialized
```



