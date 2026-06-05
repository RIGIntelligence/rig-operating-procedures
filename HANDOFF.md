# Session Handoff — RIG App Studio

**Date**: 2026-06-05
**Project**: RIG App Studio (full-stack generator)
**Status**: **STRUCTURAL BUILD COMPLETE (P0 + P1–P7) — verified end-to-end. NOT pushed.**

## What's built (branch `phase-0-determinism-substrate`, 11 commits)
- **Phase 0** `9df5aa8` — determinism substrate repair (offline default, real determinism proof, deploy-seam disarm, regression de-theatered).
- **docs** `a02f008` — IQRSQPI engineering doctrine + INTENT + decisions (D1–D7) + 7-section spec + EVENT-SCHEMA + 3 visual mocks.
- **P1** `cc02605` — contracts: D7 Archetype/Owner enums, BackendSpec…, frozen app_spec.schema.json.
- **P2** `b6357db` — A1_BACKEND archetype (deterministic FastAPI generator; boots).
- **P3** `2f9b8e4` — proof backbone + real ephemeral-boot gate (Postgres → migrate → /health 200 → CRUD).
- **P4a** `d91c197` — A4_SAAS (backend+frontend via OpenAPI→TS seam + own Stripe + owner flag).
- **P4b** `18cc998` — A3_AUTOMATION (worker/scheduler/connectors/control UI).
- **P4c** `f1717a0` — A2_AI_PRODUCT (runtime AI in output, AI-free generator).
- **P5** `5c6d99f` — dormant operate lane + Gate-D `app_studio arm` verb.
- **P6** `cf7fe13` — cloud adapter (portable floor + Fly golden path + escape-hatch Protocol).
- **P7** `f2f368d` — visual shell (3 role-lenses over one event stream, spectator+replay) + engine event emission.

## Proof (independently re-verified this session)
- `python3 -m app_studio.regression.run_all` → **26/26 real, exit 0**; with `RIG_RUN_BOOT_GATE=1` → 26/26, all archetypes boot on real Postgres, zero leaked containers.
- All 4 archetypes generate (56–81 files) with server/ + ops bundle (DORMANT) + cloud infra.
- `shell/`: `npm run build` green (dist 170KB) + **37/37 vitest**.
- Every gate adversarially verified (planted-failure non-vacuity); generation offline + byte-deterministic; no-AI lint clean over ~54 Z0 modules; arm has no bypass (zero outbound proven by socket trap).

## Governance-gap closure (2026-06-05) — the 3 deferred gaps are now CLOSED
- **4 governance regression tests are now REAL, non-vacuous assertions** (stub=False): regression_001 (workflow/DoD gating — `proof.compute_dod` cannot return done past a RED blocking gate), 002 (proofpacket-runtime — a build emits `.rig/proofpacket.json`; `load_proof` RAISES on absence), 004 (sole-pass-grantor MF-6 — `compute_dod` has no soft-verdict param + gev_loop roles are distinct/downgrade-only), 006 (Gate-D — `operate.arm` refuses without the exact typed `APPROVE <run_id>`, no bypass). Each flips red under a planted violation. Deferred-stub count: **4 → 0** (all 30 tests real). `MIN_REAL_TESTS` raised 25 → 30.
- **Automation router operationIds are now IN the static openapi.json**: `openapi_emitter.inject_automation_control_ops` re-dumps `server/openapi.json` AFTER the A3 automation router wires in (called from `agents/automation/compose`), so `list_jobs/list_connectors/list_schedules/list_runs` appear in the static seam. Deterministic (byte-identical on replay); A1/A2/A4 seams unaffected. Asserted in regression_022 (i.b).
- **Console entrypoint wired**: `pyproject.toml` `[project.scripts] app_studio = "app_studio.cli:main"` — `app_studio build` / `app_studio arm` resolve to the same `main` as `python -m app_studio` (verified via editable install in a venv).

## Known limitations / honestly deferred (NOT done)
- **Base-image digests are placeholder `@sha256:000…`** (P5) — pinned-not-floating, but a real deploy needs real digests resolved.
- **k6 load gate + gates G08–G19** are later-phase per spec §15; not yet built.
- **IQRSQPI cadence was compressed**: under Mike's "build it all, don't stop", the ≥3× prototype loops were collapsed and the 5 one-way-door decisions (D1–D7) were made autonomously (biased reversible). Loop-2 mock iteration on the shell never ran.
- **Shell is V1 spectator** (no free-form steering — Phase-2, gated). Tauri desktop packaging scaffolded, not compiled (needs Rust).
- **Nothing pushed.** Whole build is local on the feature branch.

## Next steps
1. **Review + push/merge** `phase-0-determinism-substrate` (Mike's call).
2. Open the shell: `cd shell && npm install && npm run dev` (renders the recorded sample run).
3. Resolve base-image digests; implement the 4 governance gates; k6 load gate.
4. Loop-2: iterate the shell against Mike's reactions to the 3 mocks.
5. Wire `app_studio` console entrypoint for the CLI (`arm`/`build`).
