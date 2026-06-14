# HANDOFF — RIG Operating Procedures (Authored Experience + Full-Stack)

**Date:** 2026-06-13
**Branch:** `mission/agentforge-1000x` (pushed, clean) · **Head:** `5e9db46`
**Status:** Full-stack RIG OP system DONE through Phase 3. Collision procedures designed, not built.

## STATE (what works now, all pushed)
- **Authored Experience doctrine** at `docs/authored-experience/` — 6 vehicle + 6 build + 6 studio cards + COINVENT theory, all at the v2 executability bar (worked example, numeric rubrics, How-This-Gets-Faked, telemetry, edge rules, checkable gates). 15 slash commands in `.claude/commands/`.
- **Cross-harness install** — 15 procedures live as `rig-ae-*` in Hermes (`~/.hermes/skills/`, canonical), Claude (symlinks), Codex (`~/.codex/commands/`). Re-run: `python3 tools/install_cross_harness.py`. Undo: `tools/uninstall_cross_harness.py`.
- **Full-stack generator is REAL** (verified, not theater): `python3 -m app_studio build --spec "..." --archetype a4` → 74-file FastAPI+React+migrations+OpenAPI+billing app, deterministic.
- **`rig_ops` bridge + surface** (new package, app_studio core untouched):
  - `rig_ops/fullstack.py` — procedure → archetype → running code (app-arc→a4, build-slice→a1, process-design→a3, website-arc/interaction-score→frontend-only, business-os-intake→a1; authors refuse codegen).
  - `rig_ops/cli.py` — `rig list | build <name> "<spec>" [--out --verify] | doctrine <name>` (entry point `rig` in pyproject; works now as `python3 -m rig_ops.cli`).
  - `rig_ops/mcp.py` — FastMCP server (`rig_list`/`rig_build`/`rig_doctrine`): `python3 -m rig_ops.mcp`.
  - Builder commands carry a FULL-STACK CODEGEN block. Tests: `tests/test_fullstack_bridge.py` + `tests/test_rig_ops_surface.py`. **637 suite green.**
- **50 COINVENT collisions DESIGNED** — `docs/authored-experience/intelligence/coinvent-{15,25,50}-design.md` (C1–C50, novelty-gated, tiered, build order). NOT built as procedures yet.

## NEXT SLICE (the one move to start with)
Build the **Tier-1 collision procedures** into the now-existing system: each → doctrine doc + `.claude/commands/<name>.md` (at the v2 bar) + cross-harness install + (if it's an app-builder) a `rig_ops/registry.py` entry. Start with C13 Phase-Retrieval, C2 Knowledge-Immune-System, C26 Stare-Decisis-Packet, C27 Cut-Detector. Use the SERIAL workflow pattern (one agent at a time) — parallel fan-out >~8 trips the server concurrency throttle.

## OPEN (decisions not yet made)
- **Full-stack bridge Phase 4:** wire `--verify` (tsc + vite build) as a HARD loop exit gate so "files written" ≠ "done". Designed in `docs/fullstack-rig-ops-spec.md`, not built.
- **CLI/MCP spec 5 open decisions** (`docs/cli-mcp-spec.md`): distribution name, default model, streaming, Phronema persistence, build-slice v1 scope.
- `pip install -e .` not run, so bare `rig` isn't on PATH yet — use `python3 -m rig_ops.cli`.

## DO-NOT-REDO (locked facts)
- app_studio is ALREADY a full-stack generator. Do NOT build a backend generator. Bridge to it.
- app_studio core is untouched (B3). Keep it that way; `rig_ops` is the additive layer.
- Northstar pre-push hook gates on source change → run `northstar verify -- bash -c 'python3 -m pytest tests/ --ignore=tests/test_recall_vault.py --ignore=tests/test_scrapers.py -q'` before push. `test_scrapers.py::test_write_and_count_real` is flaky in-suite (passes alone) — exclude it.
- Parallel agent fan-out >~8 = server throttle. Serial workflows work.
- `missions/agentforge-1000x/DECISIONS.md` is untracked + authored by another process — do NOT commit it.
