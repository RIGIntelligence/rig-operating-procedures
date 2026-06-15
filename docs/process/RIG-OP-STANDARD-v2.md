# RIG Operating Procedure Standard v2 — Operationalized

**Full-stack, self-healing, self-learning procedures.** v1 made every procedure conformant via four
components (Goal Loop, Harness, Deviate Engines, Transmission). v2 adds two more — **Data/Memory Stack**
and **Evolution Loop** — plus a measurable **+5x/week improvement contract**.

> **Prime law:** a RIG Operating Procedure missing ANY of the **six** components is non-conformant and
> **must not run**. No procedure is grandfathered. This law is enforced in code, not prose —
> `rig_ops/conformance.py` `check()` returns `must_not_run=True` for any incomplete spec.

This doc is the operational record: what the standard is, and where each part lives as runnable code.

---

## The six components

| # | Component | Declares | Enforced by |
|---|-----------|----------|-------------|
| 1 | **goal_loop** | `done_contract` (outcome verifier, not turn count) | `conformance.check` |
| 2 | **harness** | sealed file set (soul/identity/output-contract/workflows/gates) | `conformance.check` |
| 3 | **deviate_engines** | `engine_subset` + canonical `gate_order` + AntiGenericForce ≥ 80 | `conformance.check` (floor enforced) |
| 4 | **transmission** | `gears_allowed` + `gear_ceiling` (/cot→/tot→/got) + BMS shift | `conformance.check` |
| 5 | **data_stack** | Supabase + GraphRAG + L1–L4 memory lattice + Argus ingestion | `conformance.check` (all 4 layers) |
| 6 | **evolution_loop** | self-healing ladder + self-learning + improvement contract | `conformance.check` + `evolution.py` |

The `spec.yaml` conformance block lives per procedure at `.rig/spec/<name>.json`. The CI gate is
`rig conformance --strict` (exit 1 if any procedure is non-conformant).

---

## What is operational TODAY (in-repo, no credentials)

- **Conformance engine** — `rig_ops/conformance.py`. The prime-law checker. Proven both ways: a
  fully-declared spec passes; dropping any component → `must_not_run`; `anti_generic_floor < 80`,
  a missing memory layer, or a missing improvement-contract key → INVALID. (`tests/test_v2_conformance.py`.)
- **Conformance surface** — `rig conformance [name] [--json] [--strict]` (dashboard + CI gate) and
  `rig retrofit [name] [--force]` (writes baseline v2 specs — Phases 8–12 made repeatable). All 24
  registered procedures are spec-conformant.
- **Evolution loop** — `rig_ops/evolution.py`:
  - **self-healing** `run_repair()` walks the 10-step ladder, enforces the three laws (never hide
    failures / broaden scope / delete tests), and **rolls back** if the fix doesn't restore green.
  - **improvement contract** `seal_improvement()` produces an ImprovementProofPacket (before→after on
    the primary metric vs the 5x target); `flag_for_redesign()` flags 2 consecutive missed weeks.
- **Memory lattice (L1 working)** — `rig_ops/checkpoint.py`: single-writer 11-field checkpoints,
  20/45/70 early extraction, gated promotion. (The MiMo Cycle/Rebuild core, operational.)
- **Vertical slice (local)** — `tests/test_v2_conformance.py::TestVerticalSlice`: conformance gate →
  checkpoint write → self-heal → improvement sealed, end-to-end with local components.

## Component 5 data stack — LIVE (Supabase)

The data stack is no longer a seam — it runs against the live Supabase:

- `rig_ops/migrations/0001_data_stack.sql` — the canonical `rig_ops.documents → chunks → embeddings`
  schema (namespaced; never touches `public.*`), pgvector **HNSW** + keyword **GIN/FTS**, per-scope **RLS**.
- `rig_ops/data_stack.py` — `apply_migration`, membrane-gated `ingest` (provenance + scope + gate_hash),
  `hybrid_retrieve` (vector + keyword, RRF-fused), `health`. Embedder is pluggable (deterministic local
  default; swap for a real model — the only remaining seam).
- Surface: `rig data-stack status|migrate|query "<q>" --scope S`; MCP `rig_data_stack`.
- Verified live: migration applied, docs ingested, hybrid retrieval returns correct ranked results,
  scope isolation holds. `tests/test_data_stack.py` (live roundtrip + scope isolation, skips without DB).

## Component 5 GraphRAG + L2 lattice — LIVE (on Postgres)

GraphRAG runs on the same Supabase (no separate graph DB needed): `rig_ops.entities / relations /
entity_mentions` with multi-hop recursive-CTE traversal and the unified
`RetrievalScore = a*semantic + b*recency + g*graph_proximity + d*procedural_match`. The L2 episodic
store + the improvement-contract log are live too.

- `rig_ops/graph_rag.py` — extract (entities + relations, pluggable), `ingest_graph`, `neighbors`
  (multi-hop), `graph_retrieve` (unified score). Surface: `rig graph query|neighbors`; MCP `rig_graph`.
- `rig_ops/lattice.py` — `write_episode` (ProofPacket-gated L2 write), `record_improvement`
  (ImprovementProofPacket persisted), `redesign_flagged`. Surface: `rig improve`.
- `rig_ops/migrate.py` — applies 0001/0002/0003 in order (`rig data-stack migrate`).
- **Closed loop proven live**: conformance gate → GraphRAG retrieve → ProofPacket-gated episode write
  → improvement sealed (5.5x vs 5x target — MET), all against Supabase.
- (Mem0/FalkorDB/Qdrant are alternative backends to this Postgres implementation — same capability,
  zero extra infra. Swap in only if a dedicated graph/vector engine is wanted later.)

## What still needs LIVE infra + Gate-D (the remaining seams)

Local interfaces ready; live backends need credentials + Gate-D:

- **Real embedder** — the local deterministic embedder works keyless; swap for OpenAI/local 384-d for production-grade semantic recall.
- **Argus ingestion** scrapers + the one-way provenance membrane — needs source credentials.
- **L2/L3/L4 stores** (postgres/qdrant, graph+pgvector, gitea+registry) — needs the hosts.
- **Self-learning capture** (OTel/Langfuse traces, online evals) + the **weekly ImprovementProofPacket
  cron** — needs the observability stack + a scheduler (Gate-D for the cron).

When you provide credentials, the seam is: implement the store interfaces behind `data_stack` and point
the cron at `evolution.seal_improvement`. No engine changes — the operational core already runs.

---

## Retrofit sequence (Phases 8–12, per the standard)

- **8 Data Stack** — `rig retrofit` declares it; live wiring is the Supabase/GraphRAG seam above.
- **9 Ingestion** — Argus → corpus through the provenance membrane (seam).
- **10 Self-Heal** — `evolution.run_repair` wired to the gate layer (operational).
- **11 Self-Learn** — trace + online-eval capture (seam) → auto eval-cases → crystallization.
- **12 Improvement Contract** — `evolution.seal_improvement` + weekly cron (cron is the seam).

---

## Definition of Done — status

- [x] v2 standard loaded as repo doctrine (this file).
- [x] Six-component conformance block enforced; CI rejects missing components (`rig conformance --strict`).
- [x] Conformance dashboard per procedure (24/24 spec-conformant).
- [x] One vertical slice proven end-to-end with local components.
- [x] Self-healing + improvement-contract engines operational + tested.
- [x] **Supabase data stack LIVE** — schema + HNSW + RLS applied; ingest + hybrid retrieval proven.
- [x] **GraphRAG LIVE** — entities/relations/mentions, multi-hop traversal, unified RetrievalScore.
- [x] **L2 episodic + improvement log LIVE** — ProofPacket-gated writes; ImprovementProofPackets persisted.
- [x] **Vertical slice proven end-to-end against live Supabase** — conformance → graphrag → gate → proof → improvement.
- [x] Real embedder LIVE — `RIG_EMBEDDER=openai` (text-embedding-3-small @384) proven; local default otherwise.
- [x] **Argus ingestion LIVE** — `rig ingest` / `ingestion.py`: membrane-gated corpus → documents→chunks→embeddings + graph, idempotent (gate_hash de-dup), deadlock-resilient graph writes. Filesystem adapter live; web/youtube are declared adapter seams.
- [x] **Observability + weekly cron LIVE** — `observability.py` (+ 0004 telemetry): `record_run` captures per-run telemetry, `rig evolve-week` aggregates the metric pack across two weeks and seals ImprovementProofPackets from real telemetry (proven 6x MET). OS scheduler + OTel/Langfuse exporter are the only remaining wiring seams (point any cron at `run_weekly_all`).

---

## Connected
OP Standard v1 (the four base components) · [bc-cyclic-memory](../authored-experience/build-cards/bc-cyclic-memory.md)
(MiMo memory) · [bc-rig-os-memory](../authored-experience/build-cards/bc-rig-os-memory.md) (L1–L4) ·
[bc-phronema](../authored-experience/build-cards/bc-phronema.md) (write-gates) · `rig_ops/` (the engine).
