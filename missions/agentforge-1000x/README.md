# AgentForge 1000x — Governed Knowledge Brain & Swarm Substrate

> A sellable RIG product: a **Supabase-backed active brain** that scrapes, scores, and
> promotes the best agents / workflows / doctrine — gated by cryptographic proof — plus
> harness-agnostic **swarm specs** executed through a Claude Code adapter, on top of the
> existing AgentForge app surface.
>
> **Mission:** `missions/agentforge-1000x/` · **Branch:** `mission/agentforge-1000x`
> **Status (2026-06-14):** brain LIVE-filled · backend p0–p6a shipped & verified · product/UI + 1000x phases pending

---

## What this is

AgentForge 1000x turns a pile of doctrine docs and scattered agent definitions into a
**governed, queryable brain** that the RIG fleet builds from — where *nothing enters the
brain without passing a gate, and every promotion seals an append-only proof.*

It is built as a packet-chain mission under RIG Operating Procedures (IQRSQPI v3): every
phase is `build → adversarially-verify (break the gate, watch it go red, restore) → seal`.
No fake greens — three real-Postgres bugs this code shipped past hermetic tests were caught
*by the live fill itself* and fixed (see **Lessons**).

### Three composed systems

1. **The Active Brain** (this mission's core) — extends the existing `rigapp corpus`
   pipeline (live Supabase) with: a staging→promotion lifecycle, a **GEV-scored intake**
   (deterministic score + LLM doctrine rubric), three source scrapers, scheduled job lanes,
   and proof/revoke/approval tables. Promoted rows are the only ones retrieval can see.
2. **Harness-agnostic Swarm Specs** (in `~/agentforge`, branch `feat/p4-swarm-spec`) — a
   versioned `swarm_spec` schema converging AgentForge's graph IR + RIG fleet cards +
   claude-swarm, plus a **Claude Code adapter** that executes them with proof-before-act,
   Verifier-Capture, and Gate-D halts.
3. **The Sellable Surface** — the AgentForge FastAPI/React app, hardened: Supabase Auth on
   every route, the `terminal_ws` root-shell removed from the product, CORS locked.

---

## Live brain state (2026-06-14)

| Corpus | Count | Notes |
|--------|-------|-------|
| `rag_patterns` promoted | **409** | 284 agent_indexer + 67 static + 56 shadcn UI + 2 stray test rows |
| └ agent fleet (`source='agent_indexer'`) | **284** | 220 `kind=agent` + 64 `kind=workflow`, all trusted-internal |
| `recall_vault` (doctrine docs) | **203** | the 122 Recall doctrine docs + more from the parallel rig_ops track |
| `chunks` (retrievable) | **1,386** | per-chunk, content-hash deduped |
| `proof_packets` (sealed, hash-chained) | **284** | one append-only proof per promoted agent |

Migrations `0001–0007` applied; tables `scrape_runs`, `proof_packets`, `chunks`,
`approval_queue` live.

---

## Architecture

```
                   ┌─────────────────────────────────────────────┐
  SOURCES          │  GEV INTAKE (app_studio/corpus/)             │   SUPABASE BRAIN
  ───────          │                                             │   ─────────────
  recall (122 docs)│  gev.score_candidate  → deterministic score │   rag_patterns
  agent_indexer  ──┼─►(stars/license/tests/readme/recency/dedup) ├──►  status: staged
   (.md/.yaml defs)│  gev.evaluate_doctrine → LLM rubric (temp 0) │     → candidate
  github (BLOCKED) │  promotion.evaluate_and_promote              │     → promoted ──► retrieval
  shadcn / static  │   trusted? bypass external gate (own fleet)  │   recall_vault + chunks
                   │   else: license_ok ∧ score≥θ ∧ verdict=PASS  │   proof_packets (append-only)
                   │   ALWAYS: Gate-D typed approval + seal proof │   scrape_runs (accounting)
                   └─────────────────────────────────────────────┘   approval_queue (Gate-D)
```

- **Trusted-by-default:** own-repo agent content (`sensitivity=internal`) promotes WITHOUT
  the external stars/license gate (it's your vetted fleet) — but is still content-hash
  deduped, `rig-secrets`/`RIG-Vault` HARD-BLOCKED, Gate-D'd, and proof-sealed. The external
  gate is never weakened for `github`/`shadcn`.
- **Promotion rate is the metric; volume is telemetry** (anti-Goodhart).
- **Two job lanes** (files-only until Gate-D deploy): Lane A = Supabase pg_cron + Edge
  Function (`supabase/functions/scrape-runner/`); Lane B = launchd local worker
  (`deploy/launchd/`, `scripts/run_local_worker.py`) for private clones.

---

## Quick start

```bash
# Prereqs: JIB_DATABASE_URL set to the Supabase Postgres DSN (secrets by reference, never inline).
cd ~/rig-operating-procedures

# Inspect the brain
python3 -m app_studio.rigapp.cli corpus status          # row counts + promotion_rate + DB availability
python3 -m app_studio.rigapp.cli db migrate --status     # which migrations are applied vs pending

# Preview a fill (NO writes) — Gate-D phrase required even in dry-run for trusted sources
python3 -m app_studio.rigapp.cli corpus fill --source agents --dry-run \
    --mission agentforge-1000x --approval "APPROVE agentforge-1000x"

# Live fill (Gate-D) — applies migrations + scrapes + scores + promotes + seals proofs
python3 -m app_studio.rigapp.cli db migrate                       # idempotent; grandfathers legacy rows
python3 -m app_studio.rigapp.cli corpus fill --source agents \
    --mission agentforge-1000x --approval "APPROVE agentforge-1000x"
```

### Tests

```bash
# Hermetic suite (no DB) — must pass with JIB_DATABASE_URL UNSET
env -u JIB_DATABASE_URL python3 -m pytest tests/ -q          # ~772 passed

# Real-Postgres integration tests (the ones that catch type-adaptation bugs)
JIB_DATABASE_URL=... python3 -m pytest tests/test_real_pg_types.py -q
```

---

## Key files

| Area | Path |
|------|------|
| GEV scorer + doctrine rubric | `app_studio/corpus/gev.py` |
| Promotion state machine + proof seal | `app_studio/corpus/promotion.py` |
| Fill orchestrator (sources, dry-run, trusted path) | `app_studio/corpus/fill.py` |
| Job runner (scrape_runs, kill-switch, cost-cap, overlap lock) | `app_studio/corpus/job_runner.py` |
| Migrate runner + grandfather | `app_studio/migrations.py`, `migrations/0001..0007*.sql` |
| Honest writer (savepoints, read-back counts) | `app_studio/scrapers/writer.py` |
| Promoted-only retriever | `app_studio/rag/retriever.py` |
| Agent/workflow indexer (the real fleet) | `app_studio/scrapers/agent_indexer.py` |
| UI-pattern indexer (`.tsx`) | `app_studio/scrapers/repo_indexer.py` |
| GitHub scraper | `app_studio/scrapers/github.py` |
| Recall doctrine ingest + chunks | `app_studio/recall/ingest.py` |
| Secrets HARD-BLOCK | `app_studio/scrapers/secrets_guard.py` |
| DB connection + dict→JSONB adapter | `app_studio/db.py` |
| Real-PG type tests | `tests/test_real_pg_types.py` |
| Mission packets (IQRSQPI chain) | `missions/agentforge-1000x/*.json` |

---

## Mission packet chain (sealed)

`IntentPacket → QuestionLedgerPacket → ResearchPacket → SpecPacket → UXWorkflowPacket →
PlanPacket → TestPlanPacket → EvolveRoutePacket` — 8/10 sealed, `chainOk: true`. ProofPacket
+ DoneContract remain open until the full mission ships (no fake greens).

The 9-chunk B3 plan (`PlanPacket.json`): **p0** foundation · **p1** GEV intake · **p2**
sources · **p3** job lanes · **p4** swarm spec · **p5** CC adapter · **p6** product surface ·
**p7** dogfood · **p8** design partner. The 1000x extension (p9–p14) is in `PHASE-1000X.md`.

---

## Lessons (durable)

1. **Hermetic fake-DB green ≠ live green.** The `FakeConn` is more permissive than real
   psycopg2 (accepts a UUID as anything, a dict as JSONB, never casts). It hid THREE
   live-only bugs — UUID-id cast to `int()`, raw-dict→JSONB, bare-string→JSONB verdict —
   surfaced only when the brain was actually filled. Fix: a `dict→Json` adapter in `db.py`
   kills the class; `tests/test_real_pg_types.py` (JIB-gated, TEMP TABLE) catches it forever.
   **Every live-DB-writing path needs a real-PG integration test before the product ships.**
2. **Migrate atomically or grandfather defensively.** Migration `0003` (a type mismatch)
   halted the chain right after `0002` (which stages all rows), so the grandfather never ran
   and the brain briefly went to 0 promoted. Recovered by hand. The migrate runner should be
   all-or-nothing, or the grandfather folded into the column-add migration.
3. **Scrape the right thing.** The first repo indexer captured 2,061 `.tsx` *UI* files —
   not the agent fleet. Caught the drift, built a real `agent_indexer` for definition files.
   "Best agents" must mean agent definitions, not whatever a generic scraper finds.
4. **Verify the artifact, not the agent's report.** Build agents died mid-run repeatedly
   (rate limits, stalls); their work persisted on disk and was committed/verified by reading
   the real git tree, never by trusting a (often empty) final message.

---

## Known blockers & open items

- 🔴 **GitHub scraping** — the account is flagged (`ERROR_TYPE_ACTOR_NOT_AUTHORIZED, cannot
  search code`). The `github` source is wired and license-capturing, but blocked externally.
- 🟡 **`job_runner` stale-lock reclaim** — a killed/timed-out CLI fill leaves a `'running'`
  `scrape_runs` row that `acquire_overlap_lock` then refuses against forever. Promotes persist
  (per-item commit), but the unattended product fill needs `acquire_overlap_lock` to reclaim a
  stale `'running'` row (older than ~30 min) before it's production-trustworthy. **Not yet built.**
- 🟡 **2 stray `test`/`test_suite` rows** promoted in the live brain (origin unknown, not
  created by this mission) — flagged, not deleted (look-before-delete on a shared DB).
- 🔴 **vulk.dev frontend** — out of credits; the cinematic product surface prompt is saved in
  `DECISIONS.md` and fires the moment credits are topped up.

See `HANDOFF.md` for the next-session pickup, `PROGRESS.md` for the chunk-by-chunk ledger,
`DECISIONS.md` for the locked decisions + Gate-D approvals, and `PHASE-1000X.md` for the
post-base 1000x roadmap.
