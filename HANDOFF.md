# HANDOFF — RIG Operating Procedures (standalone OP repo)

**Date:** 2026-06-14
**Repo:** github.com/rodgemd1-lgtm/rig-operating-procedures · default branch `main`
**Local:** `~/rig-ops` (→ origin = rig-operating-procedures repo)
**Status:** Standalone OP surface, clean + live. 58 tests pass, 24/24 conformant, 3 live Supabase layers.

## WHAT THIS REPO IS
The RIG Operating Procedure Standard v2 surface (`rig_ops`). The engine (`app_studio`) is a
**dependency**, living in its own repo (`rig-app-studio`, default branch `engine-v2`). Install:
`pip install -e ~/rig-operating-procedures` (the engine) then `pip install -e . --no-deps`.

## STATE (all pushed to main)
- **24 procedures** (registry = single source of truth) — 6 builders + 18 authors. `rig list`.
- **Components 5+6 LIVE on Supabase** (rig_ops.* schema, never touches public.*):
  - vector store (documents→chunks→embeddings, pgvector HNSW + FTS, RLS) — `rig data-stack`
  - GraphRAG (entities/relations, multi-hop, unified RetrievalScore) — `rig graph`
  - L2 episodic + improvement log (ProofPacket-gated) — `rig improve`
- **Conformance engine** (`rig conformance --strict` = CI gate) + **evolution loop** (self-heal ladder + +5x contract).
- **Real embedder**: `RIG_EMBEDDER=openai` (text-embedding-3-small @384) proven; deterministic local default otherwise.
- Surface: CLI `rig` + MCP (`rig_list/build/doctrine/conformance/data_stack/graph`). Cross-harness installer in tools/.

## OPEN / PENDING
- **Sentinel reconciliation (deferred — correct).** A concurrent process is building a `sentinel` QA
  engine in the OTHER local dir `~/rig-operating-procedures` (on branch `mission/agentforge-1000x`). As of
  2026-06-14 it is **uncommitted + half-built** (registry refs sentinel but no `rig_ops/sentinel.py`, no tests,
  migration misplaced, in-flight shell panes + supabase edge fns). Clean `main` here is canonical (24 procs).
  When that process commits a coherent sentinel (module + tests + migration in rig_ops/migrations/), bring it
  in here as procedures 25-26, add specs, run installer. Do NOT pull the half-built snapshot.
- **Remaining v2 seams (creds + Gate-D):** Argus live ingestion sources; observability (OTel/Langfuse) +
  the weekly ImprovementProofPacket cron. The membrane + metric writer are built; need external wiring.
- `pip install -e .` not run system-wide; use `python3 -m rig_ops.cli`.

## DO-NOT-REDO
- Engine (app_studio) and surface (rig_ops) are SEPARATE repos now (split 2026-06-14, non-lossy). See memory `rig-repo-separation`. Don't recombine.
- `agent-sentinel` in strategy-run.md / knowledge-immune-system.md = Susan's security agent (a worked-example role), NOT the sentinel QA procedure. Leave it.
- registry.py is the single source of truth (CLI/MCP/installer read it). Keep fullstack.AUTHORING_ONLY in sync (a test enforces it).
- Northstar pre-push gate is active; goal card locked. Re-verify after source changes: `northstar verify -- python3 -m pytest tests/ -q`.
