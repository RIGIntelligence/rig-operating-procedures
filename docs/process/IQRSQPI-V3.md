# IQRSQPI v3 — Lattice-Native Control Loop (the loop `/ultraplan` runs)

Derived from the frozen source cards *IQRSQPI Control Loop v2 — Lattice-Native with the Triple QR
Grill-Loop* and *RIG App Studio — IQRSQPI v3 Idea Refinement* (`artifacts/source-cards/`). This is the
canonical idea→build control loop for RIG Operating Procedures. It governs every mission; the
`rigapp` CLI and the slash-command surface execute it; the v1000 harness enforces it.

## The loop
```
I1 Intent
  → Q1 → R → Q2 → R → Q3 → R …   (triple Q/R grill-loop: ≥3 cycles, until the ledger is DRY)
  → S  Spec
  → CPS  Critical Process Spotlight (name the 3–5 make-or-break processes & outcomes)
  → Q  Quality (40-engine energy gate, Calibration v2)
  → P  Proof (ProofPacket: real command output + artifact hash + hash-chain link)
  → I2 Integrate (files/build; outward = Gate-D typed approval)
```

## Laws (inherited from the v1000 operating doctrine + Calibration v2)
1. **No packet may be skipped, none may invent facts a prior packet didn't establish.** Missing packet
   ⇒ build stops (hard blocks). Enforced by `app_studio/checks/rig_v1000_harness.py`.
2. **Triple Q/R grill-loop, ≥3 cycles, exit only when the question ledger is DRY** — every open
   question answered or explicitly escalated. Silent ambiguity is a failed gate.
3. **Confidence is the gate, not the calendar.** A deadline may shrink scope (do less, fully); it never
   lowers the bar for "done." The done-test closes the goal.
4. **Energy = residual risk.** Advance a stage only when residual energy is below the stage gate
   (Calibration v2: honest tail-probability / hard cutoffs, not sigma theater).
5. **Critical Process Spotlight is mandatory before Quality.** The 3–5 make-or-break processes each get
   their own PLANFORGE chunk, a tighter gate SLA, and a captured **visual proof** before the mission can
   seal (see `g12_critical_visual`).
6. **Proof, never assertion.** ProofPacket carries real command outputs/hashes, artifact hashes, and a
   verifying hash-chain entry. Gate-D guards every outward/irreversible action with a typed approval.

## EVOLVE route (exactly one per mission)
`B1` deterministic/local fix · `B2` additive greenfield · `B3` brownfield change · `B4`
migration/high-blast. The selected route appears in `PlanPacket` and `EvolveRoutePacket`; B3/B4 raise
the gate bar and require approval.

## Status
v3 supersedes the v1/v2 control-loop framing. The loop is real where code enforces it (harness +
energy gate + proof); stages still needing engine code (GLIM/ESC/SPECTRA/FLOWFRAME/VERIFY-UX) are built
in later phases and dogfooded through this loop.
