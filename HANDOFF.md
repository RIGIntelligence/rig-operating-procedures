# Session Handoff — 2026-06-15

**Goal:** Complete the v2 remaining seams: Argus ingestion engine + observability/weekly improvement cron, live against Supabase
**Done-test:** rig ingest pulls corpus into rig_ops.* through the membrane; rig evolve-week seals ImprovementProofPackets from real run telemetry; both tested
**Status:** MET ✓

## What this repo is
The RIG Operating Procedure Standard v2 surface (`rig_ops`), standalone. Engine (`app_studio`) is a
dependency in its own repo `rig-app-studio` (default `engine-v2`). Install: `pip install -e ~/rig-operating-procedures` then `pip install -e . --no-deps`.

## Committed / pushed (main @ 33c15dd)
- **v2 fully operationalized on live Supabase.** Components 5+6 all live + tested (66 tests):
  - data stack (vector, HNSW+FTS, RLS membrane) · GraphRAG (multi-hop, unified RetrievalScore) · L2 episodic + improvement log
  - conformance engine (prime-law CI gate, 24/24) · evolution loop (self-heal ladder + +5x contract)
  - **Argus ingestion** (`rig ingest`): membrane-gated corpus → chunks→embeddings + graph, idempotent, deadlock-resilient. Docs corpus ingested into `rig:doctrine`.
  - **Observability + weekly cron** (`rig evolve-week`): per-run telemetry (0004) → metric pack → ImprovementProofPackets from real telemetry (proven 6x MET).
  - **Real embedder**: `RIG_EMBEDDER=openai` (text-embedding-3-small @384) proven.
- Surface: CLI `rig` (list/build/doctrine/conformance/retrofit/data-stack/graph/improve/ingest/evolve-week) + MCP (10 tools).

## Parked (nothing dropped silently)
- **OS scheduler + OTel/Langfuse exporter** — `observability.run_weekly_all` is the cron body; point any
  scheduler (cron/launchd/GH Action) at it. The OTel exporter is an additive hook on `record_run`. Needs a Gate-D for the scheduled job.
- **Web/YouTube ingestion adapters** — `ingestion.web_source` / `youtube_source` are declared seams (raise NotImplementedError); wire a scraper/transcript fetch → yield SourceDoc. Filesystem adapter is live.
- **Sentinel reconciliation** — concurrent process building a `sentinel` QA procedure in `~/rig-operating-procedures` (branch mission/agentforge-1000x), still uncommitted/half-built. Fold in as procedures 25-26 once it commits coherently. Do NOT pull the half-built snapshot.

## The ONE next action
Stand up the weekly cron: a launchd/cron entry (or GitHub Action) that runs
`python3 -m rig_ops.cli evolve-week --this-week $(date +%F) --last-week <7 days ago>` every Monday —
this turns the +5x improvement contract from "runnable" into "running unattended." (Gate-D: it's a scheduled job.)

## DO-NOT-REDO
- Engine (app_studio) and surface (rig_ops) are SEPARATE repos (split 2026-06-14). See memory `rig-repo-separation`. Don't recombine.
- registry.py = single source of truth (CLI/MCP/installer). Keep fullstack.AUTHORING_ONLY in sync (test-enforced).
- ingestion idempotency MUST use provenance (not source) for gate_hash — matches data_stack.ingest. (Fixed this session.)
- Northstar pre-push gate active; re-verify after source changes: `northstar verify -- python3 -m pytest tests/ -q`.
