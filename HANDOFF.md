# HANDOFF — RIG Operating Procedures (v2 Operationalized)

**Date:** 2026-06-13
**Branch:** `mission/agentforge-1000x` (pushed, clean) · **Head:** `7dbda60`
**Status:** OP Standard v2 operationalized in-repo (conformance + evolution engines run + tested). Live infra pending creds + Gate-D.

## STATE (all pushed, 688 tests green)
- **OP Standard v2 enforced in code** — `docs/process/RIG-OP-STANDARD-v2.md` + engines:
  - `rig_ops/conformance.py` — six-component prime-law checker; `must_not_run=True` on any missing/invalid component. Proven both ways (green on full spec, red on drops / `anti_generic_floor<80` / missing L-layer / missing improvement-contract key).
  - `rig_ops/evolution.py` — self-heal repair ladder (10 steps, 3 laws, rollback-on-fail) + improvement contract (ImprovementProofPacket, 5x target, 2-week redesign flag).
  - `rig conformance [--strict]` (dashboard + CI gate), `rig retrofit` (baseline v2 specs), `rig_conformance` MCP tool. **24/24 procedures spec-conformant** (`.rig/spec/*.json`).
  - Vertical slice proven locally (`tests/test_v2_conformance.py::TestVerticalSlice`): conformance → checkpoint memory → self-heal → improvement sealed.
- **rig_ops surface** — `rig list|build|doctrine|conformance|retrofit` + FastMCP (`rig_list/rig_build/rig_doctrine/rig_conformance`). 24 procedures, registry = single source of truth, installed cross-harness (`rig-ae-*` in Hermes/Claude/Codex).
- **Full-stack generator bridge** (Phases 1-4) — `rig build <name>` emits running FastAPI+React code, gated by `compute_gate` (exit reflects the build, not "files written"). app_studio core untouched.
- **Memory** — `rig_ops/checkpoint.py` operational (MiMo Cycle/Rebuild: 11-field, 20/45/70, gated promotion).
- **50 COINVENT collisions designed** (C1-C50); 8 Tier-1 built as commands.

## NEXT — the live-infra phase (NEEDS MIKE: credentials + Gate-D)
Spec-conformance is done; **live-readiness** is the next axis. Each needs you:
- **Supabase** project URL + service key → stand up `documents→chunks→embeddings` + RLS.
- **GraphRAG**: Mem0 + a graph backend (FalkorDB/Neo4j/Memgraph) + Qdrant endpoint.
- **Argus** ingestion source credentials → wire the one-way provenance membrane.
- **Observability** (OTel/Langfuse) for self-learning trace capture + **weekly cron** (Gate-D) for ImprovementProofPackets.
Seam is clean: implement the store interfaces behind `data_stack`, point the cron at `evolution.seal_improvement`. No engine changes.

## OPEN
- Tier 2/3 collision procedures (~30 designed, not built) — pattern: command → registry → installer.
- CLI/MCP 5 decisions (`docs/cli-mcp-spec.md`).
- `pip install -e .` for bare `rig` (works now as `python3 -m rig_ops.cli`).

## DO-NOT-REDO (locked facts)
- app_studio is ALREADY a full-stack generator. Do NOT rebuild. `rig_ops` is the additive layer (core untouched, B3).
- `registry.py` = single source of truth (CLI/MCP/installer read it). Keep `fullstack.AUTHORING_ONLY` in sync (a test enforces it).
- v2 spec-conformance (declarations) ≠ live-readiness (infra stood up). Don't conflate them; the dashboard is the spec axis.
- Northstar pre-push: `northstar verify -- bash -c 'python3 -m pytest tests/ --ignore=tests/test_recall_vault.py --ignore=tests/test_scrapers.py -q'` before push.
- Parallel agent fan-out >~8 = throttle. Serial workflows; build stragglers directly.
- `missions/agentforge-1000x/*` (DECISIONS.md, PHASE-1000X.md, PROGRESS.md) are authored by another process — do NOT commit them.
