# Session Handoff — RIG Operating Procedures

**Date**: 2026-06-07
**Project**: RIG Operating Procedures (extends `~/rig-app-studio` deterministic generator)
**Branch**: `feat/rig-operating-procedures`  →  remotes: `origin` (rig-app-studio), `rop` (rig-operating-procedures, private)
**Status**: COMPLETE (this session's deliverable — the deferred enforcement/ops/quality surface)

## SHIPPED this session (Phase 8 / 9 / 9B)
Every gate non-vacuous (planted RED proves it flips). Full suite **219 green**, generator regression
**36/36** real (0 stubs), `rigapp doctor` green. Commits: `b9b5e7b` (g10/g11 + EVOLVE router) ·
`1bb3e0a` (replay/prompt/metrics/backup/CI) · `6d0f2c6` (DES² + Hermes hooks) · `80676f6` (CLI wiring).

- **g10 file-boundary** + **g11 self-verify** gates (`gates/g10_*`, `gates/g11_*`) — block the seal.
- **EVOLVE router** (`evolve/router.py`) — E_build → B1-B4/hotfix, hard ceiling → BLOCK, V1-V4 gate-sets.
- **Ops surface** (`process/{replay,prompt_registry,metrics,backup}.py`, `scripts/ci_process_gate.py`,
  `.github/workflows/rig_process_gate.yml`, `prompts/registry.json`).
- **DES² amplifiers** (`deviate/amplifiers.py`, ≈6.55×/axis) + **5 Hermes hooks** (`deviate/hooks/`).
- **CLI verbs** wired: `rigapp evolve route | verify boundaries | replay | prompt | metrics | backup |
  deviate amplify | deviate hook`.

## NOT shipped / why (honest — multi-session deferred, in QUALITY-AND-DEBT.md)
1. **27 DES soft-engine canonical formulas** — Master Implementation Spec [65] still absent; the 3
   verbatim cognitive + all physics gates ARE ported; the other 27 are principled equal-weights.
2. **Real baseline corpora** (§9, 400 sets) + weekly recal — `cron` hook reports UNAVAILABLE honestly.
3. EVOLVE pipelines as Archon workflow YAML · PLANFORGE energy-bridge · real backup restore (dry-run
   by design) · longitudinal metrics.

## NEXT SLICE (single move)
Obtain Master Implementation Spec [65], port the 27 canonical soft-engine weights into
`deviate/engines/registry.py` (replace `_eq(...)`), then build the §9 baseline corpus so DES absolute
σ is real, not synthetic. Until then DES enforces the *architecture* faithfully; the soft *weights*
are principled, not canonical.

## Verify next session
`python3 -m unittest discover -s tests` (219) · `python3 -m app_studio.regression.run_all` (36/36) ·
`python3 -m app_studio.rigapp doctor --repo .` · northstar done-test: all green + pushed to `rop`.
