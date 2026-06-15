# HANDOFF — AgentForge 1000x (for the next Claude session)

**Date:** 2026-06-14
**Repo/branch:** `~/rig-operating-procedures` @ `mission/agentforge-1000x` (pushed)
**Companion repo:** `~/agentforge` @ `feat/p4-swarm-spec` (pushed) — swarm spec + CC adapter + product security
**Read first:** `README.md` (this dir) for the full picture, then this file for the pickup.

---

## TL;DR — where we are

The **knowledge brain is LIVE-filled** on Supabase (409 promoted rows: 284 agents/workflows
each with a sealed hash-chained proof, 203 doctrine docs → 1,386 chunks). The backend mission
chunks **p0–p6a are shipped and adversarially verified**. Remaining: the product UI (p6b),
dogfood (p7), design partner (p8), the `job_runner` hardening, and the 1000x phases (p9–p14).

**Anchor block (fill before writing code):**
```
ACTIVE PROJECT : AgentForge 1000x — governed brain + swarm substrate + sellable surface
NORTH STAR     : a sellable product where one design partner runs a real build through it and pays/signs
                 (dogfood our own builds first). NOT a row-count.
PHASE          : base mission p6b→p8 pending; brain-fill goal MET for local sources
DONE LOOKS LIKE: p6b product UI wired to the brain + a dogfood build + job_runner hardened
```

---

## What's DONE (verified, pushed)

Backend (`~/rig-operating-procedures`, branch `mission/agentforge-1000x`):
- **p0 foundation** `e76b04c` — migrations, staging→promotion, honest writer, promoted-only retriever
- **p1 GEV intake** `aadcfd5` — deterministic scorer + license whitelist + LLM rubric + proof seal
- **p2 sources** `ee4123c` — recall ingest + github scraper + repo indexer (`rig-secrets` HARD-BLOCK proven)
- **p3 job lanes** `b0618cf`/`df87c36` — runner + scrape_runs + kill-switch/cost-cap/overlap; deploy files-only
- **3 real-PG type fixes** `8319596`,`2eafcf6` — UUID-id-as-int, dict→JSONB (adapter in db.py), bare-string verdict
- **real-PG integration test** `c6d6bb6` — `tests/test_real_pg_types.py` (JIB-gated)
- **agent indexer** `6f5738a` + fill wiring `cab36d7` — the real fleet (220 agents + 64 workflows)

App (`~/agentforge`, branch `feat/p4-swarm-spec`):
- **p4 swarm spec** `1d76c60` — schema + lossless converter, 72 workflows import-validated
- **p5 CC adapter** `787b041` — proof-before-act, Verifier-Capture, Gate-D halt (all non-vacuity proven)
- **p6a product security** `b61d6b5` — Supabase Auth on 99 routes, `terminal_ws` killed, CORS locked

Brain fill (live, Gate-D approved by Mike "you have permission to write to supabase"):
- migrations 0001–0007 applied; 284 agents promoted + proof-sealed; 122 doctrine docs → chunks.

---

## EXACT NEXT STEPS (in order)

### 1. (small, high value) Harden `job_runner` stale-lock reclaim
The unattended product fill ("Supabase does jobs") is not yet robust: a killed/timed-out CLI
`corpus fill` leaves a `'running'` `scrape_runs` row, and `acquire_overlap_lock`
(`app_studio/corpus/job_runner.py:73-91`) then refuses ALL future runs of that source forever.
- **Fix:** before `_running_count`, reclaim stale `'running'` rows (started_at older than a
  threshold, e.g. 30 min) → mark `'error'`. Use SQL `now() - interval` for real PG; make the
  cutoff injectable from `now_fn` so the hermetic `tests/test_job_lanes.py` can exercise it.
- **Verify:** add a test that a stale lock is reclaimed and a fresh run proceeds; a *recent*
  'running' lock is still honored (non-vacuity: break reclaim → stale-lock test goes red).
- Branch `mission/agentforge-1000x`, hermetic, then run `db migrate --status` is unaffected.

### 2. p6b — wire the product UI to the brain
The app (`~/agentforge`, `feat/p4-swarm-spec`) has FastAPI routes (now auth-gated) + a React
shell. Build the surfaces the SpecPacket/UXWorkflowPacket name, reading the live brain:
- Brain Intake Kanban (staged→candidate→promoted→rejected, GEV scores, promotion-rate header)
- Packet-chain rail per mission (a stage with no sealed inbound packet = BLOCKED, launch disabled)
- Gate-D approval queue (typed `APPROVE <missionId>` modal) · ProofPacket/RevokePacket browser
- Use the existing React app first; **vulk.dev** for the cinematic marketing surface when its
  credits are topped up (saved prompt in `DECISIONS.md`). vulk = enhancement, not critical path.

### 3. p7 dogfood → p8 design partner
Run one of our own app builds (TransformFit / recruiting / RIG GTM) through AgentForge end-to-end
with a sealed proof chain visible in-product; then a single-tenant deploy for one external design
partner (Gate-D for the deploy + any partner-facing send).

### 4. (optional, when GitHub unblocks) fill the github agent ecosystem
The `github` source is wired + license-capturing but blocked (Mike's account flagged). When
cleared, run `corpus fill --source github --mission agentforge-1000x --approval "APPROVE agentforge-1000x"`.

### 5. The 1000x phases (p9–p14)
See `PHASE-1000X.md` — only after the base mission's DoneContract seals. p12 (the self-improving
flywheel) is the real 1000x; everything before it makes the flywheel possible.

---

## HOW TO WORK THIS (process that held up)

- **Each chunk = a Workflow:** `build → adversarially-verify (break the gate, see it go RED,
  restore, md5-confirm) → repair → commit on green → push`. Keep workflows SMALL and
  single-deliverable — multi-deliverable agents died mid-run and lost the tail. Incremental
  commits inside a chunk so a crash leaves committed progress.
- **Verify the real git tree, never the agent's report.** Build agents frequently die before
  reporting (rate limits, stalls); their files persist. Run the tests yourself; break each gate
  yourself to prove non-vacuity before you trust it.
- **Hermetic tests run with `env -u JIB_DATABASE_URL`** (a live DSN is set in this env). Any new
  live-DB path needs a JIB-gated real-PG test (lesson #1 — see README).
- **northstar gate:** commits to this repo go through `northstar verify -- <cmd>` then `git push`.
  If push is blocked "SOURCE CHANGED", re-run `northstar verify` so the green matches the code.
- **Gate-D:** Mike's "permission to write to supabase" covers brain migrations + fills only.
  Deploys (Edge Function, launchd install, partner deploy), force-push, deletes, sends = fresh approval.
- **Don't touch Mike's parallel work:** the `sentinel-*` files, `shell/src/App.tsx`,
  `migrations/0008_sentinel_memory.sql`, `.claude/commands/sentinel*`, `supabase/functions/sentinel-*`
  are HIS (uncommitted in the tree). Scope every commit to your own files; explicit `git add <path>`, never `-A`.

---

## DO-NOT-REDO (locked facts)

- The brain schema is UUID-keyed (`rag_patterns.id`, `recall_vault.id` are `uuid`). Never `int()` a row id.
- Dicts adapt to JSONB automatically now (db.py registers `dict→Json`); JSONB columns need valid
  JSON — pass dicts, not bare strings.
- Own-fleet content is trusted-internal (bypasses external gate); external sources keep the full gate. Never globalize trust.
- `rig-secrets` / `RIG-Vault` are HARD-BLOCKED at indexing — non-negotiable, proven non-vacuous.
- The repo_indexer captures UI `.tsx`; the agent_indexer captures agent defs. They are SEPARATE, by design.

---

## OPEN DECISIONS / FLAGS FOR MIKE

- 2 stray `test`/`test_suite` rows promoted in the live brain (not ours) — delete or keep?
- `job_runner` hardening priority vs p6b UI vs vulk — recommend job_runner first (small, unblocks unattended fill).
- vulk credits + GitHub account flag are Mike-only unlocks.
