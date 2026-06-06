# RIG Process Adoption — Triage (2026-06-06)

> ⚠️ **SUPERSEDED (2026-06-06)** for the energy/engine/enforcement scope by
> [`DECISION-2026-06-06-full-cathedral.md`](./DECISION-2026-06-06-full-cathedral.md). The operator
> explicitly chose to build the full RIG Operating Procedures OS after new evidence: real engine code
> in `rig-deviator`/`rig-deviate-engines` and the Calibration v2 honest-stats card. The anti-theater
> discipline below is **retained**; the "do not build the cathedral" stance is **not**.

Decision record for the 24 RIG process docs Mike handed over (EVOLVE pipelines, proprietary
processes, JEPA/energy/lattice math). Adoption policy chosen: **minimal artifacts + doctrine**
— do not build the process cathedral; keep building the app.

## Already adopted (exists + verified working in this repo)
The **v1000 process-enforcement pack** already implements most of the 24 docs — verified
`python3 -m unittest tests.test_rig_v1000_harness` → 4 tests OK:
- `app_studio/contracts/rig_v1000_rules.json` — packet order, hard blocks, grill-loop (≥3 cycles,
  empty-or-escalated), required fields, UX no-orphan-screens, plan chunk requirements, ProofPacket
  (command output + artifact hash + hash chain), Gate-D.
- `app_studio/checks/rig_v1000_harness.py` — validators for the full packet chain.
- `docs/process/RIG-APP-STUDIO-V1000-OPERATING-DOCTRINE.md` — Root Law, Hard Blocks, Energy
  Contract, Triple-QR Grill-Loop, EVOLVE B1–B4 route selection, ProofPacket standard, Gate-D, LAN rule.

⟹ The planned "packet evidence standard" and "grill-ledger schema" artifacts were **NOT rebuilt**
(already present). This is the don't-reinvent / ground-before-generate discipline working.

## Added now (the one genuinely missing, high-leverage piece)
- **`app_studio/planforge/energy.py` — computable `E_plan` chunk-risk gate.** The v1000 harness
  checks plan-chunk *fields*; it did not score chunk *risk magnitude*. E_plan does:
  `chunk_energy = 1·layers + 0.5·files + 3·contract_edits + 4·(no tests) + 2·(no rollback)`;
  `plan_energy = max(chunk_energy)`; gate FAILs (must split) if the worst chunk exceeds the
  threshold (default 6.0). Heuristic weights, NOT learned (Brier/JEPA tuning deferred).
  Tests: `tests/test_planforge.py` (5/5; fat chunk → FAIL, split → PASS; empty plan never passes).
  **Wiring (1-line, Mike to approve since the harness is his file):** call `e_plan_gate(chunks)`
  inside `rig_v1000_harness._validate_plan` and append its failure to the harness failures list.

## SKIP — theater (do not build)
- **588-cell lattice** — never defined anywhere; no algorithm, no indexing. Decorative.
- **40 named deviate engines** ("Whale Spiral", "Casimir Pressure", "Pauli Exclusion") — metaphors
  with no formulas. The weighted multi-criteria *gate concept* is fine (and E_plan is one honest
  instance); the poetic engine names without functions are cargo-cult. Define from first principles
  if ever needed.
- **±20σ / ±30σ sigma bands** — arbitrary, not derived. Usable only as "hard constraint" flags.

## LATER — defer until a real trigger
- EVOLVE Pipeline V4 (migration/B4) full IaC + parity dashboards → first real schema migration.
- FLOWFRAME UX/workflow process → first user-facing (non-tooling) app.
- JEPA Brier auto-tuning + drift re-tuning of energy weights → after baseline gates + outcome data.
- 4-agent swarm consensus orchestration → after the single-agent loop + packets are solid.
- Robust-MAD-Z deviation scorer → when a creative/deviation studio needs it (not App-Studio code gates).

## Net
~70% of the 24 docs was already implemented (v1000 pack) and works. The marginal real add was the
E_plan scorer. Everything else is either doctrine already captured in the v1000 doctrine, deferred,
or theater. No process cathedral built. Back to the rig-ide W1 build.
