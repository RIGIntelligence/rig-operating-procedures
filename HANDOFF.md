# Session Handoff — RIG Operating Procedures

**Date:** 2026-06-06 · **Branch:** `feat/rig-operating-procedures` · **Status:** Phase 2 COMPLETE (not pushed)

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

## Verify (commit gate)
`cd ~/rig-app-studio && northstar verify -- python3 -m unittest discover -s tests` → 21 green.
Generator regression (`python3 -m app_studio.regression.run_all`) baseline 36, unaffected.
Commit gate: the global northstar hook misfires from the Downloads cwd; bypassed via
`NORTHSTAR_OVERRIDE=1` in `~/.claude/settings.json` env (operator-authorized this session — REMOVE later).
**Always `northstar verify` to green before committing.**

## NEXT — Phase 3 (enforcement layer + FIRST dogfood)
Build the doctrine linter (8 rules, each with a RED fixture; R7 reuses `checks.scan_zone`) — built AS
the first governed `rigapp` mission `rig-rop-doctrine-linter` (dogfood the spine). Then file-boundary +
`gates/g10_file_boundary.py` + `gates/g11_self_verify.py` (block sealing); approval service
(`ApprovalPacket` wrapping `operate/arm.py` Gate-D; reads `policies/command_permissions.yaml`
approval_required — B3/B4 + outward actions fail-closed); agent boot (`prompts/` + AGENTS.md);
CI gate (`scripts/ci_process_gate.py` + workflow) + replay/prompt_registry/doctor/metrics. Ship
`/rig-approve`, `/rig-doctor`, `/rig-proof`. DoD: every check fail-closed with a planted-failure
regression; `tests/` grows ~+20.

Phase-2 reuse anchors: `app_studio.mission.Mission` (seal/state), `app_studio.process.Guard` +
`process.rules` (packetOrder/outwardActions — ONE source), `app_studio.rigapp.cli` (extend with new
verbs), `policies/command_permissions.yaml` (the approval/forbidden lists), `operate/arm.py` (Gate-D
typed APPROVE — wrap, don't fork), `checks/check_no_ai_in_deterministic_zone.py` (R7 scan reuse).

## DO-NOT-REDO / locked facts
- REUSE: `app_studio/proof.py` (`_canonical_json`/`packet_sha256`/`compute_dod`/`GateResult`),
  `determinism.py`, `gates/runner.py`, `operate/arm.py` Gate-D, `checks/scan_zone`, the v1000 harness.
  New tests live in `tests/` (unittest), not the 259KB `run_all.py`.
- Nothing pushed. 588-cell lattice out of scope (no algorithm). Energy (Phase 4) = port
  rig-deviator/rig-deviate-engines + **Calibration v2** honest stats (Poisson/NegBinom tail-prob, Qn,
  hard cutoffs — no sigma; equal weights + max-score; frozen versioned baseline). GitHub API was
  rate-limited; a local clone of those repos would speed the port.
- Control surface: each engine ships its `.claude/commands/*.md` as it lands. Don't repoint the global `/ultraplan`.
