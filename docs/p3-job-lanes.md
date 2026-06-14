# p3 — Two-Lane Unattended Scrape Jobs

The corpus is fed by unattended scrape jobs that run on a **two-lane**
architecture. Both lanes call the **same engine** —
`app_studio/corpus/job_runner.py::run_source` — and both honor the same
operational contract: an overlap lock, a mid-run kill switch, a per-run cost cap,
and **read-back** accounting written to the `scrape_runs` table.

> **Nothing in p3 is deployed or installed.** The Edge Function, the pg_cron
> schedule, and the launchd job are **files only**. Activating any of them is a
> **Gate-D** action performed later by a human with a typed `APPROVE <missionId>`.

---

## The two lanes

| | **Lane A — hosted** | **Lane B — local** |
|---|---|---|
| Sources | Network-reachable (`shadcn`, `github`) | Private local clones (`indexer`), local-only (`static`, `recall`) |
| Scheduler | Supabase **pg_cron** | macOS **launchd** |
| Trigger path | pg_cron → **pg_net** → **Edge Function** → runner host | launchd → `scripts/run_local_worker.py` → runner |
| Why separate | Public sources can be fetched from anywhere | Restricted/private content is processed **where it lives** and **never** syncs to hosted Supabase; `rig-secrets` / `RIG-Vault` are hard-excluded |
| Descriptor (file only) | `supabase/functions/scrape-runner/index.ts`, `sql/pg_cron_schedule.sql` | `deploy/launchd/com.rig.agentforge.localworker.plist` (+ `README.md`) |

Lane A is the network-facing front door; the heavy deterministic
scrape→stage→promote work runs on the runner host, not inside the Edge Function.
Lane B keeps private data on-box by design.

---

## The engine: `run_source`

Both lanes converge on one function so there is no forked job logic:

```
run_source(source_name, conn, *, scraper, artifact_fn, mission_id, approval,
           kill_switch_check, cost_cap, cost_per_item, now_fn, llm)
```

Flow:

1. **Overlap lock.** Open a `running` row in `scrape_runs` for the source. If one
   already exists, **refuse** (`status="refused_overlap"`) instead of
   double-running. The `running` row *is* the lock.
2. **Scrape** (injected `scraper()` — no network in tests).
3. **Stage** each record under its own `SAVEPOINT` (reusing the writer's
   `_INSERT_SQL` + `_content_hash`), then commit. A poisoned record is rolled
   back and skipped, never inflating the count.
4. **Promote** each staged record via `promotion.evaluate_and_promote` (the one
   GEV state machine + the one proof hash-chain), polling the kill switch and
   cost cap between items.
5. **Finalize** with `status`, `finished_at`, and counts **read back from the DB**.

`now_fn` is injected so there is **no wall-clock dependence** in tests.

---

## The kill-switch / cost-cap contract

These are the operational safety rails. Both are sourced from `corpus_sources`
and enforced **identically** on both lanes.

### Kill switch

- `corpus_sources.kill_switch` (boolean, default `FALSE`).
- The runner polls `kill_switch_check()` **between items**. The moment it returns
  `True`, the run **halts immediately**, keeps the work already done, and is
  finalized `status='killed'`, `kill_switched=TRUE`.
- A killed run reports **honest partial counts** — never the full intended batch.
- Lane B's worker re-reads `corpus_sources.kill_switch` live each poll, so a human
  flipping the switch mid-run actually stops the in-flight job.
- To stop a source without uninstalling anything: set `kill_switch = TRUE`. A
  kill-switched source is a cheap no-op tick.

### Cost cap

- `corpus_sources.cost_cap` (numeric, nullable — `NULL` = uncapped).
- Each promoted item accrues `cost_per_item`. **Before** promoting an item, if
  doing so would push `cost_spent` over `cost_cap`, the run stops and finalizes
  `status='cost_capped'`. `cost_spent` **never exceeds** the cap.

### Read-back accounting (no fake-green)

`scrape_runs` records three counts, and only **one** is an attempt counter:

| column | meaning | source |
|---|---|---|
| `items_seen` | records the scraper produced | attempt count (honest telemetry) |
| `items_staged` | rows actually committed to `rag_patterns` | **DB read-back** |
| `items_promoted` | rows that reached `status='promoted'` | **DB read-back** |

A poisoned stage record lowers `items_staged` because it is read back from the DB,
not tallied from the loop. This is the same honesty guarantee as the p0 writer.

`scrape_runs.status` allowlist: `running | completed | killed | cost_capped | error`.

---

## What is Gate-D (do NOT do unattended)

Every outward/irreversible step here requires a typed `APPROVE <missionId>`:

- **Applying `migrations/0006_scrape_runs.sql`** to a live DB (`rigapp db migrate`).
  Migrations are files only; no runner auto-applies them.
- **Deploying** `supabase/functions/scrape-runner` (`supabase functions deploy`).
- **Applying** `sql/pg_cron_schedule.sql` (scheduling real network cron jobs). It
  lives under `sql/` — **not** `migrations/` — precisely so the migrate path never
  touches it.
- **Loading** the launchd job (`launchctl bootstrap …`). See
  `deploy/launchd/README.md`.

Until those human steps happen, p3 is inert: a pile of descriptors plus a tested,
hermetic engine.

---

## Tests

`tests/test_job_lanes.py` — hermetic, reuses `tests/_fakedb.py` (no live DB, no
scheduler, no network). Five gates, each **adversarially verified non-vacuous**
(each goes RED when its guard is broken, GREEN when restored):

1. Clean run → `completed` row with read-back counts.
2. Kill switch trips mid-run → `killed` with honest partial counts.
3. Cost cap → `cost_capped`, `cost_spent ≤ cap`.
4. Overlap lock → a concurrent same-source run is `refused_overlap`.
5. Counts are read-back, not attempts → a poisoned stage record lowers
   `items_staged`.

Run:

```sh
env -u JIB_DATABASE_URL python3 -m unittest tests.test_job_lanes
```
