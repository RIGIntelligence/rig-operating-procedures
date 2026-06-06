---
title: Claude + Hermes Build & Coding Process v2 — Grill-Loop Spec Hardening + Lattice Gates (supersedes v1)
tags:
  - "topic/claude"
  - "Hermes"
  - "Software Development"
  - "Technology/AI Coding Agents"
  - "RIG Operating Procedures"
createdAt: Sat Jun 06 2026 12:21:50 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:21:50 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *RIG Operating Procedures*. Lattice-native rewrite of the coding workflow with the triple Q/R grill-loop applied to spec-building.


## Role split
- **Claude Code** — Architect/Proposer + Critic: spec→GoT decomposition, proposes architecture+code, self-critiques vs doctrine.
- **Hermes** — conductor/Grounder + Consensus: routes, runs RIG retrieval, executes/tests, runs voting. (PiCode/Jake execute on the fleet.)

## The build loop = IQRSQPI on code
```text
I1 Intent   → read spec, repo state, constraints → IntentPacket
Q1/R GRILL  → triple Q/R loop on the SPEC (see below) → ResearchPacket(s)
S  Solution → architecture + code via doc-accurate codegen → SolutionPacket
Q2 Quality  → tests + lint + types + 40 engines → QualityPacket
P  Proof    → ProofPacket (sources, gates, hashes)
I2 Integrate→ write files, build, deploy-or-escalate (approval for side effects)
```


## Grill-loop hardens the spec (the major add)
Before any code is written, run ≥3 Question↔Research cycles against the spec:

- **Domain depth** — edge cases, error paths, data contracts, idempotency, failure modes, security.
- **Global depth** — prior art, library API reality (pull real signatures, never hallucinate), second-order/integration effects, what an adversary attacks.
- **Unanswered-question ledger** — every ambiguity logged; each cycle shrinks it; new question = another cycle. **No code until the ledger is empty.** This kills "vibe-coded" guesswork at the spec stage.

## Coding doctrine
- **Tests are the energy function** — failing tests = high energy = rejected before commit.
- Deterministic verification (lint, types, tests, schema, contract) gates LLM generation — non-negotiable harness steps.
- Retrieval-interleaved — real API/docs pulled each grill cycle.
- **No silent commits** — every change carries a trace + ProofPacket.
- **Repetition-to-skill** — same op 2× propose tool · 3× implement · 4× tests+ProofPacket · 5× register as RIG skill (A4→A1 crystallization).
- A1 has no model in the decision path; models enter at A2+.

## Stack
LangGraph orchestration + Claude Code & Hermes nodes + Archon YAML executor (deterministic spine) + worktree isolation + Promptfoo/DeepEval gates + Deviation Service for Q2.



