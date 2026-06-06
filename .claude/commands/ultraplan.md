---
description: Run the IQRSQPI v3 control loop (idea → grilled spec → critical processes → energy gate → proof) for a RIG Operating Procedures mission.
---

Run **IQRSQPI v3** (`docs/process/IQRSQPI-V3.md`) for the current/next mission.

```
I1 Intent → Q1⇄R … (triple Q/R grill-loop, ≥3 cycles, until ledger DRY)
  → S Spec → CPS (name 3–5 critical processes) → Q (40-engine energy gate, Calib v2)
  → P Proof → I2 Integrate (Gate-D for outward actions)
```

Steps:
1. Load the locked Goal Card (`northstar status`) and the v1000 operating doctrine.
2. Run `rigapp run full` (once the CLI lands — Phase 2/6). Until then, drive the stages via the
   `rigapp` subcommands and the v1000 harness, sealing a packet per stage.
3. Do **not** advance a stage until its gate passes: ledger DRY (Q/R), energy below the stage cutoff,
   critical processes spotlighted, ProofPacket sealed.
4. Print the next legal action (`rigapp next`).

No code before an approved, chunked PlanPacket. If information is missing, reopen the QuestionLedger.
