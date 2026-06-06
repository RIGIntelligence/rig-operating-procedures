---
title: Swarm Agent Doctrine v2 — 4-Agent Consensus on the RIG Roster with Grill-Loop (supersedes v1)
tags:
  - "Multi-Agent Systems"
  - "RIG Operating Procedures"
  - "Doctrine Enforcement"
  - "RIG/agents"
createdAt: Sat Jun 06 2026 12:21:49 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:21:49 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *RIG Operating Procedures*. Lattice-native rewrite mapping the 4-agent consensus onto the real RIG roster and the triple Q/R grill-loop.


## The 4-agent topology (real roster)
- **Hermes** — conductor/Judge: routes missions on the 84-coordinate lattice, owns /goal loop, runs consensus/voting, weights engine energies.
- **Claude Code** — Architect/Proposer + Critic: GoT decomposition, proposes architecture+code, self-critiques vs doctrine.
- **PiCode (or Jake/Executor)** — Grounder/Executor: tool-calls, RIG retrieval, writes files, runs build/tests deterministically.
- **Deviation Service** — the energy scorer: single service all studios call as Q2 (40 engines, Robust-MAD-Z).
Each agent loads a distinct fine-tuned adapter so specialization is real, not cosmetic. Accuracy rises with agents×rounds; 4 agents over 3+ grill cycles sits in the validated zone.


## Grill-loop as the consensus mechanism
The triple Q/R grill-loop IS the debate: Critic (Claude) attacks domain + global depth, Grounder (PiCode) pulls evidence, Judge (Hermes) tracks the unanswered-question ledger. Minimum 3 cycles; exit only when the ledger is empty.


## Harnesses (runtime scaffolding)
- **State harness** — LangGraph stateful graph + Operator Context Packet.
- **Energy harness** — Deviation Service scores every candidate; Physics ±30σ hard ceiling.
- **Retrieval harness** — interleaved RIG at each grill cycle.
- **Trace harness** — every step → ProofPacket, hash-chained, append-only (UPDATE/DELETE revoked).
- **Escalation harness** — A1 UNKNOWN→A3.1; A2 collapse→A3; A3 unresolved→A4; public action→approval.

## Doctrine / prime law
1. **No commit without a passing energy gate** (Score-before-Produce).
2. **No generator verifies itself** — generators implement, evaluators critique, verifiers decide PASS/FAIL, humans approve risky side effects.
3. **Minority-correct survives** — anti-conformity / Dissent Recorder (engine 17) prevents premature consensus collapse.
4. **Every claim grounded or flagged** — source-per-claim (engine 15).
5. **Deterministic where possible, LLM where necessary** — enforced by BMS band, not by prompt.

## Consensus math
Weighted vote `Σ w_i s_i` with per-agent reliability weights; disagreement variance `Var(E_i)` gates escalation. Quorum/supermajority thresholds scale with task criticality (tier).



