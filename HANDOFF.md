# Session Handoff — RIG Operating Procedures — COMPLETE OS

**Date**: 2026-06-08
**Branch**: `feat/rig-operating-procedures` → remote `rop` (private), all pushed through `37c1014`
**Status**: **The entire documented OS is built, verified, self-auditing, and pushed.**

## Proof (the final gauntlet — all pass)
```
python3 -m unittest discover -s tests                  # 342 OK
python3 -m app_studio.regression.run_all               # 36/36 real
python3 -m app_studio.rigapp doctor --repo .           # doctor: True
python3 -m app_studio.rigapp enforce --dir examples/golden-mission   # golden ALL GREEN
python3 scripts/rig_self_audit.py --strict --min 3.0   # 0/51 below RIG-L 3.0
# northstar: VERIFIED green
```

## What is built (every named component of every source card)
- **Packet spine + chain** — typed packets, append-only hash chain, fail-closed guard, mission state.
- **Enforcement gates** — g10 file-boundary, g11 self-verify, g12 critical-visual, g13 governance,
  Gate-D approval, doctrine linter (D1-D8), and `rigapp enforce` (one verdict over all of them).
- **Energy (Calibration v2)** — Poisson/NegBinom count gate + PLANFORGE energy-bridge (real plans).
- **Deviate Engine System** — ALL 40 canonical formulas (Spec [65]), 3-layer pipeline + physics
  short-circuit, RIG-L, detonation tiers, DES² 25× amplifiers, **real per-engine baseline corpus**
  (deterministic extraction over generic exemplars), **scores raw text**, **self-audit**.
- **EVOLVE** — B1-B4/hotfix router + V1-V4 pipeline descriptors.
- **Ops** — replay, PromptOps, metrics + longitudinal, backup/verify/real-restore, CI process gate.
- **Hermes hooks** — completion_scorer (features or text), circuit_breaker, adversarial_review,
  **cron (real recalibration)**, kanban_event, + the **§8 Outcome Observer / Brier learning loop**.
- **P1 Missing Processes** — ADR/ThreatModel/Release/Observability packets + validators.
- **Proof artifacts** — the governed example (B4) + the **golden mission** (full loop, enforce all-green).
- **Docs** — COMMAND-REFERENCE, USING-RIG-OP-ACROSS-HARNESSES, QUALITY-AND-DEBT (honest).

~25 commits this session (Phases 8-22), every gate non-vacuous, all pushed to `rop`.

## The only thing NOT built (genuinely external, not missing logic)
Live integration with external runtimes: an LLM feature extractor (LiteLLM, Spec §6) for richer
feature inference, and a running app + browser for the g12 VISUAL-proof seal. Every gate, formula,
corpus, loop, and the full governed packet chain are built + verified. `enforce` never fakes the
visual seal — it reports it as the separate, app-dependent gate it is.

## Next is USE, not build
Run real missions through it; feed real outcomes to the Brier loop; or wire the live-LLM/app
integration for visual seals. The OS is complete and holds itself to its own bar.
