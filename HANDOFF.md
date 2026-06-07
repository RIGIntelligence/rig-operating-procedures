# Session Handoff — RIG Operating Procedures

**Date:** 2026-06-06 · **Branch:** `feat/rig-operating-procedures` · **Status:** Phase 3A (enforcement core) COMPLETE (not pushed)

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

## Verify (commit gate)
`cd ~/rig-app-studio && northstar verify -- python3 -m unittest discover -s tests` → 21 green.
Generator regression (`python3 -m app_studio.regression.run_all`) baseline 36, unaffected.
Commit gate: the global northstar hook misfires from the Downloads cwd; bypassed via
`NORTHSTAR_OVERRIDE=1` in `~/.claude/settings.json` env (operator-authorized this session — REMOVE later).
**Always `northstar verify` to green before committing.**

## NEXT — Phase 4 (energy gates, REAL via PORT + Calibration v2)  [or Phase 3B first]
Port the engine framework (registry/runner/seeded tests) from `rodgemd1-lgtm/rig-deviator` +
`rig-deviate-engines` into `app_studio/energy/`; REPLACE the v1 MAD-Z core with **Calibration v2**
(card `artifacts/source-cards/`): counts → Poisson/NegBinom upper-tail probability (or log1p+Qn);
booleans → hard rules; zero-MAD features dropped+flagged; thresholds → honest hard cutoffs (NO σ
language); aggregate → equal weights + max-score; **frozen versioned baseline** from repo history.
Wire as `GateResult`s into `compute_dod` + PLANFORGE (`E_plan=max` chunk, already in
`planforge/energy.py`) + EVOLVE router. Ship `/rig-energy`, `/evolve`. DoD (adversarial red-prove):
planted-extreme outlier per gate → tail-prob < p_floor → BLOCK → restore → keep as regression; baseline
replayed from real history; cutoffs honestly labeled; LLM-scored engines degrade to a distinct non-pass
(never silent green). GitHub API was rate-limited earlier — a local clone of the two repos speeds the port.

Phase-3 reuse anchors: `app_studio.process` (lint/approval/doctor/guard/rules), `app_studio.mission.Mission`,
`app_studio.proof.GateResult`/`compute_dod`, `app_studio.planforge.energy` (E_plan), `app_studio.rigapp.cli`
(extend with `energy` verb). Energy gates feed D-rules + the critical-process tighter SLA (Phase 5).

## DO-NOT-REDO / locked facts
- REUSE: `app_studio/proof.py` (`_canonical_json`/`packet_sha256`/`compute_dod`/`GateResult`),
  `determinism.py`, `gates/runner.py`, `operate/arm.py` Gate-D, `checks/scan_zone`, the v1000 harness.
  New tests live in `tests/` (unittest), not the 259KB `run_all.py`.
- Nothing pushed. 588-cell lattice out of scope (no algorithm). Energy (Phase 4) = port
  rig-deviator/rig-deviate-engines + **Calibration v2** honest stats (Poisson/NegBinom tail-prob, Qn,
  hard cutoffs — no sigma; equal weights + max-score; frozen versioned baseline). GitHub API was
  rate-limited; a local clone of those repos would speed the port.
- Control surface: each engine ships its `.claude/commands/*.md` as it lands. Don't repoint the global `/ultraplan`.
