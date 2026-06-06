---
title: 40 Deviate Engines as Agentic Agents v2 — Mapped to the Energy Contract & Sigma Bands (supersedes v1)
tags:
  - "topic/deviant-engine-mathematics"
  - "RIG Operating Procedures"
  - "Multi-Agent Systems"
  - "Mathematical Concept"
  - "RIG Architecture"
createdAt: Sat Jun 06 2026 12:21:45 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:21:45 GMT-0600 (Mountain Daylight Time)
---


**Cross-ref:** *RIG Operating Procedures* + *Deterministic + LLM Workflow Math Spec*. Lattice-native rewrite binding all 40 named engines to the `{output, energy, confidence, trace}` contract.


## The engine-as-agent contract
```text
Engine(input_state) -> {output, energy, confidence, trace}
E_engine(x,y) >= 0 ;  y* = argmin_y E(x,y) ;  confidence = softmax(-E)
```

**Energy = deviation breach.** Low energy = strong deviation from the generic median (desirable); high energy = collapse toward median or hard-constraint violation. Robust-MAD-Z is the scorer: `RobustMADZ = 0.6745·(score − median)/MAD(baseline)`.


## The 40 engines by layer (each becomes an agent)
**Layer 1 — Cognitive (01–20), target OUTPUT, ±20σ:** 01 Gravity Escape · 02 Reality Anchor · 03 Feynman X-Ray · 04 Mechanism Furnace · 05 Rupture Engine · 06 Collision Collider · 07 Voltage Reactor · 08 Evolutionary Memory Flywheel · 09 Memory Residue · 10 Temporal Horizon Integrity · 11 Autonomy Calibration · 12 Predictive Error Calibration · 13 Anti-Slop Auditor · 14 Specificity Gate · 15 Source-Per-Claim · 16 Falsification Pre-Register · 17 Dissent Recorder · 18 Brier Calibrator · 19 Cognitive Sovereignty · 20 Compounding Edge

**Layer 2 — Nature (21–30), target PROCESS, ±20σ:** 21 Ant Colony Pheromone · 22 Bee Foraging Allocator · 23 Slime Mold Network · 24 Genetic Diversity Pump · 25 Particle Swarm Cohesion · 26 Firefly Synchronization · 27 Resource Allocator (need×trust) · 28 Whale Spiral (WOA) · 29 Cuckoo Parasite · 30 Coral Reef Evolver (CRO-SL)

**Layer 3 — Physics (31–40), target STATE, ±30σ HARD:** 31 Quantum Tunneling · 32 Pauli Exclusion · 33 Casimir Pressure · 34 Fine-Tuning · 35 Hawking Radiation · 36 Speed of Light · 37 Absolute Zero · 38 Phase Transition · 39 Bell Entanglement · 40 Vacuum Fluctuation


## Composite energy + gate order
```text
E_total = Σ w_i E_i   (w_i tuned weekly via Brier deltas)
Gate order: Physics → Cognitive → Nature → RIG-L composite → Detonation
Any Physics ±30σ breach short-circuits the pipeline before lower layers run.
```


## Routing each engine (deterministic-before-agentic)
- **Pure deterministic (A1)** — closed-form score/rank/constraint; runs in code, zero LLM.
- **Deterministic-scored LLM (A2)** — LLM proposes, code computes E and gates; temp 0, schema-forced.
- **Debate-resolved (A3/A4)** — ambiguous; routed to the 4-agent consensus swarm; deviation service scores all candidates.

## Wiring into the swarm
Engines register as the single **Deviation Service** (not bolted per-studio). Every studio calls it as the Q2 step. Engine outputs carry energy+confidence so Hermes (Judge) weights them in consensus. Deterministic engines act as verifiers for LLM-path engines. Adaptive modes: 3-engine (quick) / 10-engine (standard) / 40-engine (doctrine/high-risk).



