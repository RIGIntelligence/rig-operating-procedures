# RIG Operating Procedures

The **RIG Operating Procedure Standard v2** as a running system — not doctrine prose.
Every procedure is full-stack, self-healing, and self-learning, conformant to six mandatory
components or it does not run. Orchestrates the [`rig-app-studio`](https://github.com/rodgemd1-lgtm/rig-operating-procedures)
generator engine (a dependency); this repo is the **operating-procedure surface**.

## What it is

```
rig list                      every procedure (builders emit code, authors run a harness)
rig build <name> "<spec>"     a BUILDER -> running full-stack code (FastAPI + React), gated
rig doctrine <name>           a procedure's harness + full loop
rig conformance [--strict]    v2 six-component conformance dashboard / CI gate
rig retrofit                  write baseline v2 specs per procedure
rig data-stack status|migrate|query   Component 5 live data stack (Supabase)
rig graph query|neighbors     GraphRAG: reason over relations (multi-hop)
rig improve <proc> --before --after   seal a weekly ImprovementProofPacket (+5x contract)
```
Plus an MCP server (`python -m rig_ops.mcp`): `rig_list / rig_build / rig_doctrine / rig_conformance /
rig_data_stack / rig_graph`.

## The six components (OP Standard v2)

1. **goal_loop** · 2. **harness** · 3. **deviate_engines** · 4. **transmission**
5. **data_stack** — Supabase `documents→chunks→embeddings` (pgvector HNSW + keyword FTS, RLS) +
   GraphRAG (entities/relations, multi-hop, unified RetrievalScore) + L1–L4 memory lattice.
6. **evolution_loop** — self-healing repair ladder + self-learning + the +5x/week improvement contract.

The prime law (`rig_ops/conformance.py`): a procedure missing ANY component **must not run**.

## Architecture

| Layer | Module |
|-------|--------|
| Conformance engine | `rig_ops/conformance.py` (the prime-law checker) |
| Evolution loop | `rig_ops/evolution.py` (self-heal ladder + improvement contract) |
| Data stack (live) | `rig_ops/data_stack.py` + `migrations/0001` (vector store, membrane, hybrid retrieval) |
| GraphRAG (live) | `rig_ops/graph_rag.py` + `migrations/0002` (entities/relations, multi-hop) |
| Memory lattice (live) | `rig_ops/lattice.py` + `migrations/0003` (L2 episodic + improvement log) |
| Session memory | `rig_ops/checkpoint.py` (MiMo Cycle/Rebuild: 11-field, 20/45/70, gated promotion) |
| Full-stack bridge | `rig_ops/fullstack.py` (procedure → app_studio archetype → running code) |
| Registry | `rig_ops/registry.py` (single source of truth: 24 procedures) |
| Surface | `rig_ops/cli.py` (`rig`) + `rig_ops/mcp.py` (MCP) |

Doctrine: `docs/process/RIG-OP-STANDARD-v2.md` + `docs/authored-experience/`.

## Setup

```bash
pip install -e .                      # installs rig-operating-procedures + the rig-app-studio dep
export JIB_DATABASE_URL=...           # Supabase (for the live data/graph/lattice stack)
export RIG_EMBEDDER=openai            # optional: real embeddings (else deterministic local default)
rig data-stack migrate                # stand up the rig_ops.* schema (idempotent)
pytest -q                             # data-stack/graph tests skip without a DB connection
```

## Cross-harness install

`python tools/install_cross_harness.py` installs all 24 procedures as `rig-ae-*` skills into Hermes,
Claude (symlinks), and Codex (commands). Reverse with `tools/uninstall_cross_harness.py`.
