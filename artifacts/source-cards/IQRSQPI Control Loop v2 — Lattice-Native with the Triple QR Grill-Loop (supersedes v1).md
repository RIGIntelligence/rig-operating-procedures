---
title: IQRSQPI Control Loop v2 — Lattice-Native with the Triple Q/R Grill-Loop (supersedes v1)
tags:
  - "RIG Architecture"
  - "RIG Operating Procedures"
  - "Doctrine Enforcement"
  - "topic/deviant-engine-mathematics"
createdAt: Sat Jun 06 2026 12:21:44 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:21:44 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** Load alongside *RIG Operating Procedures — Master Build Card*. This is the lattice-native rewrite of the v1 conceptual IQRSQPI card. It uses the real step codes, typed packets, and the energy contract — and adds the mandatory triple Q/R grill-loop.


## The 7 steps (canonical codes + packets)
| Code | Step | Energy/module role | Emits |
| --- | --- | --- | --- |
| **I1** | Intent | encode context → normalized testable intent | IntentPacket |
| **Q1** | Question | frame falsifiable questions → declared sources | QuestionPacket |
| **R** | Research | RIG retrieval, parallel fan-out, source-per-claim | ResearchPacket |
| **S** | Solution | produce artifact + named mechanism map (argmin E) | SolutionPacket |
| **Q2** | Quality | 40 engines + energy/gate verdict | QualityPacket |
| **P** | Proof | bind sources, gates, signer, timestamp, SHA-256 | ProofPacket |
| **I2** | Integrate | execute/save/route or escalate; record outcome | IntegrationPacket |

**Invariant:** every step emits a durable, typed (Pydantic v2), hash-chained packet before the next runs. No Q2 → no P. No P → no I2. Cell ID: `L<x>-D<y>-A<z>-(I1|Q1|R|S|Q2|P|I2)`.


## THE TRIPLE Q/R GRILL-LOOP (the major upgrade)
Between Q1 and S, the loop does **not** run once. It runs a **minimum of three Question↔Research cycles** in an adversarial "grill me" interrogation until zero unanswered questions or unresolved concerns remain. This is the structural-reasoning equivalent of energy minimization: keep cycling until residual energy (open questions) ≈ 0.

```text
Q1 → R → (grill) → Q1' → R' → (grill) → Q1'' → R'' → (gate) → S
        cycle 1            cycle 2             cycle 3+
```

**Grill doctrine (run each cycle):**

1. **Domain depth** — interrogate the specific problem: edge cases, failure modes, hidden assumptions, contradicting evidence, what would make this wrong.
2. **Global depth** — interrogate against the wider world: prior art, second-order effects, adjacent domains, what an expert adversary would attack.
3. **Unanswered-question ledger** — maintain an explicit list of open questions + concerns. Each cycle must shrink it. A new question discovered = another cycle.
4. **Exit gate (all must hold):** ledger empty · every claim has a source · mechanism named · falsification conditions pre-registered · confidence calibrated. Only then may S run.
5. **Floor = 3 cycles.** Trivial A1 work may satisfy in 3 fast passes; A3/A4 strategic work runs until convergence (often 5–7).
**Why three minimum:** one pass surfaces the obvious; the second exposes what the first missed; the third confirms the ledger is actually empty rather than merely unexamined. This is the "grill me" guarantee — no plan reaches Solution with an open concern.


## Design rules (energy-aware)
- **Retrieval is interleaved (RIG)** — R re-fires every grill cycle, grounding each iteration against fresh evidence.
- **Score before Produce** — nothing commits without passing the energy/cost gate (Q2); Physics ±30σ is a hard ceiling.
- **Disagreement = signal** — high inter-agent energy variance → more cycles or human escalation.
- **Improve closes the loop** — I2 logs the trace for drift-detection.
Maps to IQRSQPI²: the grill-loop is the nested rigor pass (Mechanism Map × Source-Per-Claim × Falsification × Anti-Generic × Brier) applied inside Q/R before Solution is allowed.



