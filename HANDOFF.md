# HANDOFF — RIG Operating Procedures (Authored Experience + Full-Stack + Memory)

**Date:** 2026-06-13
**Branch:** `mission/agentforge-1000x` (pushed, clean) · **Head:** `485d943`
**Status:** Full-stack RIG OP system + operational memory DONE. 24 procedures live + installed. Tier 2/3 collisions remain.

## STATE (what works now, all pushed)
- **Authored Experience doctrine** — `docs/authored-experience/`: 6 vehicle + 7 build (incl. `bc-cyclic-memory`) + 6 studio cards + COINVENT theory, all at the v2 executability bar.
- **`rig_ops` surface (operational)** — `app_studio` core untouched (B3):
  - `rig list | build <name> "<spec>" | doctrine <name>` (entry point `rig`); FastMCP server `python3 -m rig_ops.mcp` (`rig_list`/`rig_build`/`rig_doctrine`).
  - `fullstack.py` — builders emit running code (app-arc→a4, build-slice→a1, …). **Phase 4 gate** (`compute_gate`): CLI exit reflects the FULL LOOP exit-test (right tiers on disk + verify green), not just "files written".
  - `checkpoint.py` — operational MiMo Cycle/Rebuild memory: 11-field `write_checkpoint`, `read_checkpoint`, `due_checkpoints` (20/45/70), gated `promote`. 7/7 tests.
  - `registry.py` — single source of truth, **24 procedures** (6 builders + 18 authors). Installer sources from it.
- **24 procedures installed cross-harness** as `rig-ae-*` — Hermes (`~/.hermes/skills/`, canonical) + Claude symlinks + Codex commands. Re-run `python3 tools/install_cross_harness.py`; undo `tools/uninstall_cross_harness.py`.
- **8 Tier-1 collision procedures built** (commands at v2 bar): knowledge-immune-system (C2), phase-retrieval (C13), projection-lie-ledger (C16), session-apoptosis (C17), sealed-verdict-gate (C19), stare-decisis-packet (C26), cut-detector (C27), myelin-ledger (C31). Plus `checkpoint-cycle`.
- **50 COINVENT collisions designed** — `coinvent-{15,25,50}-design.md` (C1–C50). 8 of the Tier-1 set are now built; the rest are designed only.
- **676 tests green** (full suite, excl. flaky `test_scrapers::test_write_and_count_real` + DB `test_recall_vault`).

## NEXT SLICE
Build the **remaining Tier-1 + Tier-2 collision procedures** into commands (same serial-workflow pattern, then `install_cross_harness.py` picks them up once added to `registry.py`). Remaining Tier-1: C5 GTM-Epidemiology, C6 Insight-Evolution, C10 Memory-Archaeology, C18 Coercive-Gate, C28 Reynolds-Gate, C29 Annealing-Hold, C30 Accretion-Proof, C32 Blind-Tasting-Cal-v2, C33 Locked-Fault-Audit. Pattern: author command → add registry entry (author kind) → add to `fullstack.AUTHORING_ONLY` → run installer.

## OPEN (decisions not yet made)
- **CLI/MCP spec 5 open decisions** (`docs/cli-mcp-spec.md`): distribution name, default model, streaming, Phronema persistence, build-slice v1 scope.
- `pip install -e .` not run → bare `rig` not on PATH; use `python3 -m rig_ops.cli`.
- Tier 2/3 collisions (~30) designed, not built.

## DO-NOT-REDO (locked facts)
- app_studio is ALREADY a full-stack generator (a4 = FastAPI+React+migrations+billing). Do NOT build a backend generator. Bridge to it. Core untouched (B3); `rig_ops` is the additive layer.
- `registry.py` is the single source of truth — add new procedures there; CLI/MCP/installer all read it. Keep `fullstack.AUTHORING_ONLY` in sync (a test enforces it).
- Northstar pre-push hook gates on source change → `northstar verify -- bash -c 'python3 -m pytest tests/ --ignore=tests/test_recall_vault.py --ignore=tests/test_scrapers.py -q'` before push.
- Parallel agent fan-out >~8 = server throttle. Serial workflows work; the tail can still hit a transient limit (build the stragglers directly).
- `missions/agentforge-1000x/DECISIONS.md` is untracked + authored by another process — do NOT commit it.
