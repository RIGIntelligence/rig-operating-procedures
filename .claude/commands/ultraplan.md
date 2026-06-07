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
2. Run `rigapp run full --dir <mission_dir>` — drives the mission through the whole loop: seals each
   packet in order (Guard blocks any skip/reorder, PacketStore hash-chains), runs the energy gate at Q,
   the Critical Process Spotlight (identify + g12 prove), Gate-D, and finishes on the real close —
   v1000 harness PASS + verifying hash chain. Exit 0 only on a fully verified seal; exit 81 if every
   gate passed but visual proof could not be captured (no Interceptor adapter) — honest non-pass,
   never a fake green.
3. Do **not** advance a stage until its gate passes: ledger DRY (Q/R), energy below the stage cutoff,
   critical processes spotlighted + visually proven, ProofPacket sealed.
4. Print the next legal action (`rigapp next --dir <mission_dir>`).

To seal fully, supply a real Interceptor `capture_fn` to `process.iqrsqpi.run_loop` (drives the
Interceptor skill over the running app for each critical process's visual proof).

No code before an approved, chunked PlanPacket. If information is missing, reopen the QuestionLedger.
