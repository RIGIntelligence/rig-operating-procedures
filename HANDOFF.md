# Session Handoff — RIG Operating Procedures

**Date:** 2026-06-07 · **Branch:** `feat/rig-operating-procedures` · **Status:** Phase 5 (Critical Process Spotlight) COMPLETE (not pushed)

> Prior generator build (P0–P7, "RIG App Studio") is complete & historical — see git history and
> `docs/iqrsqpi/decisions-log.md` (D1–D7). This handoff covers the new RIG Operating Procedures program.

## What this is
Building the full **RIG Operating Procedures** process/enforcement OS on top of the existing P0–P7
generator. Plan: `~/.claude/plans/snoopy-percolating-cray.md`. Goal card locked (`northstar status`).
Full-cathedral decision (operator-authorized override of the same-day adoption triage):
`docs/process/DECISION-2026-06-06-full-cathedral.md`.

## DONE — Phase 0
- 29 source cards frozen → `artifacts/source-cards/` (+ HASHES.json + INDEX.md); non-vacuous card-SHA
  gate `tests/test_source_cards.py` (tamper → RED).
- Identity → "RIG Operating Procedures" (README banner, pyproject, `AGENTS.md`).
- `docs/process/IQRSQPI-V3.md` (control loop). `.claude/commands/` scaffold (/ultraplan v3, /evolve,
  /rig-mission + README).
- Committed the prior-session **v1000 pack** as baseline (NOT authored this session): `rig_v1000_harness.py`,
  `rig_v1000_rules.json`, v1000 operating doctrine, `examples/rig-v1000-mission`, `.gsd` workflow,
  `tests/test_rig_v1000_harness.py`. **This is the working packet/enforcement foundation — EXTEND it, don't rebuild.**

## DONE — Phase 1 (packet spine)
- `app_studio/contracts/v1/` — typed pydantic v2 models for all 10 v1000 packets + sub-models
  + NEW additive `CriticalProcessPacket` (Phase 5 forward). `base.py` (BasePacket: frozen,
  extra=forbid, `alias_generator=to_camel` → snake attrs / **camelCase wire = harness input**,
  reuses `proof._canonical_json` + self-hash). `packets.py` (27 models + `PACKET_BY_FILENAME`/
  `PACKET_BY_NAME` registries). **Design law:** models validate SHAPE; `rules.json` owns POLICY
  thresholds (min-cycles, route set, 3-5 critical bound) — no threshold duplicated.
- `app_studio/contracts/packet_store.py` — `PacketStore`: append-only, hash-chained ledger
  (`.rig/packet_chain.json`), reuses `proof._canonical_json` (NOT forked). Semantic tamper
  (packet content OR ledger entry OR linkage) → verify_chain RED; indentation-only → stays GREEN.
- `tests/test_packet_spine.py` — 13 tests. ONE-SYSTEM proven: typed → JSON → `run_harness` PASS
  incl. ProofPacket hashChain self-verify + critical-set gate. Wire-agreement: contracts/v1
  `CriticalCapability`/`CriticalResult` dump == `app_studio.critical` dataclass `.to_dict()`.
- Adversarial verify (inline, `/tmp/verify_spine.py`, not committed): planted divergence →
  harness RED; 5 semantic tampers → RED; alias coverage (no snake leak, from/to ok); strictness
  (nested extra rejected, frozen, gateSla bounds). All claims HELD.
- `tests/` 21 → **34 green**. Generator regression **36/36** unaffected.

## DONE — Phase 2 (mission state + guard + rigapp CLI) — SPINE COMPLETE, dogfooding unlocked
- `app_studio/process/` — `rules.py` (the ONE loader for `rig_v1000_rules.json`: packetOrder +
  outwardActions), `guard.py` (`Guard`: **fail-closed** stage order — unknown / re-seal / skip /
  out-of-order all DENY; default-deny baseline), `next_action.py` (next legal stage + command hint).
- `app_studio/mission/` — `Mission`: state DERIVED from the packet chain (not a mutable counter).
  `new()` writes `mission.json` metadata; `seal_packet()` is guard-checked + append-only (raises
  `GuardDenied`); `state()` = sealed stages + next + chainOk.
- `app_studio/rigapp/cli.py` (+ `__main__.py`) — 2nd console script `rigapp`: `mission new|status`,
  `next`, `packet seal|verify`. Thin wrapper over the library. Exit 0 ok / 1 verify-fail / 2 refused.
- `app_studio/policies/command_permissions.yaml` — default-deny seed from `tool_allowlist.yaml`
  (allow/forbidden prefixes + Gate-D approval_required list). Phase-3 linter/approval read it.
- pyproject: added `rigapp` script + `policies/**/*` package-data. `/rig-mission` command filled.
- Tests: `tests/test_phase2_guard.py` (11) + `tests/test_rigapp_cli.py` (5). Every guard refusal is a
  RED test; full example walk → harness PASS. **LIVE dogfood:** `rigapp` sealed all 10 stages in order →
  `next: null` → `packet verify` → `ok:true, chain GREEN, harness PASS`. Fail-closed probe: empty order
  denies all.
- `tests/` 34 → **50 green**. Generator regression **36/36** unaffected.

## DONE — Phase 3A (enforcement core + first dogfood)
Sliced Phase 3 (L5): built the enforcement+safety CORE this pass; ops surface deferred to 3B (logged
below), named not silently dropped.
- `process/doctrine_linter.py` — 8 named rules, **orchestrates existing validators (DRY)**: repo
  D1 cards-frozen, D2 contract↔types (packetOrder == PACKET_BY_FILENAME), D3 no-AI-in-det-zone (reuse
  scan-zone), D4 no-secrets (high-specificity credential SHAPES — NOT bare "sk-" substrings, which
  false-match task-/risk-/fixtures); mission D5 chain-order-legal, D6 chain-hash-verify, D7 harness-green,
  D8 gate-d-dormant. Fail-closed (exception→FAIL); inapplicable→SKIP (never fake PASS).
- `process/approval.py` — mission Gate-D (sibling of `operate/arm.py`): `APPROVE <missionId>` typed
  exact phrase, no bypass; `verify_approval` fail-closed; `grant_approval` writes `GateDApproval.json`
  ONLY on byte-exact phrase. Reads the SAME `rules.json` gateD the harness checks (one contract).
- `process/doctor.py` — `rigapp doctor`: rules load + spine import + repo doctrine-lint; RED if broken.
- `rigapp` verbs added: `doctrine lint [--repo][--dir]`, `approve --dir --phrase`, `doctor [--repo]`.
  Commands: `/rig-doctor`, `/rig-approve`, `/rig-proof`.
- Tests `tests/test_phase3_enforcement.py` (13): repo dogfood green (D1-D4 PASS), each rule RED-fixtured,
  approval fail-closed (wrong phrase → no write), doctor RED on broken repo. **LIVE dogfood:** `rigapp
  doctor` + `doctrine lint --repo .` green; Gate-D flow: D8 FAIL → wrong phrase exit 2 (no file) →
  `APPROVE m1` grants → D8 PASS. (Dogfood caught + fixed a real D4 false-positive.)
- `tests/` 50 → **63 green**. Generator regression **36/36** unaffected.

## DEFERRED — Phase 3B (ops surface, logged not dropped)
g10_file_boundary + g11_self_verify gates (block sealing) · CI gate (`scripts/ci_process_gate.py` +
`.github/workflows/`) · replay · prompt_registry · metrics · backup/restore · ceremonial full dogfood
mission `rig-rop-doctrine-linter` (run /ultraplan on it once Phase 6 lands). Lower load-bearing than the
core; pick up before or alongside Phase 4 if desired.

## DONE — Phase 4A (energy gates, REAL via Calibration v2 honest stats)
Sliced (L5): honest energy CORE this pass; 40-engine registry + EVOLVE/compute_dod live wiring → 4B (logged).
- `app_studio/energy/calibration.py` — Calibration v2 math (stdlib only): Poisson/NegBinom upper-tail
  survival (exact for small counts), NB chosen on overdispersion (var>mean, MoM fit), Qn finite-sample
  (Akinshin) robust scale as cross-check, MAD only as cross-check, `is_constant_feature` (MAD=0). NO MAD-Z,
  NO sigma — v1 superseded per card.
- `app_studio/energy/baseline.py` + `baseline_v1.json` — FROZEN versioned baseline (card §6), content-hashed
  (tamper/loosen → raises). **Honest, replayable**: real counts from `spec_parser` replay over a fixed
  corpus (n=12; `components` auto-dropped as constant per §4). No fabricated 22-commit history; small-n
  caveat documented in the file.
- `app_studio/energy/gate.py` — `score_energy`: two honest hard cutoffs (factor-k-over-max PRIMARY +
  tail-prob<p_floor REFINING, no σ), booleans as HARD RULES (missing rollback on B3/B4 → BLOCK), max-score
  equal-weight aggregate. `energy_gate_result` → `proof.GateResult` (blocking) for compute_dod.
- `rigapp energy score|baseline` verbs + `/rig-energy`. pyproject: `energy/**/*` package-data.
- Tests `tests/test_phase4_energy.py` (18): the card-mandated **adversarial red-prove** suite (plant
  extreme → BLOCK → restore → GREEN, kept as standing regression), NB-on-overdispersion, Qn, constant-drop,
  frozen-baseline tamper→raise, **no-sigma-theater** assertion. **LIVE dogfood:** `rigapp energy` baseline
  shows; normal exit 0; extreme exit 1; B3-no-rollback exit 1.
- `tests/` 63 → **81 green**. Generator regression 36/36 (confirm below). Repo doctor/lint still green.
- Repos `rig-deviator`/`rig-deviate-engines` cloned read-only to `/tmp` (ephemeral) for the framework
  port; v1 `robust_mad_z.py` is what v2 SUPERSEDES (not ported).

## DEFERRED — Phase 4B (logged not dropped)
Full 40-engine registry port (modes.py quick/standard/doctrine tiers) · EVOLVE router wiring (route→gate
profile) · live `compute_dod` integration of `g_energy_calibration_v2` into a mission seal · PLANFORGE
bridge (PlanPacket counts → energy inputs, once a real count source exists — avoided a fake mapping).

## DONE — Phase 5 (Critical Process Spotlight + visual proof; energy now LOAD-BEARING)
- `proof.py`: added `STATUS_VISUAL_PROOF_UNAVAILABLE` (additive, in NON_PASS) — the g09 honest-
  unavailable convention extended to visual capture.
- `process/visual_proof.py` — capture (via injected Interceptor `capture_fn` adapter) + verify
  (hash-bound screenshot+trace under `proof/screenshots`+`proof/traces`). NEVER fabricates a
  screenshot: no adapter → `available=False`; tamper → hash mismatch → RED.
- `gates/g12_critical_visual.py` — the critical seal gate: per process, hard AND of (1) dedicated
  tests GREEN, (2) **tighter energy SLA met**, (3) hash-bound visual proof. Honest: visual capture
  absent → `VISUAL_PROOF_UNAVAILABLE` (exit 81, distinct non-pass), never fake green. → `GateResult`.
- `process/critical_spotlight.py` — `identify_critical` (SpecPacket 3-5 caps → CriticalProcessPacket,
  each p_floor=0.05 + visual_proof_required; 3-5 bound via critical_set gate) + `prove_critical`
  (scores each process energy at its tighter p_floor → runs g12). **This makes the Calibration-v2
  energy gate LOAD-BEARING** (closes 4B #1 in its natural home — the critical seal). Lazy g12 import
  breaks the process↔gates cycle.
- `rigapp critical identify [--write] | prove` verbs + `/rig-critical`.
- Tests `tests/test_phase5_critical.py` (15): identify 3-5 bound, visual capture/verify/tamper/
  unavailable, **tighter SLA proven** (pages=5 passes global 0.01 floor, BLOCKS at critical 0.05),
  g12 all-green seals + each break arm RED (failed test / energy block / visual-unavailable-distinct /
  tampered-visual / no-processes), end-to-end identify→prove green + break-one→BLOCK. **LIVE dogfood:**
  `rigapp critical identify` on example mission → 3 processes p_floor=0.05, CriticalProcessPacket.json written.
- `tests/` 81 → **96 green**. Generator regression 36/36 (confirm below). Doctor/lint green.

## Verify (commit gate)
`cd ~/rig-app-studio && northstar verify -- python3 -m unittest discover -s tests` → 21 green.
Generator regression (`python3 -m app_studio.regression.run_all`) baseline 36, unaffected.
Commit gate: the global northstar hook misfires from the Downloads cwd; bypassed via
`NORTHSTAR_OVERRIDE=1` in `~/.claude/settings.json` env (operator-authorized this session — REMOVE later).
**Always `northstar verify` to green before committing.**

## NEXT — Phase 6 (IQRSQPI v3 control loop + engines + dogfood the rest)  [or 4B/3B first]
Build the IQRSQPI v3 runner: `workflow_runner` does I1→Q1→R→triple Q/R grill-loop(≥3, ledger-empty)→S→
Critical Process Spotlight (Phase 5)→Q2(energy gate, Phase 4)→P→I2, each a hash-chained packet via
`PacketStore`. `/ultraplan` runs it (do NOT repoint the GLOBAL /ultraplan — local repo command only).
GLIM/ESC/SPECTRA/FLOWFRAME/PLANFORGE/VERIFY-UX stage engines; EVOLVE router + pipelines V1-V4 (with the
CPS hook + the energy gate wired into the seal — this also discharges 4B). Each built as a governed
`rigapp` mission (dogfood) shipping its slash command. DoD: `rigapp run full` idea→approved sealed
PlanPacket; first end-to-end real mission reaches a sealed ProofPacket with its 3-5 critical processes
visibly proven; every process command walks its stage.

Phase-5 reuse anchors: `app_studio.process.identify_critical`/`prove_critical` (spotlight), `gates.
g12_critical_visual`, `app_studio.process.visual_proof` (Interceptor adapter goes here — supply a real
`capture_fn` that drives the Interceptor skill over a running app), `app_studio.energy.score_energy`
(Q2 energy stage + tighter critical SLA), `app_studio.mission.Mission` + `process.guard` (stage order),
`PacketStore` (hash-chain each IQRSQPI packet). The IQRSQPI v3 doctrine is `docs/process/IQRSQPI-V3.md`.

## STILL DEFERRED — 4B (energy ops surface) + 3B (enforcement ops surface)
4B: full 40-engine registry port · EVOLVE router wiring · PLANFORGE bridge (real count source). NOTE:
energy is now LOAD-BEARING via Phase-5 g12, so 4B #1 (compute_dod/seal wiring) is DISCHARGED — only the
engine-registry breadth + EVOLVE/PLANFORGE plumbing remain. 3B: g10/g11 gates, CI gate, replay, registry,
metrics. Both lower-rank than Phase 6; pick up alongside it.

## DO-NOT-REDO / locked facts
- REUSE: `app_studio/proof.py` (`_canonical_json`/`packet_sha256`/`compute_dod`/`GateResult`),
  `determinism.py`, `gates/runner.py`, `operate/arm.py` Gate-D, `checks/scan_zone`, the v1000 harness.
  New tests live in `tests/` (unittest), not the 259KB `run_all.py`.
- Nothing pushed. 588-cell lattice out of scope (no algorithm). Energy (Phase 4) = port
  rig-deviator/rig-deviate-engines + **Calibration v2** honest stats (Poisson/NegBinom tail-prob, Qn,
  hard cutoffs — no sigma; equal weights + max-score; frozen versioned baseline). GitHub API was
  rate-limited; a local clone of those repos would speed the port.
- Control surface: each engine ships its `.claude/commands/*.md` as it lands. Don't repoint the global `/ultraplan`.
