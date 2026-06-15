# agentforge-1000x — Build Progress

Mission dir: `~/rig-operating-procedures/missions/agentforge-1000x/`
Branch: `mission/agentforge-1000x` (pushed)

## Plan packets: 8/10 sealed (Intent→EvolveRoute), chainOk:true. ProofPacket+DoneContract open until build complete (no fake greens).

## Backend build loop (each chunk: characterize → build → adversarial-verify → repair, hermetic TDD, real proof)

| Chunk | State | Commit | Evidence |
|-------|-------|--------|----------|
| **p0 foundation** | ✅ VERIFIED | `e76b04c` | 648 tests green; writer savepoint + retriever filter non-vacuity proven; DSN scrubbed; migrations files-only |
| **p1 GEV intake** | ✅ VERIFIED | `aadcfd5` | 16 tests; GPL-block + proof-tamper + threshold plants all went red+restored; single hash-chain reused; REVOKE present; LLM injected |
| **p2 sources** | ✅ VERIFIED | `ee4123c` | recall ingest (`e686958`) + github license + indexer; rig-secrets HARD-BLOCK non-vacuity proven (plant→RED→restore); 702 tests green. NOTE: build agent died twice mid-build, work survived on disk via incremental commits + persisted-uncommitted — lesson: smaller single-deliverable chunks survive infra deaths |
| **p3 job lanes** | ✅ VERIFIED | `b0618cf`+`df87c36` | runner + scrape_runs read-back counts + kill-switch/cost-cap/overlap all non-vacuity proven; deploy artifacts files-only, verified NOTHING deployed (launchctl/find checked); 707 tests. First run both agents survived. |
| **p4 swarm-spec** | ✅ VERIFIED | `1d76c60` (agentforge `feat/p4-swarm-spec`, pushed) | swarm_spec v1 + lossless converter; 72 workflows imported/validated 0 fail; 63 tests; round-trip/validate/strictness non-vacuity proven; neutral harness_requirements; Mike's 27 dirty files + terminal_ws.py untouched. Edge-id uniqueness relaxed (3 real workflows have dup edges — spec must not exceed its source). |
| **p5 CC adapter** | ✅ VERIFIED | `787b041` (pushed) | Executor via register_executor; A1 real/A2 injected/A3-A4 injected-fail-closed; proof-before-act + Verifier-Capture + Gate-D halt + gate-fail-block all non-vacuity proven; zero exec surface (AST-scan); proof/IAA reused not forked; Mike's 27 files clean. |
| **p6a product security** | ✅ VERIFIED | `b61d6b5` (pushed) | 99 product routes under Depends(verify_jwt) across 13 routers; auth bypass→99/99 RED proven; terminal_ws root-shell unreachable on product app (proven); non-loopback fails closed; CORS rejects null; 126 tests; Mike's 27 files untouched. |
| **NEW GOAL: fill the brain** | 🟡 PARTIAL — recall DONE LIVE | `312fbf4` cap + `7ce0fe1` fix | **LIVE Supabase filled: recall_vault 25→126 docs, chunks 0→770, rag_patterns promoted=125 intact.** Schema migrated (0001-0007), all 4 tables created, retrieval verified. INCIDENT: 0003/0004 FK uuid-vs-bigint bug halted chain after 0002 → brain briefly emptied (0 promoted) → hand-grandfathered to restore 125 → fixed types → completed. LESSON: hermetic fake-DB can't catch real-PG type mismatches or real-source wiring gaps. **BLOCKED: github (Mike's account flagged — ERROR_TYPE_ACTOR_NOT_AUTHORIZED, can't search code).** FOLLOW-UP: indexer not wired into fill.py cli_sources (only shadcn+github wired); migrate runner needs all-or-nothing txn + grandfather-in-0002 + real-DB integration test before fresh-deploy (p8). |
| p6b product surface (UI) | HELD | — | resumes after brain filled; packet-rail / kanban / approval modal; existing React now, **vulk when funded** |
| p7 dogfood | queued | — | own builds through AgentForge |
| p8 partner | queued | — | single-tenant deploy, 1 design partner (Gate-D) |

## Frontend track (vulk.dev)
🔴 BLOCKED — vulk out of credits/capped (2 generation failures, empty projects). Saved prompt in DECISIONS.md.
Mike's unlock: top up vulk credits → say go → fire saved prompt → URL to review.

## Notes
- Mike committed `5e9db46` (his own rig_ops CLI/MCP surface) on the branch — app_studio core untouched, no conflict.
- Hermetic test runner requires `env -u JIB_DATABASE_URL` (a live Supabase DSN is set in this env).
- Migrations 0001-0004 are FILES ONLY. Applying = Gate-D + a `rigapp db migrate` runner (p3).
