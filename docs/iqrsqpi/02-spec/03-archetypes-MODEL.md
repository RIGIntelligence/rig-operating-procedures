# Archetype Model (CANONICAL — supersedes the backlog assumption in 03-archetypes.md)

Locked by Mike 2026-06-04 (decisions-log D7). The earlier `03-archetypes.md` was
authored against the WRONG backlog (fitness/IG/intelligence/automotive, pulled from
founder-intelligence-os). Its per-archetype *skeleton + OSS-reuse detail* is still
useful, but the archetype identities below are canonical — re-map that detail to these.

## Two axes (not one flat list)

RIG App Studio's real backlog = **app type × owner**, not four flat products.

### Axis 1 — APP TYPE (the archetype: distinct deterministic skeleton + AI slots)

| # | Archetype | What it is | Deterministic skeleton | AI slots / capability |
|---|---|---|---|---|
| **A1** | **API / service backend** | The typed FastAPI spine. **Build first** — A2/A3/A4 all sit on it. | FastAPI + SQLModel/Drizzle + Postgres + Alembic + JWT + OpenAPI→TS client + Docker/CI (full-stack-fastapi-template patterns, MIT, COPIED in) | narrow per-resource business logic only |
| **A2** | **AI product** | An AI-native offering (chat / RAG / agent / "intelligence"). | A1 backend + a sandboxed AI service layer (cache-fronted, rate-limited, fail-closed — D4) + eval harness | runtime AI is the product; still deterministic scaffolding around it |
| **A3** | **Automation webapp** | Workflow / integration / scheduler / dashboard apps. | A1 backend + job/queue/worker + connector framework + a control UI | AI slots optional (capability flag) |
| **A4** | **Full-stack web app / SaaS** | General CRUD product: auth, DB, billing, portal. | A1 backend + Next/TS frontend (own Stripe template — D1) + multi-tenant data layer | domain schema + copy slots |

### Axis 2 — OWNER (orthogonal flag, NOT a separate archetype)

`owner: RIG-internal | client`
- **RIG-internal** — RIG builds the product for itself.
- **client** — RIG builds it for a company that uses RIG products; adds **white-label theming, multi-tenancy, per-tenant isolation**.

Same archetype skeleton; owner is a config switch. This is how "applications for
companies who use RIG products" and "RIG building out its own products" both fall out
of ONE archetype set. **4 archetypes, not 8.**

## AI-native is both an archetype AND a capability

- **A2 (AI product)** is the first-class, robust pattern for AI-native apps.
- The **runtime-AI capability** (D4: sandboxed / cache-fronted / rate-limited / fail-closed,
  never in the generator or verification path) is a **reusable flag** that A1/A3/A4 can
  switch on (e.g. a SaaS with an AI assistant feature).

## Build order implication

A1 (backend substrate) is built and hardened first — it is the load-bearing spine under
every other archetype. Then A4 (full-stack SaaS, the broadest CRUD surface), then A3
(automation), then A2 (AI product, which layers the sandboxed AI service on A1). The
owner=client flag (white-label/multi-tenant) is added once A1+A4 are solid.

## Status

🟢 Model locked. Per-archetype deep specs (skeleton files, AI slots, golden suites) to be
(re-)authored against THIS model when the build engine resumes — see HANDOFF.
