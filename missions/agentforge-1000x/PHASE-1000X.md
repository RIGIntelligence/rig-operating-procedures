# AgentForge — the 1000x layer (executes AFTER p8 base goal ships)

**Base goal (p0–p8):** a governed production app — Supabase active brain + harness-agnostic
swarms + sellable surface + dogfood + 1 design partner. That makes it REAL.
**1000x layer (p9–p14):** turn "a governed brain that exists" into "a self-improving,
fleet-scale, cinematic product that compounds." Same loop: build → adversarial-verify → seal.

Each phase has a buyer/outcome done-test (not a feature count). Gate-D guards every outward step.

## p9 — The brain goes LIVE and compounds  *(turns the brain from empty to growing)*
Apply migrations 0001–0006 (Gate-D `APPROVE agentforge-1000x`), deploy the p3 job lanes
(Edge Function + pg_cron Lane A, launchd Lane B — Gate-D), so the scrape→GEV→promote loop
runs unattended 24/7 and the brain actually FILLS with promoted agents/workflows/doctrine.
- **Done-test:** the brain holds N≥50 promoted items from real scrapes, promotion-rate
  reported, count growing week-over-week — queryable live, not seeded.

## p10 — The 10 RIG swarm fleets execute for real  *(the swarms stop being data, start working)*
Encode the named fleets (GLIM /q · ESC /r · SPECTRA /spec · PLANFORGE /plan · FLOWFRAME
/design · VERIFY-UX /verify · EVOLVE /evolve · GEV /gev · SHIPLOCK /ship) as swarm_specs
(p4) executed through the CC adapter (p5), wired to the 9-stage packet pipeline.
- **Done-test:** a real feature builds end-to-end through the 9-stage swarm pipeline with a
  sealed, verifying proof chain — no human writing the packets by hand.

## p11 — Hybrid retrieval at scale  *(the brain gets smart, not just big)*
pgvector embeddings (real provider — Gate-D for the key), per-chunk vectors (p2 chunks table),
hybrid tsvector+cosine retrieval with the tsvector floor as fallback.
- **Done-test:** a semantic query returns relevant promoted items that keyword-only retrieval
  misses — measurably better recall on a held-out set.

## p12 — The self-improving flywheel  *(the 1000x core — it gets better while you sleep)*
Swarm proof outcomes + GEV promotion-rate feed back to retarget the scrapers and refine the
swarm specs (reuse the existing master/learning compounding pattern). The brain scores its own
outputs and closes the loop.
- **Done-test:** week N+1's brain/swarm output is measurably better than week N BECAUSE of
  week N's sealed proofs — and the test fails if the feedback is disabled (load-bearing, not a citation).

## p13 — Cinematic frontend + multi-tenant  *(the sellable surface becomes a product)*
vulk product surface live (when credits unblock; RIG-design prompt saved in DECISIONS.md),
multi-tenant RLS, billing tiers (Brief/Studio/Sovereign).
- **Done-test:** a second external design partner self-serves a build on the cinematic surface
  and pays — no hand-holding.

## p14 — Tribal/industry knowledge (the deferred Phase-2 sources)
HN/Reddit/engineering-blogs/YouTube scrapers through the SAME GEV intake + license/sensitivity
gates. Needs its own grill first (named source list, quality rubric per source).
- **Done-test:** tribal items promote through the identical gate; junk stays staged; no pool poisoning.

---
**Sequencing law:** p9–p14 do NOT start until the p0–p8 base goal's DoneContract seals. No
drift to the shiny enhancement while the core is unshipped (execution-doctrine R1/R8). The
flywheel (p12) is the actual 1000x — everything before it makes the flywheel possible.
