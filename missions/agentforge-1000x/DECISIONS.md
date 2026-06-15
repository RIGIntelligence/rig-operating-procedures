# agentforge-1000x — Decision Log (amendments after plan seal)

## DEC-1 (2026-06-11) — Scope re-lock: hosted production app via vulk.dev
**Mike's directive:** "meet the goal and make it 1000x better. I want a full production
app. use vulk.dev to build out the front and back end. use rig operating procedures,
loops, and rig app studio. keep going until completed."

**What changed from the sealed plan:** IntentPacket routeNotes said "local-first app +
Supabase as hosted brain." Mike explicitly re-locked to a HOSTED PRODUCTION app and named
vulk.dev as the build tool for the surface. This is an authorized human re-lock (North-Star
L2/L4), logged here rather than rewriting sealed packets.

**Reconciled three-tier architecture (honors the directive + keeps the irreplaceable engine):**
1. **vulk.dev** = production frontend + app shell (cinematic marketing hero + functional
   dashboards), generated/edited/deployed via the vulk MCP. This is "the front end" and the
   app's own BFF layer.
2. **RIG governed backend** = the existing AgentForge proof/swarm engine (FastAPI,
   core/src/agentforge, ~1847 tests) + the rigapp corpus. NOT rebuilt on vulk — vulk cannot
   host the proof runtime / Supabase brain. The frontend calls this over HTTPS.
3. **Supabase active brain** = the live rigapp corpus (rag_patterns 125 + recall_vault 25),
   extended per the p0-p8 plan (staging→promotion, GEV intake, scrape job lanes).

**Why not full vulk rebuild:** AgentForge's value is the engine (cognition gates, ProofPacket
runtime, swarm specs, deviation gate), not the chrome. Rebuilding the backend on a frontend
generator = trading a proven asset for an unproven one (North-Star L5). vulk owns the surface;
RIG owns the soul.

**vulk account:** key "RIG" (vk_sk_862e2a98), authed, 145 uses. Models incl. Claude Opus 4.8,
GPT-5.4, Gemini 3.1 Pro. create_project picks best-allowed when model omitted.

**Build method:** each plan chunk (p0-p8) runs through a RIG loop (EVOLVE/GEV) with real
tests + sealed proof. vulk surface generated build-one-to-lock (Mike reacts to the URL),
then iterated via edit_project. Gate-D still required before any deploy (p3 Edge Functions,
p6/p8 production deploy).

## GATE-D APPROVAL (2026-06-13) — live Supabase write authorized
Mike: "you have permission to write to supabase." This is the Gate-D approval for the
brain fill. BOUNDED SCOPE: (1) apply this mission's migrations 0001-0007 to the live
Supabase, (2) run `corpus fill` to scrape→stage→GEV-promote real items into the brain.
Does NOT authorize: force-push, row deletion, schema drops, or any other destructive op.
EXECUTION GATED ON SAFETY: the migrate runner's GRANDFATHER step (legacy 125 rows →
promoted, so the brain is not emptied) must be VERIFIED before any live apply. Sequence:
verified capability → `db migrate --status` (preview) → `corpus fill --dry-run` (preview)
→ live `db migrate` + `corpus fill`. Verified beats fast (the live DB is shared infra).

## DEC-2 (2026-06-11) — Build order this campaign
Two parallel tracks, because the frontend (vulk) and backend foundation (rigapp) are
independent until wiring:
- **Track FE:** vulk create_project → review URL → iterate to RIG design system → (Gate-D) deploy
- **Track BE:** p0-foundation → p1-gev-intake → p2-sources → ... through the loop, real tests,
  commit per green chunk, sealed proofs
Wiring (FE↔BE) happens at p6 (product surface) once both tracks have substance.
