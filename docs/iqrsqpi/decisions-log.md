# RIG App Studio — Decisions Log

Decisions made autonomously under Mike's "build it all, don't stop" mandate
(2026-06-04). Each biased toward the more reversible option. Mike can override any.

## The 5 one-way doors (resolved)

| # | Decision | Choice | Why | Reversible? |
|---|---|---|---|---|
| D1 | A1 billing slot | **Own Stripe as a deterministic MIT template** (checkout + webhooks + portal), NOT paywalled ixartz billing | No dependency on a paid spine feature; full control of the payment path | YES |
| D2 | Backend language pin | **Python/FastAPI substrate + TS/Next frontend, bridged by OpenAPI** (schema-first = the det boundary; FastAPI emits OpenAPI → generated TS client) | A2 is the HIGH-confidence spine + matches the existing Python core + RIG's Python-heavy fleet; the OpenAPI seam keeps the frontend swappable | PARTIAL (seam isolates frontend) |
| D3 | Reproducibility binding (KPI-1) | **Tiered:** frontend + backend-template = byte-identical; AI-authored slots = cached-completion byte-stable + property-tested | Honest two-tier model already proven in Phase 0; cached completions make the AI slice replayable | YES |
| D4 | Runtime-AI archetype | **Allowed only as an opt-in, sandboxed, cache-fronted, fail-closed product feature** — never in the generator/control/verification path | Resolves the self-contradiction (the "intelligence engine" needs runtime AI) without polluting the deterministic generator | YES |
| D5 | Generate-into-Wasp/Encore vs copy-patterns | **COPY patterns into RIG-owned deterministic templates** (Jinja/AST); reuse OSS as vendored reference/libraries, NOT framework coupling | Max control + reversibility; avoids coupling to pre-1.0 / paid-platform frameworks (Wasp pre-1.0 single-server; Encore obs needs paid) | YES |

## Carried forward (locked earlier)

- Full-stack pivot (Gate-D approved) · generate/operate split is the moat.
- **Build A2 (FastAPI backend) first** — load-bearing substrate.
- **V1 = spectator + deterministic replay** (no free-form steering; steering is Phase-2, gated on "does the steered run still produce a replayable spec?").
- IQRSQPI engineering doctrine + prototype-led loops govern the buildout.

## Loop-1 reactions (Mike, 2026-06-04) — visualization + backlog correction

**D6 — Visual shell = 3 role-lenses on ONE event stream, switchable + dual-view (NOT one winner):**
- **Guided-Trust** = customer / executive / engineering-manager view (outside perspective, "walk them through so they see what's going on"; decision-level detail; the shareable trust layer).
- **Mission-Control** = the "I understand the whole entire process" view (full pipeline).
- **IDE-Dense** = the "I need to dive into the code — is it coded correctly, using the right ones, are there issues" view.
- Architecture: one typed event stream → three projections; **flip-switch between them AND a split/dual-pane to see two POVs at once** as the build runs. Guided-Trust is the customer-facing export. → drives `02-spec/06-visual-shell.md`.

**BACKLOG CORRECTION (invalidates the FORK-1 archetype set):** fitness/IG/intelligence-engine/automotive was the WRONG backlog (pulled from founder-intelligence-os). **The real RIG App Studio backlog:**
1. Building out **AI products & offerings**.
2. Setting up **automation webapps**.
3. Setting up **applications for companies who use RIG products** (client apps).
4. **RIG building out its own products** (RIG-owned).

**D7 — Archetype model (LOCKED, Mike confirmed 2026-06-04):** archetypes are defined by APP TYPE; owner is an orthogonal flag.
- **4 app-type archetypes:** **(1) API/service backend** (FastAPI spine — BUILD FIRST, all others sit on it) · **(2) AI product** (AI-native: chat/RAG/agent) · **(3) Automation webapp** (workflow/integration/scheduler/dashboard) · **(4) Full-stack web app / SaaS** (auth/DB/billing/portal CRUD).
- **Owner axis (orthogonal flag):** `RIG-internal` | `client` (client adds white-label theming, multi-tenancy, per-tenant isolation). Same archetype, different owner config — "build for a client" is a switch, not a rebuild. Keeps it to 4 archetypes, not 8.
- **AI-native = dedicated archetype (#2) AND a reusable capability** (the runtime-AI flag from D4 — sandboxed/cache-fronted/fail-closed — can be switched on for archetypes 1/3/4 too).
- **Supersedes** the wrong-backlog FORK-1 set (A1 SaaS / A2 backend / A3 admin / A4 CMS) in `01-Q-R-round1.md` and the backlog assumption in `02-spec/03-archetypes.md`. Canonical model: `02-spec/03-archetypes-MODEL.md`. Per-archetype skeleton/OSS-reuse detail from the old 03 still applies once re-mapped to these 4 types.

## Build order (dependency-sequenced)

P1 Contracts + spec schema → P2 A2 backend tier → P3 determinism/DoD proof backbone →
P4 A1/A3/A4 archetypes → P5 dormant operate lane + arm verb → P6 cloud adapter (portable
floor + Fly) → P7 visual Tauri shell (informed by Loop 1 mocks). Each phase: build →
adversarial red-team → verify (real proof gates) → commit.
