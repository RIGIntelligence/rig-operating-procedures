# RIG App Studio — Spec §03: The 4 Archetypes (D7 canonical)

> **IQRSQPI Step S (Spec).** Runs under
> [`../../process/IQRSQPI-ENGINEERING.md`](../../process/IQRSQPI-ENGINEERING.md)
> for [`../../process/INTENT.md`](../../process/INTENT.md). Inputs:
> [`03-archetypes-MODEL.md`](./03-archetypes-MODEL.md) (the **canonical** D7 archetype
> model — this file is its deep expansion), [`../01-Q-R-round1.md`](../01-Q-R-round1.md)
> (graded research, 12-item KPI bar), and [`../decisions-log.md`](../decisions-log.md)
> (D1–D7 locked).
>
> Every line is tagged **AUTO** (settled, buildable as written), **DRAFT** (right
> shape, eyeball before commit), or **FLAG** (needs Mike's call / a research round
> before it counts). Research claims are cited; **no number is invented** — where
> Round-1 caught a fabrication, this spec uses the corrected figure or refuses the
> number outright.

---

## §03.−1 — RE-AUTHOR NOTICE (read first)

**AUTO.** This file was **re-authored 2026-06-04** against the **D7 canonical model**
([`03-archetypes-MODEL.md`](./03-archetypes-MODEL.md)). The previous revision was written
against the WRONG backlog/letters (it used `A2`=backend, `A1`=SaaS, `A3`=Refine-admin,
`A4`=CMS, and had **no AI-product archetype**). D7 supersedes that. The canonical four are:

| New | Archetype | Build order | What it is | Old §03 source re-mapped here |
|---|---|---|---|---|
| **A1** | **API / service backend** | **1st (substrate)** | The typed FastAPI spine; A2/A3/A4 all sit on it. | old §03.1 ("A2 backend") — carried over, re-lettered |
| **A2** | **AI product** | 4th | AI-native offering (chat / RAG / agent); runtime AI **is** the product, sandboxed (D4/Z3). | **NET-NEW** (old file had no AI archetype) |
| **A3** | **Automation webapp** | 3rd | Workflow / integration / scheduler / dashboard / internal-tool. | old §03.3 (Refine admin) folds in as the "control-UI" mode; + jobs/queue/connectors added |
| **A4** | **Full-stack web app / SaaS** | 2nd | General CRUD: auth, DB, billing, portal, multi-tenant. | old §03.2 ("A1 SaaS") + old §03.4 (Astro marketing site) folded in as the public surface |

**Owner is an orthogonal flag, not a 5th archetype** (D7): `owner ∈ {RIG-internal, client}`.
`client` adds white-label theming + multi-tenancy + per-tenant isolation **as config**, not a
rebuild. **4 archetypes, not 8.** See §03.0.2.

> **RESOLVED (was FLAG F0 — sibling-doc letter drift; closed by the Tier-0 re-letter pass,
> MASTER-SPEC MF-1).** All sibling specs are now re-lettered to the D7 canonical four
> (`A1_BACKEND` / `A2_AI_PRODUCT` / `A3_AUTOMATION` / `A4_SAAS`) with the orthogonal
> `owner: {RIG-internal, client}` flag: `01-architecture-lattice.md` (L2 + §4.1),
> `04-proof-kpi-gates.md` (gate↔archetype matrix + the `G19` AI-product family),
> `05-contracts-schema.md` (the frozen `Archetype` enum + `owner` field, default `A1_BACKEND`),
> and `07-build-plan.md` (P2 builds A1; P4 builds A4 → A3 → **A2 AI product**, the
> previously-absent phase). `02-det-prob-boundary.md` is letter-agnostic (zone model Z0–Z3).
> The dead FORK-1 set (A1 SaaS / A2 backend / A3 Refine-admin / A4 Astro-CMS) is purged from
> every section body; surviving mentions are purge-directive notices only. The earlier claim
> that build phases "carry over unchanged" was **wrong and is retracted** — the AI-product
> archetype is structurally net-new (a runtime AI service, not a frontend skin) and reframed P4.

---

## §03.0 — What an archetype IS (the shared contract)

**AUTO.** Every archetype, A1–A4, is the same five-part object. The studio does not
have four pipelines; it has **one pipeline with four template packs**. This follows
directly from D5 (*copy OSS patterns into RIG-owned deterministic templates, not
framework coupling*) and from the one-pipeline lattice in
[`01-architecture-lattice.md`](./01-architecture-lattice.md).

```
archetype = ⟨ SKELETON, SLOTS, OSS-COPIED, REF-ARCH, PROOF-SUITE ⟩
```

| Part | What it is | Det / Prob | Reproducibility tier (D3) |
|---|---|---|---|
| **SKELETON** | The deterministic file tree: structure, wiring, schema-first data/API/type layer, migrations, CI/CD, deploy manifests. Rendered by Jinja + AST (ts-morph / libcst), zero model calls. | **Deterministic** (Zone Z1) | **Byte-identical** (Tier 1) — `artifact_tree_sha256` equal across runs/dirs. |
| **SLOTS** | Named, narrow holes (≤~50 LOC each) the LLM fills *at generation time only* (Zone Z2). Each slot has a typed signature, a pre/post contract, and golden fixtures. | **Probabilistic** (compile-time only) | **Cached-completion byte-stable + property-tested** (Tier 2). |
| **OSS-COPIED** | Specific patterns lifted from a named, license-cleared OSS repo into a RIG-owned template — **the pattern, not the dependency**. | Deterministic (it's a template) | Tier 1. |
| **REF-ARCH** | The one-page picture: layers, the schema-first seam, the deploy path, the data lifecycle. | n/a (doc) | n/a |
| **PROOF-SUITE** | The per-archetype golden + proof gates that make "it works" un-fakeable (the 12-item KPI bar, instantiated — see [`04-proof-kpi-gates.md`](./04-proof-kpi-gates.md)). | Deterministic harness | Hash-bound into ProofPacket |

**The det/prob line is identical for all four (FORK-2, D2):** the LLM runs *once*, at
generation, to fill SLOTS (Zone Z2). The generated artifact then runs in production with
**zero model calls** — **except** A2's first-class runtime-AI layer and any archetype that
opts into the Z3 capability flag, which are sandboxed/cache-fronted/fail-closed and never
in the generator/control/verify path (D4). "AI writes the program; AI is not the program
— unless the product itself IS AI, and then only behind the Z3 sandbox."
[Source: 01-Q-R-round1.md §FORK-2, MED; decisions-log.md D4; 02-det-prob-boundary.md §1.]
**AUTO.**

**The schema-first seam is the deterministic boundary (D2):** FastAPI emits the
OpenAPI document; the TS/Next frontend (and the A3 control-UI, and any A2 product UI) is
generated *from* that document. Backend and frontend never share hand-written types — the
contract is the single source of truth, and it is deterministic.
[Source: decisions-log.md D2, PARTIAL-reversible.] **AUTO.**

### §03.0.1 — Where the existing code sits

**AUTO.** The current `app_studio/` tree (spec_parser → scaffold_generator →
component_emitter → route_builder → deploy_advisor, all Jinja-rendered, all offline,
`artifact_tree_sha256` proving Tier-1 determinism) is a **working frontend prototype** —
Vite + TS + React + Tailwind + React-Router, no backend. It is **not discarded**; it is
the seed of the **A4 frontend tier** and the proof-of-method for the whole "Jinja
templates + path-independent hash + offline generation" thesis. What it lacks (and what
this spec adds) is: the **A1 backend substrate**, the OpenAPI seam, the schema-first data
layer, real proof gates beyond `smoke.py`, and the A2/A3 packs. **FLAG (F1):** the current
frontend is Vite-SPA + React-Router; the archetypes below standardize on **Next.js** (App
Router) for the generated-client target — reconciliation is a Mike call (§03.6).

### §03.0.2 — The OWNER flag (orthogonal, D7 Axis 2)

**AUTO.** Owner is a **config switch on the same skeleton**, never a separate archetype.

| `owner` value | Adds (on top of the chosen archetype) | Where it lands |
|---|---|---|
| **`RIG-internal`** (default) | nothing — single-tenant, RIG's own branding | n/a |
| **`client`** | (a) **white-label theming** — brand tokens injected at the deterministic theme layer; (b) **multi-tenancy** — schema-per-tenant data isolation; (c) **per-tenant isolation** gate | A1 `tenancy.py` + theme tokens; A4 inherits both; A3/A2 inherit when client-owned |

This is how D7's backlog items #3 ("applications for companies who use RIG products") and
#4 ("RIG building out its own products") both fall out of ONE archetype set: same A1/A2/A3/A4
skeletons, `owner=client` vs `owner=RIG-internal`. The `client` flag's three additions are
**deterministic** (theme tokens are Z1 template data; tenancy is the A1 `tenancy.py`
template). **No new AI slot is introduced by the owner flag.** [Source: 03-archetypes-MODEL.md
Axis 2; decisions-log.md D7.] **AUTO.** Per-tenant isolation is proven by gate
**G-OWNER-1** (§03.0.3).

### §03.0.3 — Cross-cutting owner/proof gates

**AUTO.** These run for **any** archetype when `owner=client`:

| Gate | Proves | Pass condition |
|---|---|---|
| **G-OWNER-1 tenant isolation** | No cross-tenant leak | tenant A's session cannot read/write tenant B's schema (extends A1 G7 IDOR to the tenant axis) |
| **G-OWNER-2 theme determinism** | White-label is reproducible, not AI-styled | brand-token injection is Z1 template data → `artifact_tree_sha256` stable for a fixed token set |

---

## §03.1 — A1: API / service backend (THE SUBSTRATE — builds first)

> **Lead archetype.** A1 is the load-bearing substrate (D7, D2, build-order P2/P4-first).
> It is the only archetype graded **HIGH** in Round-1 (the "API/service backend" lane), and
> every other archetype either *is* a frontend bolted to an A1 backend (A4, A3's control-UI),
> *layers a sandboxed AI service on it* (A2), or *adds workers/connectors to it* (A3). Build
> this first, harden it, and the other three are largely composition. **AUTO.**
>
> *(This is the old §03.1 "A2 FastAPI backend" content, re-lettered to A1 per D7. Skeleton,
> slots, OSS borrows, and proof gates are preserved; slot IDs are now `A1-S*`.)*

### §03.1.1 — Deterministic skeleton (files / structure)

**AUTO** unless tagged. RIG-owned, Jinja+AST-rendered, zero model calls (Zone Z1). Paths
are relative to the generated app root `{{app_slug}}/`.

```
{{app_slug}}/
├── pyproject.toml                  # pinned deps; uv/pip lockfile committed (KPI: reproducible CI)
├── uv.lock                         # AI-chosen deps locked here, never re-rolled by patch lane (KPI-bar item 11)
├── Dockerfile                      # multi-stage; SHA-pinned base image (KPI-bar: base-image reproducibility)
├── docker-compose.yml              # app + postgres for local + ephemeral-env gate
├── .github/workflows/ci.yml        # DORMANT until armed (mirrors deploy_advisor.py Gate-D pattern)
├── alembic.ini
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI() app factory; mounts routers; /health, /readyz
│   ├── settings.py                 # pydantic-settings; secrets via reference, never raw env (KPI-bar item 9)
│   ├── db.py                       # async engine + session dependency (asyncpg)
│   ├── deps.py                     # auth dependency, current_user, pagination params
│   ├── tenancy.py                  # ONLY when owner=client: schema-per-tenant isolation (G-OWNER-1)
│   ├── models/                     # SQLAlchemy 2.0 declarative models (DETERMINISTIC — from spec entities)
│   │   ├── __init__.py
│   │   └── {{entity}}.py
│   ├── schemas/                    # Pydantic v2 request/response models (DETERMINISTIC — derived from models)
│   │   └── {{entity}}.py
│   ├── routers/                    # one router per entity; CRUD wired deterministically
│   │   └── {{entity}}.py
│   ├── services/                   # ← AI SLOTS LIVE HERE (Zone Z2 — narrow business logic only)
│   │   └── {{entity}}_service.py
│   ├── security.py                 # password hashing (argon2), JWT mint/verify — TEMPLATE, not AI
│   └── observability.py            # OTel spans + RIG-owned event schema (OTel = export adapter, KPI-bar item 7)
├── migrations/
│   └── versions/                   # alembic revisions, generated from model diffs (DETERMINISTIC)
├── tests/
│   ├── conftest.py                 # testcontainers-postgres fixture OR docker-compose pg (see §03.1.5 FLAG)
│   ├── test_health.py
│   ├── test_{{entity}}_crud.py     # golden CRUD round-trip per entity
│   ├── test_{{entity}}_service.py  # property tests for the AI slot
│   └── test_authz.py               # OWASP IDOR / authz gate (KPI-bar miss #2)
├── scripts/
│   ├── seed.py                     # deterministic seed for ephemeral-env gate
│   └── load_test.js                # k6 script — EXECUTED, fails the build (KPI-bar item 6)
└── openapi.json                    # emitted artifact: the det boundary every other archetype consumes
```

**Why these and not a framework adopt-as-is:** Round-1 explicitly warns *"adopt-as-is ≠
deep"* and that forking inverts maintenance into RIG's CVE liability
[Source: 01-Q-R-round1.md §FORK-1]. D5 resolves this: we **copy the structure** of
`fastapi/full-stack-fastapi-template` into the templates above, but every file is
RIG-owned and regenerable, so a CVE bump is a template edit + re-render, not a fork
merge. **AUTO.**

**Schema-first, structurally:** `app/models/` is the single source of truth. `schemas/`
and `migrations/versions/` are **derived deterministically** from models — Pydantic
schemas via a fixed model→schema transform, Alembic revisions via `alembic revision
--autogenerate` against the model diff. The OpenAPI doc falls out of FastAPI for free.
This makes the data/API/type layer a deterministic spine — the AI **cannot** emit an
unauthenticated mutation because the router + `deps.py` auth dependency are template
code (Zone Z1), not slot code. [Source: 01-Q-R-round1.md §FORK-2 — "authorization made
structural".] **AUTO.**

### §03.1.2 — AI-filled slots (named, narrow — Zone Z2)

**AUTO.** Each slot is a typed function body in `app/services/{{entity}}_service.py`.
The signature, the surrounding class, the dependency injection, and the call site are
**all deterministic template**. The LLM fills *only the body*, ≤~50 LOC, once, at
generation. Every slot ships with golden fixtures and property contracts.

| Slot ID | Location | Signature (deterministic; body = AI) | Contract (property-tested) |
|---|---|---|---|
| `A1-S1` | `services/{{entity}}_service.py::compute_derived` | `def compute_derived(self, row: {{Entity}}) -> dict` | pure; same input → same output; no I/O; total over the typed domain |
| `A1-S2` | `services/{{entity}}_service.py::validate_business_rule` | `def validate_business_rule(self, payload: {{Entity}}Create) -> None` (raise `ValidationError`) | raises only `ValidationError`; never mutates; deterministic verdict |
| `A1-S3` | `services/{{entity}}_service.py::apply_transition` | `def apply_transition(self, row, action: str) -> {{Entity}}` | returns a **new** object (immutability rule); only legal transitions; closed over the action enum |
| `A1-S4` (opt) | `services/search_service.py::rank` | `def rank(self, rows: list[{{Entity}}], query: str) -> list[{{Entity}}]` | permutation of input (no rows invented/dropped); stable for equal scores |

**Hard asymmetry (D2 / Round-1 §FORK-2, a decision not a cited result):** the AI
verifier may **DOWNGRADE a deterministic pass, never UPGRADE a deterministic fail.** A
slot whose property test fails is a build failure — the AI does not get to vouch for
it. [Source: 01-architecture-lattice.md §1.2.] **AUTO.**

**Slot reproducibility (D3 Tier 2):** each slot's completion is cached by
`key = sha256(prompt + model_id + params)`; replay reads the cache, it does **not**
re-roll the LLM. [Source: 01-Q-R-round1.md §FORK-2 — "cached completions … replay,
don't re-roll".] Byte-determinism of the *inference itself* is available on RIG's
pinned local fleet via batch-invariant kernels [Source: 01-Q-R-round1.md integrity
note, Thinking Machines Sep-2025] — but we do **not depend on it**; the cache is the
floor, batch-invariance is the bonus. **DRAFT** (cache layer exists in thesis; the
`key` schema and on-disk format are unbuilt — spec'd in §05 Contracts, see F6).

### §03.1.3 — OSS patterns COPIED in (with license)

**AUTO.** "Copied in" means the *pattern/structure* is reproduced inside a RIG-owned
Jinja/AST template (Zone Z1). We do **not** vendor the repo or couple to it as a
framework (D5). Where a number could be invented, it is omitted — these are structural
borrows, not benchmarked claims.

| Pattern copied | From (named source) | License | What we take | What we DON'T take |
|---|---|---|---|---|
| Project layout, app-factory, async session dep, settings pattern | `fastapi/full-stack-fastapi-template` | **MIT** [Source: 01-Q-R-round1.md §FORK-1, HIGH] | The file/dir shape + DI idioms, rewritten as templates | Their SQLModel coupling (we use SQLAlchemy 2.0 + Pydantic v2 separately for a cleaner det boundary — **DRAFT**) |
| OAuth2 password flow + JWT bearer | FastAPI official security docs / starter | MIT-equivalent (docs) | The dependency-based auth idiom in `security.py` + `deps.py` | n/a |
| Expand → backfill → contract migration discipline | Alembic conventions + KPI-bar item 3 | Alembic = **MIT** | Migration *shape* (three-phase safe migration) | n/a |
| Containerized test DB | `testcontainers-python` | **MIT** | The ephemeral-DB-per-test-run pattern | Privileged-Docker-in-Cloud (violates local-first — see §03.1.5 FLAG) [Source: 01-Q-R-round1.md KPI-bar trap] |
| Load script shape | k6 examples | k6 = **AGPL** → **external tool only**, never linked/vendored [Source: 01-Q-R-round1.md KPI-bar trap] | The `.js` scenario shape | The k6 binary inside our supply chain (run as external CLI) |

**License hard-excludes carried from Round-1:** Directus (MSCL "Competing Uses"),
Clerk (paid per-MAU), Atlas `migrate lint` (PAID v0.38+ — use Alembic's own checks, not
Atlas). [Source: 01-Q-R-round1.md §FORK-1 + KPI-bar.] **AUTO.**

### §03.1.4 — Reference architecture

**AUTO (doc).**

```
                         ┌──────────────────────────────────────────────┐
  spec (1 paragraph) ──► │  RIG App Studio generator (offline, det)     │
                         │  parse → entities → models → schemas/routers │
                         │  → AI fills services/* slots (compile-time)  │
                         └───────────────┬──────────────────────────────┘
                                         │ emits
                                         ▼
   ┌─────────────────────────────────────────────────────────────────────┐
   │  A1 artifact (runs with ZERO model calls)                           │
   │                                                                     │
   │   HTTP ─► routers/ (det) ─► deps.py auth (det) ─► services/ (AI slot)│
   │                                   │                     │           │
   │                                   ▼                     ▼           │
   │                              schemas/ (det)        models/ (det)    │
   │                                                         │           │
   │                                                         ▼           │
   │                                              SQLAlchemy ─► Postgres │
   │                                                                     │
   │   FastAPI ──emits──► openapi.json  ◄── the deterministic seam ──►   │
   │                                       (consumed by A2/A3/A4 frontends)│
   │   observability.py ─► RIG event schema ─► OTel export adapter       │
   └─────────────────────────────────────────────────────────────────────┘
                                         │
        deploy: ONE golden path ─► Docker image (SHA-pinned) ─► Fly/portable floor
        migrations: expand→backfill→contract, image+schema rollback decoupled
```

The seam (`openapi.json`) is the whole point: it is deterministic, it is the contract,
and it makes every consuming frontend swappable (D2 "PARTIAL reversible — seam isolates
frontend"). **AUTO.**

### §03.1.5 — Per-archetype golden / proof suite

**AUTO** unless tagged. This is the 12-item KPI bar [Source: 01-Q-R-round1.md §KPI bar,
HIGH; instantiated in [`04-proof-kpi-gates.md`](./04-proof-kpi-gates.md)] instantiated
for A1. **"done" = hard AND, hash-bound into the ProofPacket** — any single gate failing
fails the build. Mirrors the existing honesty model in `app_studio/regression/run_all.py`
(real vs stub, `MIN_REAL_TESTS`).

| Gate | What it proves | Pass condition | Tier |
|---|---|---|---|
| **G1 byte-determinism** | Skeleton is reproducible | `artifact_tree_sha256` equal across 2 runs into 2 dirs (extend existing `determinism.py` to the Py tree) | 1 |
| **G2 typecheck/lint** | Static floor | `ruff` + `mypy --strict` clean on generated Python | 1 |
| **G3 OpenAPI golden** | The seam is stable | `openapi.json` byte-matches golden for the example spec | 1 |
| **G4 ephemeral-env gate** | It actually boots | spin pg → migrate → seed → boot → `GET /health` 200 → e2e CRUD → teardown. **Skipping = hard fail.** [KPI-bar item 5] | n/a (gate) |
| **G5 k6 load gate** | It scales (KPI #3) | executed k6 run; p95 latency + error-rate thresholds; **fails the build** if breached [KPI-bar item 6] | n/a (gate) |
| **G6 safe-migration check** | No destructive migration | expand→backfill→contract lint via Alembic (NOT paid Atlas); rollback dry-run | 1 |
| **G7 authz / IDOR** | No broken object-level auth | `test_authz.py`: user A cannot read/write user B's rows [KPI-bar miss #2 OWASP] | 1 |
| **G8 slot property tests** | AI slots honor contracts | each `A1-S*` property test green; **mutation-tested** so green isn't vacuous [KPI-bar miss #5] | 2 |
| **G9 slot replay** | AI slot is reproducible | re-run from completion cache → byte-identical service file | 2 |
| **G10 ProofPacket** | It can't lie | every "passed ✓" bound to a real tool exit code; artifact hash matches disk; hard-AND across G1–G9 | hash-bound |

**FLAG (F2) — testcontainers vs compose:** Round-1 flags Testcontainers needs *privileged
Docker* and Testcontainers-Cloud *violates local-first* [Source: 01-Q-R-round1.md
KPI-bar trap]. **Decision needed:** local privileged Docker (fine on the fleet, awkward
in some CI) vs a plain `docker-compose` Postgres for G4. Default lean: **compose pg for
the gate, testcontainers optional** — confirm with Mike.

**Note — runtime-AI is NOT an A1 concern.** Any runtime LLM on A1 is the **Z3 capability
flag** (§03.2.6), specced fully under A2. A1's substrate proof carries **zero** runtime-AI
surface unless the flag is explicitly switched on. [Source: decisions-log.md D4.]

---

## §03.2 — A2: AI product (AI-native — runtime AI IS the product)

> **NET-NEW archetype (no predecessor in the old file).** A2 is an AI-native offering —
> chat / RAG / agent / "intelligence engine" — where the runtime LLM *is the product*, not
> a generation-time slot. It is **A1 + a sandboxed AI service layer (Zone Z3) + an eval
> harness**. Per D7 it is both a **first-class archetype** AND the canonical home of the
> **runtime-AI capability** that A1/A3/A4 can switch on. Build **after** A1 (it layers on
> the substrate) — build-order P4-last. [Source: 03-archetypes-MODEL.md A2 + "AI-native is
> both an archetype AND a capability"; decisions-log.md D4.] **AUTO** unless tagged.

### §03.2.1 — Deterministic skeleton (delta over A1)

**AUTO.** A2 inherits the entire A1 backend skeleton and adds a **sandboxed AI service**
whose *scaffolding* is fully deterministic — only the model call itself is probabilistic,
and it is fail-closed.

```
{{app_slug}}/
├── backend/                        # = the full A1 skeleton (§03.1.1), unchanged
│   └── app/
│       ├── ai/                     # ← the Z3 runtime-AI layer (deterministic scaffold; LLM behind it)
│       │   ├── __init__.py
│       │   ├── provider.py         # model-client adapter — ONE pinned provider, SHA/version-pinned (det wiring)
│       │   ├── cache.py            # response cache (key = sha256(prompt+model+params)) — fronted, fail-open-to-cache
│       │   ├── ratelimit.py        # per-tenant + global token-bucket (det)
│       │   ├── circuit.py          # circuit-breaker → fail-CLOSED default (no answer beats a wrong answer)
│       │   ├── guardrails.py       # input/output validation; PII + prompt-injection filters (det checks)
│       │   ├── retriever.py        # RAG: vector store query (det wiring; ranking is a slot — A2-S2)
│       │   └── prompts/            # versioned prompt templates (Z1 — RIG-owned, byte-stable, NOT slot-authored)
│       │       └── {{capability}}.prompt.md
│       ├── routers/ai.py           # /ai/{capability} endpoints — det wiring, sandboxed handler
│       └── services/ai_service.py  # ← thin AI slots: orchestration glue only (A2-S1)
├── evals/                          # AI eval harness — the A2 analog of a load test
│   ├── datasets/{{capability}}.jsonl   # golden eval set (det fixtures)
│   ├── run_evals.py                # scored run; thresholds fail the build (G-A2 gates)
│   └── rubrics/{{capability}}.yaml # pass thresholds per capability
└── frontend/                       # optional product UI — Next, generated FROM backend/openapi.json
    └── ...                         # (same generation path as A4 §03.4 frontend tier)
```

**The sandbox scaffold is deterministic; only the inference is not.** `provider.py`,
`cache.py`, `ratelimit.py`, `circuit.py`, `guardrails.py`, and the **versioned prompt
templates** are all Zone Z1 RIG-owned template code, byte-reproducible. The probabilistic
surface is exactly two things: (1) the model's response at runtime (fail-closed, cached),
and (2) the narrow generation-time slots below. [Source: 02-det-prob-boundary.md §1, Z3;
decisions-log.md D4.] **AUTO.**

### §03.2.2 — AI-filled slots (Zone Z2 — generation time)

**AUTO.** A2 = A1's slots (`A1-S1..S4`) **plus** a deliberately tiny generation-time
surface. **The product's runtime intelligence is Z3, not a Z2 slot** — the slots here only
wire orchestration and ranking.

| Slot ID | Location | Signature | Contract |
|---|---|---|---|
| `A2-S1` | `services/ai_service.py::orchestrate` | `def orchestrate(self, req: AIRequest) -> AIPlan` | pure planning over a fixed capability enum; no model call in the slot itself (it returns a plan the det runtime executes); deterministic for equal input |
| `A2-S2` (RAG) | `ai/retriever.py::rerank` | `def rerank(self, hits: list[Chunk], query: str) -> list[Chunk]` | permutation of input (no chunk invented/dropped); stable for equal scores |

**The runtime model call is NOT a slot.** It is a Z3 product feature behind the §03.2.1
sandbox. Slots fill at generation and then never call a model; the *artifact* calls the
model at runtime, fail-closed. This is the precise line D4 draws. **AUTO.**

### §03.2.3 — OSS patterns COPIED in (with license)

**DRAFT** — the AI-product OSS landscape was **not graded in Round-1** (the old backlog had
no AI archetype). The patterns below are the right *shape*; their specific source repos +
license clearance are a **Round-2 research item (F7)**. We copy *patterns* into RIG-owned
templates per D5 — no framework coupling, no paid-platform dependency (consistent with the
D5 exclusion of Wasp/Encore-style coupling).

| Pattern to copy | Candidate source (UNVERIFIED — F7) | License (to confirm) | What we'd take | What we DON'T take |
|---|---|---|---|---|
| Cache-fronted, fail-closed LLM gateway | RIG-owned (D4 sub-architecture) | RIG | The cache+breaker+ratelimit shape as templates | any hosted-gateway lock-in |
| RAG retrieval wiring (vector store adapter) | pgvector + a thin retriever (Postgres-native, reuses A1's DB) | pgvector = **PostgreSQL License (permissive)** — confirm | The retriever-over-pgvector pattern | a separate paid vector DB |
| Eval harness shape | RIG-owned, scored-rubric pattern | RIG | The scored-eval-fails-build pattern | benchmark-leaderboard coupling |
| Prompt versioning | RIG-owned versioned `.prompt.md` files | RIG | Versioned, byte-stable prompt templates (Z1) | prompt-as-AI-slot (prompts are template, not slot) |

> **FLAG (F7) — A2 OSS/grade gap.** Because Round-1 graded no AI archetype, A2's spine is
> the **least research-backed** of the four. Its skeleton and sandbox are solid (they are
> RIG-owned per D4), but the **specific OSS retrieval/agent libraries + their licenses are
> UNVERIFIED**. A2 must not "count as deep" until a Round-2 lane grades it the way FORK-1
> graded A1/A3/A4. **Do not invent benchmark numbers for A2.** **FLAG.**

### §03.2.4 — Reference architecture

**AUTO (doc).**

```
   product UI ─► /ai/{capability} (det wiring)
                      │
                      ▼
        guardrails.py (det: PII + injection filters, fail-closed)
                      │
                      ▼
        ratelimit.py (det) ─► cache.py (hit? ─► return cached, NO model call)
                      │ miss
                      ▼
        circuit.py (open? ─► FAIL-CLOSED: typed "unavailable", never a hallucinated answer)
                      │ closed
                      ▼
        retriever.py (RAG: pgvector query, det) ─► A2-S2 rerank
                      │
                      ▼
        provider.py ─► [ the ONE probabilistic hop: pinned LLM call ] ─► guardrails (output) ─► response (cached)
```

**The whole point of A2's ref-arch is that the probabilistic hop is boxed:** every layer
around the single model call is deterministic, rate-limited, and fail-closed, and the
model **never** touches the generator, the control plane, or the verification path (D4).
This is the structural difference between "an AI product" and "a vibe-coded app that calls
an LLM." **AUTO.**

### §03.2.5 — Per-archetype proof suite

**AUTO** unless tagged. = A1's G1–G10 (the substrate underneath A2 still must pass the full
substrate bar) **plus** AI-specific gates. Note A2 has an **eval gate** where A1 has only a
load gate.

| Gate | Proves | Pass condition | Tier |
|---|---|---|---|
| **A2-G11 eval-threshold gate** | The AI product is good enough to ship | `evals/run_evals.py` scores each capability ≥ its rubric threshold; **fails the build** below threshold (the A2 analog of the k6 load gate) | n/a (gate) |
| **A2-G12 fail-closed proof** | A broken/slow model never yields a wrong answer | inject provider-down + provider-timeout → endpoint returns typed "unavailable", **never** a fabricated response | n/a (gate) |
| **A2-G13 cache replay** | Runtime AI is replayable for the same input | same `(prompt, model, params)` → cache hit, byte-identical response on replay (D3 Tier-2 applied at runtime) | 2 |
| **A2-G14 guardrail gate** | Injection / PII filtered | known prompt-injection + PII fixtures are blocked by `guardrails.py` (deterministic check, mutation-tested) | 1 |
| **A2-G15 Z3 containment** | Runtime AI never leaks into Z0/Z1/Z2 | static scan: no model-client import reachable from generator/control/verify modules (reuses 02-det-prob-boundary §7.1 scan) | 1 |

**DRAFT — eval thresholds.** The actual rubric numbers per capability are **not invented
here**; they are set per-product at spec time and frozen as golden. **No accuracy figure
is asserted in this spec** (F7). **DRAFT.**

### §03.2.6 — A2-as-capability (the Z3 flag for A1/A3/A4)

**AUTO.** Per D7, the entire §03.2.1 sandbox + §03.2.5 AI gates are **reusable as a
capability flag** (`capabilities.runtime_ai = true`) on A1, A3, or A4 — e.g. an A4 SaaS with
an AI assistant feature, or an A3 automation that uses an LLM to classify inbound events.
When the flag is on, that archetype gains the `app/ai/` layer and gates **A2-G11..G15**.
The flag does **not** change the host archetype's identity; it adds the boxed Z3 surface.
[Source: 03-archetypes-MODEL.md "AI-native is both an archetype AND a capability";
decisions-log.md D4.] **AUTO.**

---

## §03.3 — A3: Automation webapp (workflow / integration / scheduler / dashboard)

> A3 is the **automation** archetype: workflow apps, integration/connector apps, schedulers,
> and internal dashboards / admin tools. It is **A1 + a job/queue/worker tier + a connector
> framework + a control UI**. The control UI reuses the old file's **Refine admin** pattern
> as ONE of A3's UI modes (the CRUD/dashboard mode); the new material is the
> **jobs/queue/connector/scheduler** tier that makes it "automation" rather than just
> "admin." Build **after A4**, build-order P4. [Source: 03-archetypes-MODEL.md A3;
> 01-Q-R-round1.md §FORK-1 Refine grade MED.] **AUTO** unless tagged.

### §03.3.1 — Deterministic skeleton (delta over A1)

**AUTO.** A3 inherits the A1 backend and adds the automation tier + a config-driven control UI.

```
{{app_slug}}/
├── backend/                        # = A1 skeleton (§03.1.1)
│   └── app/
│       ├── jobs/                   # automation tier (DETERMINISTIC wiring)
│       │   ├── queue.py            # task queue adapter (det) — broker pinned (see OSS table)
│       │   ├── worker.py           # worker entrypoint; idempotent task dispatch (det)
│       │   ├── schedule.py         # cron/interval schedule registry (det; declared, not AI)
│       │   └── tasks/
│       │       └── {{task}}.py     # ← AI SLOT: the task body only (A3-S1), ≤50 LOC, idempotent
│       └── connectors/             # integration framework (DETERMINISTIC)
│           ├── base.py             # Connector protocol: auth + typed I/O; secrets via reference (KPI item 9)
│           └── {{connector}}.py    # one connector per integration (config-driven)
└── admin/                          # control UI — Refine, config-driven (the "dashboard/CRUD" mode)
    ├── package.json
    ├── src/
    │   ├── App.tsx                 # <Refine dataProvider={...} resources={[...]} />
    │   ├── providers/
    │   │   └── dataProvider.ts     # points at A1 /api; GENERATED from openapi.json (det)
    │   ├── resources/              # one config object per entity (DETERMINISTIC from spec entities)
    │   │   └── {{entity}}.tsx      # list/create/edit/show — config + field map, not bespoke logic
    │   ├── views/
    │   │   └── jobs.tsx            # run-status dashboard over jobs/ (det, reads A1 /api)
    │   └── access/                 # accessControlProvider — maps to A1 authz (det)
    └── ...
```

The `resources/` configs **and** the `schedule.py` registry are **derived deterministically**
from the same entity/task list that drives A1's `models/`. One source of truth → A1 models,
A1 routers, A3 resource configs, *and* A3 schedules. Admin CRUD is the most schematic surface
of the four, so A3's control-UI determinism story is the cleanest. **AUTO.**

### §03.3.2 — AI-filled slots (Zone Z2)

**AUTO.** A3 = A1 slots **plus** a small automation surface. A3 has **few** slots — that is a
feature.

| Slot ID | Location | Signature | Contract |
|---|---|---|---|
| `A3-S1` | `jobs/tasks/{{task}}.py::run` | `def run(self, ctx: TaskContext) -> TaskResult` | **idempotent** (re-run with same ctx → same effect); only typed connector/client calls; no raw DB; returns a typed result |
| `A3-S2` | `admin/src/resources/{{entity}}.tsx::columnsHint` | field-display heuristics (label, format, list-view cols) | pure config object; references only real schema fields; total over entity fields |
| `A3-S3` (opt) | `admin/src/resources/{{entity}}.tsx::customAction` | a single bespoke admin action body, ≤50 LOC | calls only typed client methods; no direct DB; reversible or confirmed |

If the spec is plain CRUD + scheduled jobs, A3 ships with **minimal** AI (idempotent task
bodies + field hints) — a near-pure expression of "deterministic where correctness must be
guaranteed." If the automation needs an LLM (e.g. classify inbound email), that is the **Z3
capability flag** (§03.2.6), not a Z2 slot. **AUTO.**

### §03.3.3 — OSS patterns COPIED in (with license)

**AUTO** unless tagged.

| Pattern | From | License | Take / Don't |
|---|---|---|---|
| Headless admin framework, data-provider contract | `refinedev/refine` | **MIT** [Source: 01-Q-R-round1.md §FORK-1, MED] | Used **as a configured dependency** (its own carve-out from D5 — see FLAG F3) + the resource-config *pattern* templated by RIG | n/a |
| REST/OpenAPI data provider | Refine REST data-provider | MIT | The provider wired to A1's `/api` from `openapi.json` | n/a |
| Admin component patterns | Refine + Ant/MUI adapter (pick ONE) | MIT | One UI kit, RIG-pinned | Mixing kits |
| Task queue / worker pattern | **DRAFT (F8):** a permissively-licensed Python queue — candidates `arq` (asyncio, **MIT**) or `dramatiq` (**LGPL** — confirm) over Redis | confirm per-pick | The queue+worker+idempotency *shape* as a RIG template | broker lock-in; any AGPL/paid queue |
| Connector/integration framework shape | RIG-owned `Connector` protocol | RIG | Typed-I/O + reference-secrets connector pattern | embedding a paid iPaaS SDK |

**FLAG (F3) — D5 tension on Refine (carried, narrowed to A3):** D5 says *copy patterns,
don't framework-couple*. A3's **control-UI mode** is the **one place** we deliberately
depend on a framework (Refine *is* the value; re-implementing a headless admin engine is
YAGNI-violating over-build). Round-1 framed it as *"refine (config, not gen)"*. **This is an
explicit, narrow exception to D5, bounded to A3's admin UI** — A1/A2/A4 do not couple to
Refine. Needs Mike's ack. **FLAG.**

**FLAG (F8) — queue/broker pick UNVERIFIED.** The automation tier's queue library + license
were not graded in Round-1 (old file had no automation archetype). `arq` (MIT) is the lean
default; the broker (Redis vs Postgres-as-queue) is a Round-2 item. **No throughput number
asserted.** **FLAG.**

### §03.3.4 — Reference architecture

**AUTO (doc).**

```
   Refine admin (config) ──dataProvider──► A1 /api (det) ──► A1 backend
                                                              │
   schedule.py (cron, det) ─► queue.py (det) ─► worker.py ─► tasks/{{task}}.run  (A3-S1, idempotent)
                                                              │
                                                  connectors/{{connector}} (typed I/O, ref-secrets)
                                                              │
                                                  external system (API / webhook / file drop)
```

The control UI is a thin, declarative, OpenAPI-driven shell over the A1 substrate; the
automation tier is deterministic scheduling + idempotent worker tasks. Access control in
Refine's `accessControlProvider` maps 1:1 to A1's authz so the UI can't offer an action the
backend would reject (defense in depth, not the only line). **AUTO.**

### §03.3.5 — Per-archetype proof suite

**AUTO.** = A1 G1–G10 **plus**:

| Gate | Proves | Pass condition |
|---|---|---|
| **A3-G11 resource-config determinism** | Admin config reproducible | `admin/src/resources/*` + `schedule.py` byte-match golden from the entity/task set |
| **A3-G12 dataProvider contract** | Admin↔backend contract holds | provider's expected shapes validate against `openapi.json` (contract test) |
| **A3-G13 access-control parity** | UI authz ⊆ backend authz | every Refine action gated maps to an A1 authz rule (no UI-only "security") |
| **A3-G14 task idempotency** | Re-running a job is safe | `A3-S1` property test: same `TaskContext` re-run → single effect (mutation-tested) |
| **A3-G15 connector secrets** | No raw integration secret in artifact | static scan: connector creds via reference/vault only [KPI-bar item 9] |

---

## §03.4 — A4: Full-stack web app / SaaS (auth + DB + billing + portal + public site)

> A4 = the broadest CRUD surface: **A1 backend** (auth, DB, multi-tenant, the Stripe
> service) **+ a Next.js app frontend generated from A1's OpenAPI seam** **+ a public
> marketing/content site** (the old §03.4 Astro/CMS material folds in here as the public
> surface). It is *not* a separate stack; it is A1 plus a billing module plus the app
> frontend plus an optional content site. Build **second** (after A1), build-order P4-first
> of the consumers. [Source: 03-archetypes-MODEL.md A4; decisions-log.md D1.] **AUTO** unless
> tagged.
>
> *(This merges the old §03.2 "A1 SaaS" content — re-lettered to A4 — with the old §03.4
> "A4 CMS/Astro" content as A4's public-site sub-module.)*

### §03.4.1 — Deterministic skeleton (delta over A1)

**AUTO.** A4 inherits the entire A1 backend skeleton and adds billing, the app frontend, and
an optional content site.

```
{{app_slug}}/
├── backend/                        # = the full A1 skeleton (§03.1.1), unchanged
│   └── app/
│       ├── tenancy.py              # schema-per-tenant isolation when owner=client (G-OWNER-1)
│       ├── routers/billing.py      # Stripe checkout / webhook / portal — DETERMINISTIC template (D1)
│       └── services/billing_service.py   # webhook event handlers (mostly det; thin AI slot A4-S1)
├── frontend/                       # Next.js App Router app, generated FROM backend/openapi.json
│   ├── package.json                # (current app_studio Jinja templates seed this — §03.0.1)
│   ├── lib/api/                    # GENERATED TS client from openapi.json (det, openapi-typescript)
│   ├── app/
│   │   ├── (auth)/login/page.tsx   # current route_builder _auth_page_tsx is the seed here
│   │   ├── (app)/dashboard/page.tsx
│   │   └── (app)/billing/page.tsx
│   ├── components/                 # current component_emitter Card/Form/Table/Modal seed these
│   └── middleware.ts               # auth gate (det)
└── site/                           # OPTIONAL public marketing/content surface (old §03.4 Astro folds here)
    ├── astro.config.mjs            # static or hybrid output (det, mode-driven)
    ├── src/
    │   ├── content/config.ts       # zod content schemas = the content det boundary
    │   ├── pages/                  # routes from content (det)
    │   ├── layouts/
    │   └── components/             # marketing sections — AI slots for copy/section bodies (A4-S3)
    ├── public/
    └── (Decap admin/config.yml)    # static-mode git-based CMS, no backend; OR Payload (dynamic) reuses A1 spine
```

`frontend/lib/api/` is generated from the A1 OpenAPI seam (det). The optional `site/` uses
**Astro content collections + zod schemas** as a *second* deterministic boundary (the analog
of the OpenAPI seam for content): content shape is typed and validated at build; the build is
byte-reproducible. [Source: old §03.4; 01-Q-R-round1.md §FORK-1 Astro grade MED.] **AUTO.**

### §03.4.2 — AI-filled slots (Zone Z2)

**AUTO.** A4 = A1's slots (`A1-S1..S4`) **plus**:

| Slot ID | Location | Signature | Contract |
|---|---|---|---|
| `A4-S1` | `services/billing_service.py::on_subscription_event` | `def on_subscription_event(self, event: StripeEvent) -> TenantState` | idempotent (replayed webhook → same state); only known event types; never grants entitlement on `payment_failed` |
| `A4-S2` | frontend `components/{{Domain}}Card.tsx` body | presentational props → JSX | pure render; props typed from generated client; no fetch in component |
| `A4-S3` (site) | `site/src/components/{{Section}}.astro` body / `content/{{collection}}/*.md` | section props → markup; or seed content entries | valid Astro/HTML; props typed from content schema; **must validate against `content/config.ts` zod or the Astro build FAILS** (det gate catches bad AI); XSS-safe template |

**Billing is deterministic by decision (D1):** checkout session creation, webhook signature
verification, and the customer-portal redirect are **template code** (Zone Z1), not AI slots
— RIG owns the Stripe payment path end-to-end. The *only* AI in billing is `A4-S1`'s
event→state mapping, property-tested for idempotency. [Source: decisions-log.md D1 — "Own
Stripe as a deterministic MIT template".] **AUTO.**

**The content schema is the marketing AI's guardrail:** `A4-S3` AI output that doesn't
satisfy `site/src/content/config.ts` zod **fails the Astro build** — a deterministic gate
catching a probabilistic slot. FORK-2's principle, made concrete in the content layer.
**AUTO.**

### §03.4.3 — OSS patterns COPIED in (with license)

**AUTO.**

| Pattern | From | License | Take / Don't |
|---|---|---|---|
| SaaS layout, tenancy idioms, app structure | `ixartz/SaaS-Boilerplate` | **MIT** (but **billing is PAID** upstream) [Source: 01-Q-R-round1.md §FORK-1, MED] | Take: structure, multi-tenant shape. **Don't take: their billing** (paywalled) — replaced by D1 own-Stripe template. |
| Stripe checkout + webhook + portal | Stripe official sample (`stripe-samples`) | **MIT** | The three-endpoint pattern, as a RIG template | Any paid spine billing |
| Generated TS API client | `openapi-typescript` / `openapi-fetch` | **MIT** | Codegen of the client from `openapi.json` | n/a |
| App component patterns | **current `app_studio/templates/component.tsx.j2`** (RIG-owned already) | RIG-owned | Card/Form/Table/Modal — already built | n/a |
| Static site + content collections | `withastro/astro` | **MIT** [Source: 01-Q-R-round1.md §FORK-1, MED] | Content-collection + zod-schema pattern | n/a |
| Git-based CMS (static mode) | `decaporg/decap-cms` (Netlify CMS successor) | **MIT** | `admin/config.yml` pattern | Hosted backends |
| Headless CMS (dynamic mode) | `payloadcms/payload` | **MIT** [Source: 01-Q-R-round1.md §FORK-1] | Collection-config pattern, as a configured backend reusing A1's deploy/migration spine | Coupling the marketing site to it unless dynamic content is needed |

**License hard-excludes carried:** **Directus excluded** (MSCL "Competing Uses") — Payload
(MIT) is the dynamic-CMS choice. The ixartz one-way-door "A1/A4 billing slot paywalled" is
**closed** by D1 (own Stripe as MIT template). [Source: 01-Q-R-round1.md §FORK-1.] **AUTO.**

### §03.4.4 — Reference architecture

**AUTO (doc).** A1 ref-arch (§03.1.4) **+**:
- `Next.js app frontend ──fetch──► A1 routers`, where the API client is **generated from**
  `openapi.json`.
- Stripe sidecar: `frontend ─► /billing/checkout (det) ─► Stripe ─webhook─► /billing/webhook
  (det, sig-verified) ─► A4-S1 (AI) ─► tenancy.py state`. Multi-tenant isolation =
  schema-per-tenant in `tenancy.py` when `owner=client` [G-OWNER-1].
- Optional public site, two modes:
  - **static:** `Astro (content + zod) ──build──► static files ──► CDN/Fly static`; Decap
    edits markdown in-repo; no runtime backend; safest reproducibility story.
  - **dynamic:** `Astro ──fetch──► Payload content API ──► DB`; Payload reuses A1's deploy +
    migration + proof spine, so it inherits G4/G5/G6.

**AUTO** for the app + static path; **DRAFT (F4)** for the static-vs-dynamic mode-selection
rule (default static; dynamic only when the spec implies a content API / editorial workflow).

### §03.4.5 — Per-archetype proof suite

**AUTO.** = A1's G1–G10 **plus**:

| Gate | Proves | Pass condition |
|---|---|---|
| **A4-G11 frontend byte-determinism** | Generated client + components reproducible | `frontend/lib/api/` byte-matches golden from the same `openapi.json` |
| **A4-G12 webhook idempotency** | Billing can't double-charge / double-grant | replay same Stripe event N× → single state change (`A4-S1` property test) |
| **A4-G13 secrets contract** | No raw secret in artifact | static scan: no Stripe key / webhook secret literal; all via reference [KPI-bar item 9] |
| **A4-G14 content-schema validation** | AI marketing content is well-formed | every `site/**/*.md` validates against `config.ts` zod; build fails otherwise |
| **A4-G15 static build determinism** | Static output reproducible | Astro `dist/` byte-matches golden for the example spec (Tier 1) |
| **A4-G16 link/asset integrity** | No dead links / missing assets | internal-link + asset check passes |
| **A4-G17 (dynamic) Payload boot** | Dynamic CMS boots + migrates | A1 G4 ephemeral-env gate applied to the Payload backend |
| **A4-Lighthouse (web rule)** | Marketing perf | meets Core Web Vitals targets (LCP<2.5s, CLS<0.1) per web/performance rule |

> Multi-tenant isolation for `owner=client` A4 is proven by **G-OWNER-1** (§03.0.3), which
> extends A1's G7 IDOR to the tenant axis.

---

## §03.5 — Cross-archetype invariants (true for all four)

**AUTO** unless tagged. These are not per-archetype; they bind the whole studio.

1. **One pipeline, four packs.** The studio dispatches to a pack; it does not branch into
   four codebases. Adding a 5th archetype = adding a pack, not a pipeline. (Mobile folds into
   A4 as a React-Native frontend variant — **not** a 5th archetype. [Source: 01-Q-R-round1.md
   §FORK-1.])
2. **Owner is a flag, not a pack.** `owner=client` adds white-label theming + multi-tenancy +
   isolation **as deterministic config** on the *same* pack (§03.0.2). **4 archetypes, not
   8** (D7).
3. **The deterministic boundary is always a schema:** A1/A2/A3 + A4's app tier = OpenAPI;
   A4's content site = Astro content zod schema; A2's product surface = the boxed Z3 sandbox.
   AI never crosses a schema boundary unchecked.
4. **Compile-time AI (Z2) is ≤~50 LOC, typed, contracted, cached, property-tested,
   mutation-tested.** A slot that can't be property-tested isn't a slot — it's a template hole
   that needs a deterministic answer. **AUTO.**
5. **Runtime AI (Z3) is opt-in, sandboxed, cache-fronted, rate-limited, fail-closed, with its
   own SLO — and is A2's first-class spine or a capability flag for A1/A3/A4 (§03.2.6).** It
   **never** enters the generator/control/verification path. [Source: decisions-log.md D4;
   02-det-prob-boundary.md §1 Z3.] **AUTO.**
6. **"done" = hard AND, hash-bound into the ProofPacket.** No gate is advisory. The ProofPacket
   binds every ✓ to a real exit code and every displayed artifact to its on-disk hash.
   [Source: 01-Q-R-round1.md §KPI bar item 12; 04-proof-kpi-gates.md.]
7. **AI-free patch lane.** CVE bumps and dependency upgrades re-render templates; they **never**
   re-roll the LLM (slot cache is reused). [KPI-bar item 11.] **AUTO.**
8. **V1 = spectator + deterministic replay** (carried decision). No archetype exposes free-form
   steering in V1; steering is Phase-2, gated on "does the steered run still produce a frozen,
   replayable spec?" [Source: decisions-log.md carried-forward.] **AUTO.**

---

## §03.6 — Open FLAGs for the Quality gate (Step S→Q)

These do not block writing the spec; they block treating it as settled. Each needs Mike's
call or a Round-2 research item before the relevant pack "counts."

| # | FLAG | Where | Why it's open | Lean |
|---|---|---|---|---|
| **F0** ✅ RESOLVED | ~~Sibling specs (02/05/07) still use pre-D7 letters~~ — **CLOSED by the Tier-0 re-letter pass (MASTER-SPEC MF-1).** | §03.−1 | 01/04/05/07 are now re-lettered to the D7 four + `owner` flag; 05 freezes the `Archetype` enum (default `A1_BACKEND`); 07 adds the net-new **A2 AI-product** phase (P4c). The "carry over unchanged" claim is retracted — the AI-product archetype is structurally net-new. | Done. Dead FORK-1 set purged from all bodies; surviving mentions are purge-directive notices only. |
| **F1** | Vite-SPA (existing prototype) vs **Next.js** (App Router) as the A4/A3 frontend standard | §03.0.1, §03.4 | The proven code is Vite+React-Router; archetypes assume Next. Keeping both doubles the frontend template surface. | Standardize Next for new packs; keep the Vite prototype as a "lightweight SPA" sub-mode rather than throw it away. Mike's call. |
| **F2** | testcontainers (privileged Docker) vs docker-compose pg for the ephemeral-env gate (G4) | §03.1.5 | Round-1 flags both privileged-Docker and Testcontainers-Cloud frictions. | compose pg default; testcontainers optional. |
| **F3** | A3 control-UI deliberately couples to Refine (narrow D5 exception) | §03.3.3 | A3's admin value *is* the framework; re-implementing it violates YAGNI. Breaks "copy patterns, don't couple" for exactly one archetype's UI. | Allow the exception, documented + bounded to A3's admin UI. |
| **F4** | A4 static-vs-dynamic public-site mode-selection rule | §03.4.1/.4 | The rule that decides Decap-static vs Payload-dynamic from the spec is unspecified. | Static by default; dynamic only when spec implies a content API / editorial workflow. |
| **F5** | Z3 runtime-AI SLO specifics (latency/cost/error budgets) | §03.2 | D4/Z3 sandbox is specced; per-capability SLO numbers are not — and must not be invented. | Set per-product at spec time; freeze as the A2-G11 rubric. |
| **F6** | Slot completion-cache `key` schema + on-disk format | §03.1.2 | Tier-2 reproducibility (D3) depends on it; thesis exists, format unbuilt. | Spec in §05 Contracts. |
| **F7** | **A2 (AI product) is the least research-backed** archetype — no FORK-1 grade, OSS/licenses UNVERIFIED | §03.2.3, §03.2.5 | Round-1 graded no AI archetype (old backlog had none); A2's retrieval/agent libs + licenses + eval thresholds are ungraded. **No A2 number is invented in this spec.** | Round-2 lane must grade A2 the way FORK-1 graded A1/A3/A4 before A2 "counts as deep." |
| **F8** | A3 automation queue/broker library + license (`arq`/`dramatiq`/Redis vs PG-queue) | §03.3.3 | Automation tier was ungraded in Round-1. | `arq` (MIT) lean default; broker is a Round-2 pick. No throughput number asserted. |

---

*Spec §03 · IQRSQPI Step S · re-authored 2026-06-04 against D7 canonical model
([03-archetypes-MODEL.md](./03-archetypes-MODEL.md)). Canonical letters: **A1** API/service
backend (builds first) · **A2** AI product · **A3** automation webapp · **A4** full-stack
SaaS · owner = orthogonal flag. Old skeleton/OSS/proof detail preserved and re-mapped; the
AI-product archetype (A2) is net-new and ungraded (F7). Tags AUTO/DRAFT/FLAG per line;
sources cited to 01-Q-R-round1.md + decisions-log.md + sibling spec sections; no number
invented; Round-1 fabrications excluded. Next: Step Q (re-question this spec) — F0–F8 seed
the residual-question list; F7 (A2 grade gap) is the priority Round-2 lane.*
