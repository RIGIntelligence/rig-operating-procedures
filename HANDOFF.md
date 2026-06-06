# Session Handoff — RIG Operating Procedures

**Date:** 2026-06-06 · **Branch:** `feat/rig-operating-procedures` · **Status:** Phase 1 COMPLETE (not pushed)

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

## Verify (commit gate)
`cd ~/rig-app-studio && northstar verify -- python3 -m unittest discover -s tests` → 21 green.
Generator regression (`python3 -m app_studio.regression.run_all`) baseline 36, unaffected.
Commit gate: the global northstar hook misfires from the Downloads cwd; bypassed via
`NORTHSTAR_OVERRIDE=1` in `~/.claude/settings.json` env (operator-authorized this session — REMOVE later).
**Always `northstar verify` to green before committing.**

## NEXT — Phase 2 (mission state + Guard + `rigapp` CLI + command framework)
Build `app_studio/mission/` (mission state), `process/guard.py` (fail-closed stage-order using
`rules.json` packetOrder — REUSE `PacketStore` + `PACKET_BY_FILENAME`), `process/next_action.py`,
`policies/command_permissions.yaml` (seed from `tool_allowlist.yaml`). Add `app_studio/rigapp/cli.py`
as a **second** pyproject script (`rigapp mission new/status`, `rigapp next`, `rigapp packet
seal/verify` → wraps `PacketStore`). Stub `/ultraplan`, `/evolve`, `/rig-mission` commands. DoD:
default-deny guard test + per-stage-order-rule RED test; `rigapp next` + `/rig-mission` work; existing
CLI + 34 tests untouched. **Spine done → dogfooding enabled.** Then Phases 3–6 per the plan.

Phase-1 reuse anchors for Phase 2: `app_studio.contracts.v1` (typed packets + `PACKET_BY_FILENAME`/
`PACKET_BY_NAME`), `app_studio.contracts.packet_store.PacketStore` (append/verify_chain),
`app_studio.checks.rig_v1000_harness.run_harness` (the stage-order authority — guard enforces the
SAME `packetOrder` from `rules.json`, don't fork it).

## DO-NOT-REDO / locked facts
- REUSE: `app_studio/proof.py` (`_canonical_json`/`packet_sha256`/`compute_dod`/`GateResult`),
  `determinism.py`, `gates/runner.py`, `operate/arm.py` Gate-D, `checks/scan_zone`, the v1000 harness.
  New tests live in `tests/` (unittest), not the 259KB `run_all.py`.
- Nothing pushed. 588-cell lattice out of scope (no algorithm). Energy (Phase 4) = port
  rig-deviator/rig-deviate-engines + **Calibration v2** honest stats (Poisson/NegBinom tail-prob, Qn,
  hard cutoffs — no sigma; equal weights + max-score; frozen versioned baseline). GitHub API was
  rate-limited; a local clone of those repos would speed the port.
- Control surface: each engine ships its `.claude/commands/*.md` as it lands. Don't repoint the global `/ultraplan`.
