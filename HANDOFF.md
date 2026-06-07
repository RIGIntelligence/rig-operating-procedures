# Session Handoff — RIG Operating Procedures

**Date:** 2026-06-07 · **Branch:** `feat/rig-operating-procedures` · **Status:** Phase 7A (Deviate Engine System) COMPLETE — PUSHED to private `rig-operating-procedures`

## PUSHED (Gate-D, operator-authorized)
Remote `rop` = `github.com/rodgemd1-lgtm/rig-operating-procedures` (PRIVATE), default branch
`feat/rig-operating-procedures`. All commits through Phase 7A pushed. `origin` (rig-app-studio) untouched.

## Cross-harness usage + quality/debt — DOCS WRITTEN
- `docs/process/USING-RIG-OP-ACROSS-HARNESSES.md` — how Claude / Hermes / Codex each use the OS
  (CLI + slash commands + library; Hermes hooks; Codex as independent reviewer).
- `docs/process/QUALITY-AND-DEBT.md` — code is clean (0 TODO, no silent failures, 141 tests); the
  real gaps are UNBUILT SCOPE (per-engine formulas from Spec [65], DES² amplifiers, real baselines,
  Hermes hooks, g10/g11/CI/EVOLVE-router) — none load-bearing for the core thesis.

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

## DONE — Phase 6A (IQRSQPI v3 control-loop runner — the capstone)
Sliced (L5): the LOOP RUNNER + end-to-end dogfood this pass; the 6 proprietary content-engines
(GLIM/ESC/SPECTRA/FLOWFRAME/VERIFY-UX) + EVOLVE V1-V4 pipelines + cockpit → 6B (logged). The capstone
proves "the packet chain is the only executable path" without needing novel content generators.
- `process/iqrsqpi.py` — `run_loop`: drives a mission through I1→Q⇄R→S→CPS→Q(energy)→P→I2 by
  ORCHESTRATING the built layers (DRY, no re-impl): Mission+Guard+PacketStore (order+hash-chain),
  rig_v1000_harness (grill≥3 + full validity — the authority), identify_critical+g12 (3-5 critical +
  seal), score_energy (residual-risk Q gate), visual_proof capture_fn (Interceptor adapter),
  verify_approval (Gate-D). Real close = harness PASS + verifying chain. Lazy mission import breaks the
  mission↔process cycle. Energy counts pulled from REAL sealed packets (UX screens → pages), not invented.
- `rigapp run full --dir <m>` + `/ultraplan` updated (the loop is now real). Exit 0 = fully verified seal;
  exit 81 = every gate green but visual proof uncaptured (no adapter) — honest non-pass, never fake green;
  exit 1 = a gate failed.
- Tests `tests/test_phase6_iqrsqpi.py` (6): full seal WITH adapter (all 10 stages in order, harness PASS,
  chain GREEN, energy ok, cps_prove pass); honest-unavailable WITHOUT adapter (everything green but
  sealed_and_verified=False, status visual_proof_unavailable — no fake green); break arms (missing packet
  halts, broken critical test → cps_prove fail, tampered chain → not GREEN). **LIVE dogfood:** `rigapp run
  full` over example mission → exit 81 honest (10/10 sealed, harness PASS, chain GREEN, energy ok, visual
  unavailable); with fake capture_fn → full seal exit 0.
- `tests/` 96 → **102 green**. Generator regression 36/36 (confirm below). Doctor/lint green.

## DEFERRED — 6B + 4B + 3B (all logged, none dropped)
6B: content-engines GLIM/ESC/SPECTRA/FLOWFRAME/VERIFY-UX (GENERATE packets; the runner ENFORCES given
packets) · EVOLVE pipelines V1-V4 · cockpit/metrics surface. 4B: 40-engine registry breadth · EVOLVE
router · PLANFORGE count-bridge (energy seal-wiring DONE via Phase 5 g12). 3B: g10/g11 gates · CI gate ·
replay · prompt_registry · backup/restore. Production visual proof needs a real Interceptor `capture_fn`
wired into `run_loop` (the adapter seam exists; the bridge is 6B).

## DONE — Phase 6B (the 6 content-engines — GENERATE side of the loop)
- `app_studio/process/engines/` — 6 deterministic, offline packet generators (input → typed packet
  that passes the harness), reusing contracts/v1 (no model redefinition) + one shared `_base.EngineError`:
  GLIM→QuestionLedgerPacket (≥3 grill cycles), ESC→ResearchPacket (sourced claims), SPECTRA→SpecPacket
  (3-5 critical via shared critical_set_gate), FLOWFRAME→UXWorkflowPacket (no-orphan check), PLANFORGE→
  PlanPacket (independently-verifiable chunks), VERIFY-UX→TestPlanPacket (checks). Each raises EngineError
  on bad input (non-vacuity).
- Tests `tests/test_phase6b_engines.py` (16): each engine valid→re-validates + non-vacuity arm raises;
  **CAPSTONE — the 6 engines GENERATE the middle packets → assembled mission → v1000 harness PASS**
  (generate side feeds enforce side end-to-end). Chain verifies, ProofPacket unmodified (cap ids aligned
  so its hashChain self-verify holds).
- Process note (honest): the schema-workflow fan-out (6 parallel agents) FAILED twice (agents returned 0
  tokens, never called StructuredOutput — same harness issue as the Phase-1 adversarial workflow). L6
  two-strike honored: stopped the workflow path, built all 6 engines directly (deterministic, contracts
  known). No agent files were produced/committed.
- `tests/` 105 → **121 green**. Generator regression 36/36 unaffected. Doctor/lint green.

## Verify (commit gate)
`cd ~/rig-app-studio && northstar verify -- python3 -m unittest discover -s tests` → 21 green.
Generator regression (`python3 -m app_studio.regression.run_all`) baseline 36, unaffected.
Commit gate: the global northstar hook misfires from the Downloads cwd; bypassed via
`NORTHSTAR_OVERRIDE=1` in `~/.claude/settings.json` env (operator-authorized this session — REMOVE later).
**Always `northstar verify` to green before committing.**

## NEXT — the 6-phase core is COMPLETE. Remaining = optional deferred surfaces (6B/4B/3B above).
The RIG Operating Procedures OS is built end-to-end: typed packet spine → mission/guard → enforcement
(linter/approval/doctor) → Calibration-v2 energy → Critical Process Spotlight + visual proof → IQRSQPI v3
loop runner. `rigapp run full` enforces the whole chain and seals on real proof. No deferred item is
load-bearing for the core thesis ("the packet chain is the only executable path") — all are breadth/ops.

Pick-up options, in rough priority:
1. **6B content-engines** — the GENERATE side (GLIM/ESC/SPECTRA/FLOWFRAME/VERIFY-UX) so a mission's
   packets are produced by the loop, not hand-supplied. Highest leverage if you want idea→app automation.
2. **Real Interceptor `capture_fn`** wired into `run_loop` — makes visual proof actually capture (turns
   exit-81 into a real seal on a running app). Small, high-signal.
3. **4B** engine-registry breadth + EVOLVE router + PLANFORGE bridge. **3B** g10/g11 + CI gate + replay.
4. **Cleanup:** remove `NORTHSTAR_OVERRIDE=1` from `~/.claude/settings.json`; decide push/PR (nothing
   pushed all build — Gate-D dormant, awaiting your typed approval).

Anchors: every layer is in `app_studio/{contracts/v1, process, energy, gates, mission, rigapp}`; the loop
is `process/iqrsqpi.run_loop`; doctrine `docs/process/IQRSQPI-V3.md`; commands `.claude/commands/rig-*`.

## DO-NOT-REDO / locked facts
- REUSE: `app_studio/proof.py` (`_canonical_json`/`packet_sha256`/`compute_dod`/`GateResult`),
  `determinism.py`, `gates/runner.py`, `operate/arm.py` Gate-D, `checks/scan_zone`, the v1000 harness.
  New tests live in `tests/` (unittest), not the 259KB `run_all.py`.
- Nothing pushed. 588-cell lattice out of scope (no algorithm). Energy (Phase 4) = port
  rig-deviator/rig-deviate-engines + **Calibration v2** honest stats (Poisson/NegBinom tail-prob, Qn,
  hard cutoffs — no sigma; equal weights + max-score; frozen versioned baseline). GitHub API was
  rate-limited; a local clone of those repos would speed the port.
- Control surface: each engine ships its `.claude/commands/*.md` as it lands. Don't repoint the global `/ultraplan`.
