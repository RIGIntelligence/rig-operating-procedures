# HANDOFF — RIG Operating Procedures (v2 Operationalized)

**Date:** 2026-06-13
**Branch:** `mission/agentforge-1000x` (pushed, clean) · **Head:** `7dbda60`
**Status:** OP v2 operationalized + **Component 5 data stack LIVE on Supabase**. Remaining live infra (GraphRAG/Argus/cron) pending creds + Gate-D.

> ⚠️ **Flagged, not mine:** `tests/test_repo_indexer.py::TestSecretsGuard::test_matched_token_names_the_reason`
> fails — from parallel commit `ee4123c` (rig-secrets HARD-BLOCK). `matched_block_token("org/rig-secrets")`
> returns `"secrets"`, test wants `"rig-secrets"` (bug in `app_studio/scrapers/secrets_guard.py`, owned by that
> process). NOT touched per multi-agent safety. Fix: return the full matched token, not the last `-`/`/` segment.
> **Gate honesty:** do NOT pipe pytest through `| tail` in `northstar verify` — it masks pytest's exit code.
> Use `northstar verify -- bash -c 'python3 -m pytest ... -q'` (no pipe) so the gate reflects real pass/fail.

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

## DONE — v2 LIVE on Supabase (Components 5 + 6, closed loop proven)
- **Vector store** (`0001` + `data_stack.py`): `rig_ops.documents→chunks→embeddings`, pgvector HNSW + FTS,
  per-scope RLS membrane, RRF hybrid retrieval. `rig data-stack status|migrate|query` + MCP `rig_data_stack`.
- **GraphRAG** (`0002` + `graph_rag.py`): entities/relations/mentions, multi-hop recursive-CTE traversal,
  unified `RetrievalScore = a*sem + b*recency + g*graph_prox + d*proc`. `rig graph query|neighbors` + MCP `rig_graph`.
- **L2 episodic + improvement log** (`0003` + `lattice.py`): ProofPacket-gated `write_episode`,
  `record_improvement` (ImprovementProofPacket persisted), `redesign_flagged`. `rig improve`.
- `migrate.apply_all` runs 0001-0003. **Closed loop proven live**: conformance → graphrag → gated episode
  → improvement sealed 5.5x. 725 tests pass (honest exit; foreign secrets_guard failure deselected+flagged).
- Embedder = deterministic local default (keyless). All schema is namespaced `rig_ops.*` (never touches `public.*`).

## NEXT — remaining seams (NEEDS MIKE: credentials + Gate-D)
- **Real embedder** — swap the local default for OpenAI/local 384-d (production semantic recall). Code seam only.
- **Argus live ingestion** sources (web/yt/clients/competitors) → the membrane is ready, needs source creds.
- **Observability** (OTel/Langfuse) trace capture + **weekly cron** for ImprovementProofPackets (cron = Gate-D).
- **GraphRAG dedicated backend** (Mem0/FalkorDB/Qdrant) — OPTIONAL; the Postgres implementation already delivers the capability.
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
