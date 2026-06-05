# 02-Spec · §05 — Contracts & Spec Schema

Run under [../../process/IQRSQPI-ENGINEERING.md](../../process/IQRSQPI-ENGINEERING.md)
for [../../process/INTENT.md](../../process/INTENT.md). This is the **data model the
pipeline carries** — the typed objects that flow from "product intent" to "deployed
app" and the contracts that gate every transition. **P1 implements exactly this.**

**Section status:** SPEC (Step S). Lines tagged `AUTO` (settled, buildable as written),
`DRAFT` (load-bearing, eyeball before P1 freeze), `FLAG` (needs Mike / a Round-2 answer
before it can be implemented).

> **Canonical archetype source:** [03-archetypes-MODEL.md](./03-archetypes-MODEL.md)
> (decisions-log **D7**). The `Archetype` enum and the `owner` flag in this file are the
> frozen, in-schema realization of that model. **The dead FORK-1 set (A1 SaaS / A2
> backend / A3 Refine-admin / A4 Astro-CMS) is purged** — it was authored against the
> WRONG backlog (fitness/IG/intelligence/automotive) and is superseded by D7.
>
> **Canonical event source:** [EVENT-SCHEMA.md](./EVENT-SCHEMA.md) (MASTER-SPEC **MF-2**).
> §8 below no longer defines the event vocabulary — it **references** EVENT-SCHEMA.md and
> states only the P1-frozen pointer. This resolves the event-collision the master spec
> flagged (`05` flat snake-case vs `06` dotted `node.*` vs `07` PascalCase).

## 0. Scope & locked context (do not relitigate)

This section is bound by the locked decisions ([../decisions-log.md](../decisions-log.md)):

- **D2** — Python/FastAPI backend + TS/Next frontend, **bridged by OpenAPI**. The
  schema is the deterministic boundary; the FastAPI app *emits* OpenAPI, a generated
  TS client *consumes* it. The contracts here describe the **backend-authoritative**
  data model; the frontend is a projection of it.
- **D5** — **COPY OSS patterns into RIG-owned deterministic templates** (Jinja/AST).
  Therefore every schema object below is **RIG-owned** (a frozen dataclass in
  `app_studio/`), never a re-export of `fastapi`/`sqlmodel` types. We model
  what we *render from*, not what the framework happens to expose.
- **D3** — **Tiered reproducibility.** The schema must serialize so that the
  frontend + backend-template byte-shape is **identical across runs**, while
  AI-authored slots carry a separate cache key. This drives the canonicalization
  rules in §9.
- **D4 / FORK-2** — **Compile-time AI.** No schema object carries a runtime model
  handle. AI provenance is *metadata about how a slot was filled*, recorded at
  generation time; the artifact runs with zero model calls. The **one carved exception**
  (D4) is a Z3 runtime-AI *product feature* — first-class in the **A2 AI-product
  archetype** and an opt-in capability flag on A1/A3/A4 (§2 `runtime_ai`), always
  sandboxed / cache-fronted / fail-closed, never in the generator path.
- **D7** — **Archetype model = app-type × owner.** Four app-type archetypes
  (A1 API/service backend, A2 AI product, A3 automation webapp, A4 full-stack SaaS) ×
  an orthogonal `owner: {RIG-internal, client}` flag. "Build for a client" is a config
  switch (white-label / multi-tenant), not a separate archetype. This is the routing key
  for every branch — it is realized as the `Archetype` enum (§2) + the `owner` field on
  `AppSpec` (§2).
- **V1 = spectator + deterministic replay.** No steering fields in V1 schemas. The
  event/replay contract (§8) is append-only and replayable; steering is Phase-2.

### What exists today (the floor we extend)

| Object | File | State |
|---|---|---|
| `AppSpec`, `PageSpec` | `app_studio/agents/spec_parser.py` | non-frozen dataclasses, **frontend-only** (no backend/data model) |
| `ToolCall` + `REGISTRY` | `app_studio/contracts/tool_registry.py` | Pydantic, `frozen=True`, `extra="forbid"`, 5 tools |
| `done_contract` v1 | `app_studio/contracts/done_contract.example.yaml` | YAML, `schema_version 1.0.0`, frontend-only acceptance |
| `run_envelope`, `gev_loop` | `app_studio/{runtime,contracts}/*.yaml` | YAML, runtime tracking + GEV roles |
| `tool_allowlist` v1.0.0 | `app_studio/tool_allowlist.yaml` | YAML, npm/vite/file/proof tools |
| `artifact_tree_sha256`, `canonical_stamp` | `app_studio/determinism.py` | the Tier-1 determinism proof |
| `StudioOutput` envelope | `app_studio/base.py` | `output_hash`, status envelope |

**The gap this section closes:** today the pipeline carries a *frontend-only* spec
with three boolean integration flags (`has_auth`/`has_stripe`/`has_supabase`). To build
**A1 (FastAPI backend, BUILD FIRST — the substrate every other archetype sits on)** we
need a **backend data model** the generator can render migrations, endpoints, and a
typed client from — without ever guessing.

---

## 1. The object graph (what flows through the pipeline)

```
AppSpec  (root, frozen)
├── archetype: Archetype                 # A1_BACKEND | A2_AI_PRODUCT | A3_AUTOMATION | A4_SAAS  (D7 — drives every branch)
├── owner: Owner                         # RIG-internal | client  (D7 orthogonal flag — NEW)
├── stack: StackManifest                 # pinned versions, the reproducibility anchor (NEW)
├── pages:        list[PageSpec]         # frontend surface (EXISTS, extended)
├── components:   list[str]              # PascalCase types (EXISTS)
├── backend:      BackendSpec | None     # NEW — required for A1/A2/A3/A4 (A1 is the spine; None only for a pure static frontend)
│   ├── models:    list[ModelSpec]       #   the data model (tables/entities)
│   │   └── fields: list[FieldSpec]      #     typed columns w/ constraints
│   ├── endpoints: list[EndpointSpec]    #   the API surface (OpenAPI-bound)
│   └── auth:      AuthSpec | None        #   authn/z policy (structural, D-FORK2)
├── runtime_ai:   RuntimeAISpec | None   # NEW — Z3 runtime-AI feature (D4); the PRODUCT for A2, an opt-in flag for A1/A3/A4
├── integrations: list[IntegrationSpec]  # EXISTS as list[str] → upgraded to typed
├── ai_slots:     list[AISlotSpec]       # NEW — declared COMPILE-TIME AI holes (D4 / Z2)
└── meta:         SpecMeta               # NEW — spec_hash, canonical_stamp, source text
```

Every node is a **frozen dataclass** (`@dataclass(frozen=True)`). Frozen because:
(a) the immutability rule in `coding-style.md`; (b) D3 needs a stable hash of the spec,
and a mutable spec can be hashed at one value and rendered from another. `AUTO`.

The card (§7) and `done_contract` v2 (§6) are **derived from** this graph, not parallel
to it: a card is "the unit of work that builds one slice of an `AppSpec`," and the
`done_contract` is "the acceptance gate computed from the `AppSpec` + `Archetype` +
`owner`." `AUTO`.

> **Two distinct AI surfaces, do not conflate:** `ai_slots` (§5, **Z2**) are
> *compile-time* holes the generator fills, caches, and property-tests — the artifact
> still runs with zero model calls. `runtime_ai` (§4a, **Z3**) is a *runtime* product
> feature that calls a model when the shipped app runs — sandboxed, cache-fronted,
> fail-closed (D4). A2's whole point is `runtime_ai`; A1/A3/A4 may switch it on as an
> opt-in capability. Neither ever touches the generator's Z0 control/verify path (§02 §1).

---

## 2. `AppSpec` extension — the root object (archetype + owner)

**File:** `app_studio/agents/spec_parser.py` (extend in place; keep `parse()` backward
compatible — see §11 migration).

```python
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional


class Archetype(str, Enum):           # D7 CANONICAL — str-Enum so it serializes as its value
    A1_BACKEND    = "a1_backend"      # API / service backend — the FastAPI spine. BUILD FIRST; A2/A3/A4 sit on it.
    A2_AI_PRODUCT = "a2_ai_product"   # AI-native product (chat / RAG / agent / "intelligence"). Owns a Z3 runtime-AI layer.
    A3_AUTOMATION = "a3_automation"   # Automation webapp — workflow / integration / scheduler / dashboard.
    A4_SAAS       = "a4_saas"         # Full-stack web app / SaaS — auth + DB + billing + portal CRUD.


class Owner(str, Enum):               # D7 ORTHOGONAL FLAG — NOT a separate archetype
    RIG_INTERNAL = "rig_internal"     # RIG builds the product for itself.
    CLIENT       = "client"           # RIG builds it for a company that uses RIG products:
                                      # adds white-label theming + multi-tenancy + per-tenant isolation.


@dataclass(frozen=True)
class AppSpec:
    # --- existing fields (unchanged ordering for back-compat) ---------------
    name: str
    name_slug: str
    description: str
    pages: tuple["PageSpec", ...] = ()          # tuple, not list (frozen ⇒ hashable)
    components: tuple[str, ...] = ()
    integrations: tuple["IntegrationSpec", ...] = ()   # UPGRADED from tuple[str]
    theme: str = "minimal"
    has_auth: bool = False                       # KEPT as derived convenience flags
    has_stripe: bool = False
    has_supabase: bool = False
    spec_hash: str = ""
    # --- NEW fields (all default-valued ⇒ additive, see §11) ----------------
    archetype: Archetype = Archetype.A1_BACKEND  # D7: default to the build-first substrate
    owner: Owner = Owner.RIG_INTERNAL            # D7: orthogonal owner flag (NEW)
    stack: Optional["StackManifest"] = None
    backend: Optional["BackendSpec"] = None
    runtime_ai: Optional["RuntimeAISpec"] = None # D4/Z3 — the product for A2; an opt-in flag for A1/A3/A4
    ai_slots: tuple["AISlotSpec", ...] = ()      # Z2 compile-time holes
    meta: Optional["SpecMeta"] = None
    schema_version: str = "2.0.0"                # bumped from implicit 1.x

    def to_dict(self) -> dict:                   # see §9 for the canonical form
        ...
```

- **Why `tuple` not `list`:** frozen dataclasses with `list` fields are still mutable
  through the field and are not hashable. Tuples make `AppSpec` truly immutable and let
  us put it in a set / dict key for the replay cache. `parse()` builds lists internally
  and freezes to tuples at the boundary. `AUTO`.
- **`has_auth`/`has_stripe`/`has_supabase` stay** as *derived* booleans so existing
  templates (`package.json.j2` reads `has_auth`) keep rendering unchanged. They are
  computed from `integrations`/`backend.auth`, never set independently. `AUTO`.
- **`archetype` default = `A1_BACKEND`** is the D7-correct default: A1 is the load-bearing
  substrate every other archetype sits on, and it is built and hardened first. The parser
  sets it explicitly once archetype detection lands. `DRAFT` — default-archetype is a
  back-compat crutch; once `detect_archetype()` exists the default should arguably be
  "ambiguous → require explicit." Flag to revisit at P2.
- **`owner` default = `RIG_INTERNAL`.** Per D7, owner is orthogonal to archetype: the
  same skeleton builds RIG-internal or client apps; `client` adds white-label theming,
  multi-tenancy, and per-tenant isolation (it pairs with `AuthSpec.multi_tenant` +
  `ModelSpec.is_tenant_scoped`, §3). This is the schema field MODEL's "build-for-a-client
  is a switch, not a rebuild" demands — without it the owner axis exists in no contract.
  `AUTO`.
- **`runtime_ai` is the A2 product surface** (and the D4 opt-in flag for A1/A3/A4). It is
  `None` for any app with no runtime-AI feature, and **MUST be non-`None` for `A2_AI_PRODUCT`**
  (validator, §4a) — an "AI product" with no runtime-AI layer is a contradiction. `AUTO`.

### `PageSpec` extension

```python
@dataclass(frozen=True)
class PageSpec:
    name: str
    title: str
    component_name: str
    route_path: str
    description: str = ""
    # NEW — links a page to the data it renders (A3/A4 list/detail/CRUD needs this):
    backing_model: Optional[str] = None    # ModelSpec.name this page is a view of
    page_kind: str = "static"              # static | list | detail | form | dashboard
```

`backing_model` is what lets the route_builder wire an A3 automation dashboard or an A4
SaaS CRUD page to its table deterministically (no AI guess about "which table does the
Users page show"). `AUTO`.

---

## 3. `BackendSpec` — the data model the generator renders from

**File:** new `app_studio/agents/backend_spec.py` (the dataclasses) — keeps
`spec_parser.py` under the 800-line cap and isolates the backend model.

```python
@dataclass(frozen=True)
class BackendSpec:
    models:    tuple["ModelSpec", ...] = ()
    endpoints: tuple["EndpointSpec", ...] = ()
    auth:      Optional["AuthSpec"] = None
    database:  str = "postgres"          # postgres | sqlite  (A1 spine default postgres)
    orm:       str = "sqlmodel"          # sqlmodel  (RIG-owned template target, D5)
    api_style: str = "rest"              # rest  (V1) | graphql (out of scope V1)
```

- **`orm = "sqlmodel"`:** D2 pins Python/FastAPI; SQLModel is the FastAPI-native,
  OpenAPI-emitting ORM and the natural copy-target for D5. The schema is ORM-agnostic, so
  this is a *rendering* choice, not a contract change. `DRAFT` — confirm SQLModel
  (vs raw SQLAlchemy 2.0 + Pydantic) at P2.
- **`database` default postgres** because the KPI bar (Round-1) requires safe
  migrations (expand→backfill→contract) and a real ephemeral-env gate — SQLite can't
  prove the migration path. SQLite stays allowed for local/throwaway A3 automation
  tools. `AUTO`.

### `ModelSpec`

```python
@dataclass(frozen=True)
class ModelSpec:
    name: str                     # PascalCase entity name, e.g. "User"
    table_name: str               # snake_case, e.g. "users"  (derived, overridable)
    fields: tuple["FieldSpec", ...] = ()
    description: str = ""
    is_tenant_scoped: bool = False   # owner=client multi-tenant: row-level tenant_id (per-tenant isolation)
    soft_delete: bool = False        # adds deleted_at instead of hard DELETE
    timestamps: bool = True          # created_at / updated_at auto-managed
```

`is_tenant_scoped` is **structural authz** (FORK-2) **and the owner=client realization**
(D7): when true, the generator emits a `tenant_id` column + a query-scoping dependency so
a generated endpoint *cannot* read across tenants. It is set automatically when
`AppSpec.owner == Owner.CLIENT` and `AuthSpec.multi_tenant` is true. The AI never writes
the tenant filter; the template does. `AUTO`.

### `FieldSpec`

```python
@dataclass(frozen=True)
class FieldSpec:
    name: str                     # snake_case column name
    type: "FieldType"             # see enum below
    nullable: bool = False
    unique: bool = False
    primary_key: bool = False
    default: Optional[str] = None      # rendered literal, NOT a Python value (det)
    foreign_key: Optional[str] = None  # "other_table.id"
    max_length: Optional[int] = None   # for string/text
    index: bool = False
    description: str = ""


class FieldType(str, Enum):
    STRING   = "string"      # VARCHAR(max_length or 255)
    TEXT     = "text"
    INTEGER  = "integer"
    BIGINT   = "bigint"
    FLOAT    = "float"
    DECIMAL  = "decimal"     # money — never float
    BOOLEAN  = "boolean"
    DATETIME = "datetime"    # tz-aware
    DATE     = "date"
    UUID     = "uuid"
    JSON     = "json"        # jsonb on postgres
    ENUM     = "enum"        # paired with enum_values
    EMAIL    = "email"       # string + validator
```

- **`default` is a rendered literal string**, not a Python object. A live default value
  (`datetime.now()`, `uuid4()`) would break byte-reproducibility; the schema stores the
  *server-side expression to render* (`"now()"`, `"gen_random_uuid()"`) so the migration
  is identical every run. `AUTO`.
- **`FieldType` is a closed enum**, not free text. The det boundary (FORK-2) demands the
  type system be deterministic: an unknown type must **fail the parser**, never be
  passed to an AI to "interpret." A new type is a code change + a template branch, not a
  prompt. `AUTO`.
- `DECIMAL`/`EMAIL`/`UUID` are first-class because money-as-float and unvalidated-email
  are exactly the "vibe-coded fragility" INTENT rejects. `AUTO`.

### `EndpointSpec`

```python
@dataclass(frozen=True)
class EndpointSpec:
    method: str                   # GET | POST | PUT | PATCH | DELETE
    path: str                     # "/users/{id}"  — OpenAPI path template
    operation_id: str             # unique, stable ⇒ deterministic TS client method name
    model: Optional[str] = None   # ModelSpec.name this endpoint operates on
    kind: "EndpointKind" = EndpointKind.CUSTOM   # crud verb or custom (DEFAULT must be a real member — see note)
    request_model: Optional[str] = None    # named SchemaSpec for body
    response_model: Optional[str] = None   # named SchemaSpec for response
    auth_required: bool = True             # FAIL-CLOSED default (security)
    ai_slot: Optional[str] = None          # AISlotSpec.id IF body is AI-authored logic
    description: str = ""


class EndpointKind(str, Enum):
    LIST   = "list"      # GET collection (paginated — KPI: no unbounded queries)
    READ   = "read"      # GET one
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    CUSTOM = "custom"    # business logic — the ONLY kind that may carry an ai_slot
```

- **`operation_id` is the seam.** It's the single stable name that FastAPI puts in
  OpenAPI and the TS client generator turns into a method. Making it part of the spec
  (not auto-derived at render) means the **frontend client is byte-stable** across runs
  regardless of endpoint ordering — directly serving D3 ("frontend byte-identical").
  `AUTO`.
- **`kind` defaults to a real enum member (`EndpointKind.CUSTOM`), never `None`.** A
  dataclass field annotated `"EndpointKind" = None` is an invalid contract (the enum is
  non-optional and `None` is not a member — it would import but every `kind`-branch then
  has to special-case `None`). `CUSTOM` is the correct fail-safe default: it forces an
  explicit `ai_slot` decision rather than silently routing through a CRUD template. `AUTO`.
- **`auth_required = True` by default** — fail-closed. An endpoint is public only by
  explicit opt-out, which the verifier flags (OWASP IDOR gate, Round-1 miss #2). `AUTO`.
- **Only `CUSTOM` endpoints may carry an `ai_slot`.** CRUD verbs are 100% deterministic
  template output; AI never writes a `list`/`create` handler. This is the FORK-2 line
  made structural in the schema. `AUTO`.

### `SchemaSpec` — the named request/response shapes `EndpointSpec` references

```python
@dataclass(frozen=True)
class SchemaSpec:
    name: str                     # stable, e.g. "UserCreate" / "UserRead"  (referenced by request_model/response_model)
    fields: tuple["FieldSpec", ...] = ()   # the projected/validated shape (reuses FieldType)
    based_on: Optional[str] = None         # ModelSpec.name this DTO derives from, if any
    description: str = ""
```

`SchemaSpec` is the missing object `EndpointSpec.request_model` / `response_model`
reference by name. It is a RIG-owned DTO shape (not a re-export of a Pydantic class) so
the OpenAPI document — and therefore the byte-stable TS client — is rendered, not
inferred. `BackendSpec` carries the set of `SchemaSpec`s the endpoints reference; an
endpoint naming a `request_model`/`response_model` with no matching `SchemaSpec.name` is
a hard parser error. `AUTO`.

```python
@dataclass(frozen=True)
class BackendSpec:           # (amended)
    models:    tuple["ModelSpec", ...] = ()
    schemas:   tuple["SchemaSpec", ...] = ()    # named request/response DTOs (NEW — referenced by endpoints)
    endpoints: tuple["EndpointSpec", ...] = ()
    auth:      Optional["AuthSpec"] = None
    database:  str = "postgres"
    orm:       str = "sqlmodel"
    api_style: str = "rest"
```

### `AuthSpec`

```python
@dataclass(frozen=True)
class AuthSpec:
    strategy: str = "jwt"         # jwt (V1) | session
    user_model: str = "User"      # which ModelSpec is the principal
    roles: tuple[str, ...] = ()   # role names for RBAC
    multi_tenant: bool = False    # pairs with owner=client + ModelSpec.is_tenant_scoped
    password_field: str = "hashed_password"   # never "password" — names the hashed col
```

`multi_tenant` is the auth-layer half of the owner=client switch (D7): when
`AppSpec.owner == Owner.CLIENT`, the parser sets `multi_tenant = True` and flips
`is_tenant_scoped` on tenant-bound models — one flag, one rebuild-free switch. `AUTO`.

`FLAG` — A1/A4's identity provider is a one-way door. Round-1 excluded Clerk (paid) and
the ixartz billing slot is paywalled (resolved by **D1** for billing, but **identity** is
still open). For V1, `strategy="jwt"` with an **own** users table + argon2 is the
MIT-clean default; confirm with Mike that the spine does not require a hosted IdP before P4.

---

## 4. `IntegrationSpec` — typed, replacing `list[str]`

**File:** `app_studio/agents/integration_spec.py` (new).

Today integrations are bare strings (`["auth","stripe","supabase"]`). That's enough to
flip a template boolean but not enough to **render a real integration deterministically**
(Stripe needs a webhook secret reference, a price-id slot, a portal return URL). D1
makes Stripe a RIG-owned deterministic template, so it needs typed config:

```python
@dataclass(frozen=True)
class IntegrationSpec:
    kind: "IntegrationKind"
    config: tuple[tuple[str, str], ...] = ()   # frozen key→value (tuple-of-pairs, hashable)
    secret_refs: tuple[str, ...] = ()          # vault REFERENCES only — never values


class IntegrationKind(str, Enum):
    AUTH     = "auth"
    STRIPE   = "stripe"      # D1: own MIT template (checkout + webhooks + portal) — A4 billing
    POSTGRES = "postgres"    # replaces "supabase" default — own DB, not a vendor
    SUPABASE = "supabase"    # kept for the frontend-direct variant
    OPENAI   = "openai"      # compile-time NOT permitted here — runtime AI lives in RuntimeAISpec (§4a), under D4 fail-closed
    EMAIL    = "email"
    SMS      = "sms"
```

- **`secret_refs` holds references, never secrets** — directly enforces the Round-1 KPI
  "enforced secrets contract (reference + vault, not raw env)" and the `tool_allowlist`
  forbiddance of `environment_variable_read`. A linter on `AppSpec` asserts no value in
  `secret_refs` matches a secret-looking pattern. `AUTO`.
- **`config` is a tuple-of-pairs**, not a dict, so the frozen spec stays hashable and the
  serialization order is fixed (sorted by key) for byte-stability. `AUTO`.
- **Runtime AI is NOT an integration kind for the artifact's logic.** The presence of an
  `OPENAI` integration only governs a *deploy-time provider credential*; the actual
  runtime-AI feature (the thing the shipped app calls a model for) is modeled by
  `RuntimeAISpec` (§4a) under the D4 fail-closed sub-architecture, because it carries an
  SLO, a cache policy, and a fail-closed fallback that a bare integration flag cannot. `AUTO`.

### 4a. `RuntimeAISpec` — the Z3 runtime-AI feature (D4) — the A2 product surface

**File:** new `app_studio/agents/runtime_ai_spec.py`. This is the **A2 (AI product)**
archetype's first-class surface and the **opt-in capability flag** A1/A3/A4 may switch on
(D4 / D7). It models a runtime-AI feature: the shipped artifact calls a model **at its own
runtime**, always sandboxed, cache-fronted, rate-limited, and **fail-closed** — and
**never** in the generator's Z0/Z1/Z2 path.

```python
@dataclass(frozen=True)
class RuntimeAISpec:
    feature: str                  # "chat" | "rag" | "agent" | "intelligence" | "assistant"
    fail_closed_fallback: str     # the deterministic behavior when the model is unavailable/over-budget
                                  #   (REQUIRED — there is no "fail-open"; an empty value is a hard reject)
    cache_policy: str = "content_addressed"   # runtime completion cache (cuts cost + adds determinism-of-record)
    rate_limit: tuple[tuple[str, str], ...] = ()   # frozen rate-limit config (requests/window, token budget)
    slo: tuple[tuple[str, str], ...] = ()          # latency / availability SLO this feature must meet
    provider_secret_ref: str = ""  # vault REFERENCE to the model credential — never the value
    sandbox: str = "subprocess_no_egress_default"  # isolation profile for the runtime call
    model_id: str = ""            # the runtime model pin (separate from the compile-time AI pin)
```

**Invariants (AUTO, each a test):**
- `AppSpec.archetype == A2_AI_PRODUCT ⇒ runtime_ai is not None`. An AI product with no
  runtime-AI layer is rejected at validation. *(test: `test_a2_requires_runtime_ai`)*
- `runtime_ai is not None ⇒ fail_closed_fallback is non-empty`. There is no fail-open
  path. *(test: `test_runtime_ai_must_fail_closed`)*
- `RuntimeAISpec` carries **no model handle** — only pins, references, and policy. The
  schema is compile-time data; the call happens in the artifact, not the generator.
  *(test: `test_runtime_ai_has_no_runtime_handle_in_spec`)*
- A `RuntimeAISpec` on `A1_BACKEND`/`A3_AUTOMATION`/`A4_SAAS` is the **opt-in capability
  flag** (D4) and is legal; it does not change the archetype. *(test: `test_runtime_ai_optional_on_non_a2`)*

`DRAFT` — the full fail-closed runtime sub-architecture (sandbox profile, egress policy,
SLO enforcement) is owned by another 02-spec section + Round-2 FORK #4; this object
carries the *contract fields* P1 freezes, not the runtime implementation.

---

## 5. `AISlotSpec` & `StackManifest` — the determinism anchors

### `AISlotSpec` — every COMPILE-TIME AI hole, declared (Z2)

**File:** `app_studio/agents/ai_slot.py` (new). This is the heart of FORK-2 / D4: the
schema must **enumerate every place AI writes code AT COMPILE TIME** so the generator can
cache, replay, and property-test exactly those holes — and prove everything else is
deterministic. (This is Z2, distinct from §4a `RuntimeAISpec` which is Z3.)

```python
@dataclass(frozen=True)
class AISlotSpec:
    id: str                       # stable slot id, e.g. "ep_custom_recommend_body"
    kind: str                     # "endpoint_body" | "business_fn" | "validation_rule"
    target: str                   # where it lands: EndpointSpec.operation_id or fn name
    contract: "SlotContract"      # what the AI output MUST satisfy (property tests)
    max_lines: int = 50           # FORK-2: AI writes 20–50 line holes, not programs
    cache_key: str = ""           # = sha256(prompt + model_id + params + contract); §9


@dataclass(frozen=True)
class SlotContract:
    signature: str                # exact typed signature the AI must fill (det boundary)
    input_types: tuple[str, ...] = ()
    output_type: str = "None"
    invariants: tuple[str, ...] = ()   # property-test predicates (named, not prose)
    fixtures: tuple[str, ...] = ()     # golden input→output cases for the golden compare
    forbidden_imports: tuple[str, ...] = ()   # AI may not reach for these (blast radius)
```

- **The contract is the wall.** The AI is handed `signature` + `invariants` + `fixtures`
  and must produce ≤`max_lines` that compile, typecheck, pass the property tests, and
  match the golden fixtures. If it can't, the slot **fails the build** — it is never
  shipped unverified (Round-1 verification gate + the HARD ASYMMETRY: AI may only
  *downgrade* a det pass, never *upgrade* a det fail; §02 §8). `AUTO`.
- **`cache_key` makes the AI slice replayable** (D3 Tier-2). Same key ⇒ replay the cached
  completion, never re-roll the LLM. This is also what makes the **AI-free patch lane**
  (Round-1 KPI) possible: a CVE bump changes the lockfile, not the prompt, so the
  cache_key is unchanged and the LLM is never invoked. `AUTO`.
- **`invariants`/`fixtures` are named references**, not inline prose — they point at
  property functions / fixture files in the generated test tree so they're executable,
  defeating the "vacuously-green AI tests" risk (Round-1 mutation-testing miss). `DRAFT`.

### `StackManifest` — the pinned, hashed version anchor

**File:** new `app_studio/agents/stack_manifest.py`. This is the single object that
makes "reproducible" mean something: it pins **every** version the generator depends on.

```python
@dataclass(frozen=True)
class StackManifest:
    archetype: "Archetype"
    owner: "Owner"                # D7: owner is part of the reproducibility id (client adds white-label/tenant templates)
    # backend pins
    python: str = "3.12"
    fastapi: str = ""             # exact, e.g. "0.115.2" — no carets in the manifest
    sqlmodel: str = ""
    alembic: str = ""             # migrations
    # frontend pins
    node: str = ""                # e.g. "20.17.0"
    react: str = "18.3.1"
    vite: str = "5.4.10"
    typescript: str = "5.6.3"
    tailwind: str = "3.4.14"
    # generator-side pins (the studio's OWN supply chain — Round-1 miss)
    jinja2: str = ""
    studio_templates_sha: str = ""    # sha of the template dir that produced this
    # AI pins (compile-time only — Z2; runtime-AI pins live in RuntimeAISpec)
    model_id: str = ""            # e.g. "qwen2.5-coder:14b" — pinned local compile-time model
    model_params_hash: str = ""   # sha of {temp:0, top_p, seed, ...}
    lockfile_sha: str = ""        # sha of the AI-chosen-deps lockfile (FORK-2 floor)
    manifest_hash: str = ""       # sha256 of all pins above (the reproducibility id)
```

- **No carets in the manifest.** The `package.json.j2` template ships `^18.3.1` for human
  ergonomics, but the manifest records the **resolved exact** version + a committed
  lockfile. The reproducibility claim is "given this `manifest_hash` + lockfile, the
  build is byte-identical." `AUTO`.
- **`owner` is part of the manifest** because a `client` build pulls in white-label /
  per-tenant template variants — two builds with identical pins but different `owner`
  are legitimately different artifacts and must hash differently. `AUTO`.
- **`studio_templates_sha` pins the generator itself.** Round-1 flagged the generator's
  *own* supply chain as a miss; this records which template bytes produced the artifact,
  so a template edit invalidates reproducibility honestly rather than silently. `AUTO`.
- **`model_id` + `model_params_hash` + `lockfile_sha`** are the three pins that make the
  Z2 (compile-time) AI slice byte-stable on RIG's pinned local fleet. `temp=0` is
  mandatory for any slot; the manifest records it so a non-zero-temp build is a detectable
  reproducibility break. `DRAFT` — exact pins are filled at P2 from the actual A1 spine.

### `SpecMeta`

```python
@dataclass(frozen=True)
class SpecMeta:
    spec_hash: str                # sha256(canonical spec text)[:12]  (EXISTS as field)
    canonical_stamp: str          # determinism.canonical_stamp(spec_hash) — NOT wall clock
    source_text_sha: str          # sha256 of the raw input paragraph (provenance)
    schema_version: str = "2.0.0"
    generated_by: str = "rig-app-studio"
```

`canonical_stamp` replaces every wall-clock leak in generated docs (already used in
`determinism.py`); putting it in `SpecMeta` means README/deploy.md stamp from the spec,
not the clock. `AUTO`.

---

## 6. `done_contract` v2 — the acceptance gate, per-archetype × owner

**File:** `app_studio/contracts/done_contract.example.yaml` → bump to `schema_version
2.0.0`; add a **per-archetype** acceptance set (keyed by the D7 canonical letters) plus an
**owner overlay**. v1 acceptance is frontend-only (`vite.config.ts contains react()`,
`src/App.tsx uses BrowserRouter`) which says nothing about the A1 backend spine's
migrations, ephemeral-env boot, or load.

v2 changes (additive — v1 keys retained for the frontend surface):

```yaml
done_contract:
  schema_version: "2.0.0"          # was 1.0.0
  studio: app
  archetype: a1_backend            # NEW — REQUIRED; D7 letters; selects the acceptance profile
  owner: rig_internal              # NEW — REQUIRED; rig_internal | client; selects the owner overlay
  spec_hash: null                  # NEW — binds this contract to one AppSpec.meta.spec_hash
  manifest_hash: null              # NEW — binds to one StackManifest (reproducibility id)

  # acceptance is now archetype-keyed (D7); the studio loads the matching profile
  acceptance_profiles:
    a1_backend:                    # API / service backend — the spine, BUILD FIRST
      - openapi_schema_emitted                  # FastAPI /openapi.json present + valid
      - every_endpoint_has_operation_id         # the TS-client seam is stable
      - alembic_migration_present_and_reversible
      - ephemeral_env_gate_passed               # spin DB→migrate→seed→boot→/health 200→e2e→teardown
      - k6_load_gate_passed                     # executed, fails build on regression
      - no_endpoint_public_without_explicit_optout   # OWASP IDOR / fail-closed
      - artifact_sha256_matches_replay          # D3 Tier-1: byte-identical re-build
      - every_ai_slot_passed_property_and_golden    # D3 Tier-2
      - proofpacket_hash_bound                   # "done" = hard AND, hash-bound
    a2_ai_product:                 # AI-native product — A1 spine + a Z3 runtime-AI layer
      - inherits: a1_backend                    # sits on the A1 spine
      - runtime_ai_present_and_fail_closed       # RuntimeAISpec exists; no fail-open path
      - runtime_ai_sandboxed_no_egress_by_default
      - runtime_ai_cache_fronted                 # content-addressed completion cache
      - runtime_ai_eval_harness_passed           # the eval/property gate for the AI feature
      - runtime_ai_slo_gate_passed               # latency/availability SLO executed
    a3_automation:                 # automation webapp — A1 spine + job/queue/worker + connectors
      - inherits: a1_backend
      - worker_queue_present_and_idempotent
      - connector_contracts_typed                # each integration is a typed IntegrationSpec
      - scheduler_jobs_deterministic_replay
    a4_saas:                       # full-stack SaaS — A1 spine + Next/TS frontend + billing + portal
      - inherits: a1_backend
      - frontend_builds_and_routes               # the v1 frontend criteria (react()/BrowserRouter)
      - stripe_webhook_signature_verified        # D1 own Stripe template
      - billing_portal_round_trip_passed

  # the owner axis is an OVERLAY applied on top of the archetype profile (D7 orthogonal flag)
  owner_overlays:
    rig_internal: []                              # no extra criteria
    client:
      - white_label_theme_isolated_per_tenant
      - tenant_data_isolation_enforced_by_template   # is_tenant_scoped wired structurally, AI never writes the filter
      - no_cross_tenant_read_reachable               # the structural authz gate, per-tenant

  # the "done = hard AND" rule, made explicit (Round-1 KPI #12)
  done_rule: "ALL acceptance_profiles[archetype] (inheritance-expanded) pass AND ALL owner_overlays[owner] pass AND proofpacket.hash present"

  required_tests:
    - smoke.py passes
    - regression/run_all.py passes
    - mutation_gate_on_generated_tests passed   # NEW — defeats vacuously-green AI tests
```

- **`archetype` + `owner` are both required** and both bind the contract (D7): a
  `done_contract` is now **about one exact app-type built for one exact owner with one
  exact spec + stack**, so "passed" can't drift from the thing that was actually built.
  The ProofPacket embeds `spec_hash` + `manifest_hash` + `archetype` + `owner`. `AUTO`.
- **`a1_backend` acceptance is BUILD-FIRST** (D7-locked); A2/A3/A4 `inherit` it because
  every archetype sits on the A1 spine. The `inherits` key is expanded by the studio
  before evaluating `done_rule`. `AUTO`.
- **`ephemeral_env_gate_passed` and `k6_load_gate_passed` are mandatory-or-hard-fail** for
  A1 (and therefore for every inheriting archetype) — skipping is a hard fail, per the
  Round-1 KPI bar. `AUTO`.
- **`a2_ai_product` carries the runtime-AI gates** (fail-closed, sandboxed, cache-fronted,
  eval, SLO) — the missing AI-product acceptance the dead FORK-1 set never had. `AUTO`.

---

## 7. Card schema — the unit of work

**File:** new `app_studio/contracts/card_schema.py` (Pydantic, `frozen`, `extra="forbid"`
to match `ToolCall`'s strictness). A **card** is "build one slice of an `AppSpec`." It is
the unit `node`↔`card_id` keys the event stream by ([EVENT-SCHEMA.md](./EVENT-SCHEMA.md)
§5), what the spectator surface renders one row per, and what the GEV loop iterates.

```python
class BuildCard(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    card_id: str                      # stable, e.g. "a1-models-User"  (D7 letters)
    archetype: Archetype              # A1_BACKEND | A2_AI_PRODUCT | A3_AUTOMATION | A4_SAAS
    owner: Owner                      # rig_internal | client  (D7 orthogonal flag)
    slice_kind: str                   # "scaffold" | "model" | "endpoint" | "migration"
                                      # | "frontend_page" | "integration" | "ai_slot" | "runtime_ai"
    target: str                       # the spec node this card builds (ModelSpec.name, ...)
    spec_hash: str                    # binds card → the AppSpec it came from
    inputs: dict = {}                 # frozen at dispatch; the only data the card sees
    tool_allowlist_ref: str           # which allowlist version governs this card
    done_contract_ref: str            # the acceptance subset this card must satisfy
    determinism_tier: str             # "byte" (template) | "cached_property" (ai_slot) | "runtime_fail_closed" (runtime_ai)
    ai_slot_id: Optional[str] = None  # set iff slice_kind == "ai_slot"
    depends_on: tuple[str, ...] = ()  # card_ids that must complete first (dep-sequenced)
    proof_required: tuple[str, ...] = ()   # gate names this card must emit proof for
```

- **`card_id → [node, …]` is the stream join** (EVENT-SCHEMA.md §5): a card produces a
  sequence of nodes (`scaffold → model → endpoint → migration`); `node` is derived as
  `f"{card_id}:{slice_kind}"` so the node↔card relation is reconstructable from any event
  with no side table. The card is the build-ledger unit; `node` is the graph coordinate.
  `AUTO`.
- **`determinism_tier` per card** is D3 made operational: a `model`/`migration`/`page`
  card is `"byte"` (must hash-match on replay); an `ai_slot` card is `"cached_property"`
  (replay the cached completion + pass property/golden); a `runtime_ai` card is
  `"runtime_fail_closed"` (the Z3 feature is gated on its fail-closed/eval/SLO contract,
  not on byte-replay of a model call). The spectator surface colors the card row by this
  tier — the "see expertise" provenance moat. `AUTO`.
- **`owner` on the card** carries the white-label/tenant switch into the slice so a
  `client` build emits the per-tenant template variant deterministically. `AUTO`.
- **`depends_on` makes the build dep-sequenced** (matches the build order: scaffold →
  models → migrations → endpoints → frontend → integrations → runtime_ai). The studio
  topo-sorts cards; a cycle is a hard parser error. `AUTO`.
- **`inputs` frozen at dispatch** — a card sees only what it was handed, no ambient
  globals (matches `base.py` "state lives in artifacts, no hidden globals"). `AUTO`.
- `FLAG` — cards as **Pydantic** (validated, frozen, executed) vs YAML (inspectable).
  Recommendation: **Pydantic** — a card is executed, not just read, so it should reject
  malformed input at construction like `ToolCall` does.

---

## 8. Event / replay contract — REFERENCE to the canonical event schema (MF-2)

**The event vocabulary is NOT defined here.** Per MASTER-SPEC **MF-2**, there is exactly
**one** canonical event schema — [EVENT-SCHEMA.md](./EVENT-SCHEMA.md) — and this section
**references it** instead of redefining it. The earlier inline `StudioEvent` / `EventKind`
block (flat snake-case in `runtime/event_schema.py`) is **deleted**; it collided with
`06`'s dotted `node.*` set and `07`'s PascalCase classes. The canonical vocabulary is
`06`'s dotted set, owned by EVENT-SCHEMA.md.

**What §05 (P1) freezes about events:**

| Concern | Authority |
|---|---|
| The event vocabulary (every `kind`, its fields, the envelope) | **[EVENT-SCHEMA.md](./EVENT-SCHEMA.md)** — canonical, single source. |
| The Pydantic models that emit them | `app_studio/runtime/events.py` + `event_sink.py` (per EVENT-SCHEMA.md §1) — **supersedes** the old `runtime/event_schema.py`. |
| The replay-identity guarantee | EVENT-SCHEMA.md §7 — `sha256` over the ordered event list **minus `ts_mono`** (FLAG-A excluded); two builds of one `AppSpec`+`StackManifest` produce an identical replay hash. |
| The provenance moat carried in events | EVENT-SCHEMA.md §2 envelope: `zone` (Z0/Z1/Z2/Z3) + `source` (`deterministic_template` | `ai_authored` | `vetted_oss` | `engine`) — the "can't be faked at the UI" fields. |
| The proof binding | EVENT-SCHEMA.md §4.5 — `proof.check_result` carries a `04` `GateResult` verbatim. |
| Node ↔ card identity | EVENT-SCHEMA.md §5 — `node` is the stream coordinate; `BuildCard.card_id` (§7) annotates every node-scoped event; `node = f"{card_id}:{slice_kind}"`. |

**The P1 contract for this section is therefore one line:** *the spec/replay layer emits
events conforming to EVENT-SCHEMA.md, keyed to the `BuildCard.card_id` of §7, and proves
deterministic replay via the EVENT-SCHEMA.md §7 replay-identity hash.* No `EventKind` enum
lives in §05; the closed `kind` set lives in EVENT-SCHEMA.md §3.

- **No steering events in V1.** EVENT-SCHEMA.md §3's closed set has no `STEER`/`EDIT`/
  `INTERVENE` `kind`. Steering is Phase-2 and gated on "does the steered run still replay";
  adding it now would be a determinism hole the locked decision forbids. `AUTO`.
- **The `card_id` field (§7) is the join key §05 owns** — it is the one event-adjacent
  identifier this section freezes, because cards are §05's unit of work. Everything else
  about the event line (envelope, `kind`, hashing, anchoring) is EVENT-SCHEMA.md's. `AUTO`.

---

## 9. Serialization — preserving the frontend byte-shape (D3)

The serialization rules are **load-bearing for reproducibility**, not cosmetic.

**`AppSpec.to_dict()` / `to_json()` canonical form:**

1. **Key order is fixed** (declaration order via `dataclasses.fields()`), and JSON is
   dumped with `sort_keys=True, separators=(",", ":"), ensure_ascii=False`. Two builds of
   the same spec produce byte-identical JSON. `AUTO`.
2. **Tuples serialize as JSON arrays**; the in-memory `tuple` guarantees order is the
   construction order (parser sorts pages/components/fields deterministically). `AUTO`.
3. **Enums serialize as their string value** — `Archetype.A1_BACKEND → "a1_backend"`,
   `Owner.CLIENT → "client"` — never the enum repr, because the str-Enum value is the
   stable wire form. `AUTO`.
4. **`None` optionals are emitted as `null`**, not omitted, so the shape is identical
   whether or not a backend / runtime_ai is present (a missing-vs-null ambiguity would
   change the hash). `AUTO`.
5. **`spec_hash` is computed over the canonical form *excluding* `spec_hash`,
   `meta.canonical_stamp`, and any timing field** — a hash can't include itself, and the
   stamp is derived from the hash. Helper: `_hashable_dict()` drops those keys before
   `sha256`. `DRAFT` — this exclusion set must be exhaustively listed in P1 **as a test**,
   not a comment; one missed timing field silently breaks reproducibility. (This is the
   same exclusion discipline EVENT-SCHEMA.md §2.1 applies to `ts_mono` in the event hash.)

**The frontend byte-shape guarantee (D3, restated concretely):** the TS client + the
React pages are rendered **only** from `AppSpec` fields that are themselves byte-stable
(`pages`, `components`, `endpoints[].operation_id`, `models[].fields`, `owner` for
white-label variants). No wall-clock, no `job_id`, no `target_dir` enters a frontend file.
The existing `artifact_tree_sha256` (path-independent) is the proof; this section
guarantees its *inputs* are stable. The `StudioOutput.output_hash` (which *does* include
`job_id`/timing) remains the **non-reproducible run-envelope hash** and must never be
confused with `artifact_sha256` (the comment in `studio.py:266` already says this). `AUTO`.

---

## 10. `tool_allowlist` growth — from frontend to full-stack

**File:** `app_studio/tool_allowlist.yaml` (`schema_version 1.0.0 → 1.1.0`) +
`app_studio/contracts/tool_registry.py` (`REGISTRY` additions).

The A1 backend spine needs tools v1 doesn't grant. **Growth is additive and gated** — each
new tool declares its capability, constraints, and approval flag exactly like v1; nothing
existing is removed (back-compat). New tools:

| Tool | Capability | Constraints | Approval |
|---|---|---|---|
| `subprocess_uv` | install Python deps via `uv` | `--frozen` (lockfile only, no resolve) | no |
| `subprocess_alembic` | run migrations | `upgrade`/`downgrade`/`revision --autogenerate` only | no |
| `subprocess_pytest` | run backend tests | `cwd` in target_dir | no |
| `subprocess_docker` | ephemeral-env gate (spin DB) | local daemon, teardown mandatory, no registry push | no |
| `subprocess_k6` | load gate | external tool (k6 is AGPL — never vendored) | no |
| `openapi_emit` | dump `/openapi.json` | read-only on running app | no |
| `tsclient_generate` | OpenAPI → TS client | deterministic generator, pinned version | no |

Plus `REGISTRY` entries in `tool_registry.py` with `accepted_flags`, mirroring the
existing 5 so `ToolCall` validation (frozen, `extra="forbid"`) covers them. `AUTO`.

- **`subprocess_uv --frozen`** — installs from lockfile, never resolves (a resolve is a
  non-deterministic network op; the lockfile is the pinned `StackManifest.lockfile_sha`).
  `AUTO`.
- **`subprocess_docker` for the ephemeral-env gate** — local daemon only, teardown
  mandatory. `DRAFT` — confirm the RIG fleet has a local Docker daemon on the build node;
  if not, the gate needs a podman/nerdctl alt. Flag for P2/P3.
- **Forbidden list grows too:** add `pip_install_unpinned` (must use `uv --frozen`),
  `docker_push` (no registry egress at generation), `alembic_downgrade_in_prod`
  (rollback is operate-lane, not generate-lane). `AUTO`.
- **The forbidden anchors stay:** no `raw_http_post`, no `git_push`, no
  `environment_variable_read` (secrets via `secret_refs` + vault only), no
  `external_api_calls` without approval. Generation makes **zero outward calls** — and
  for `owner=client` builds this is enforced by a no-egress network namespace (MF-11).
  `AUTO`.

---

## 11. Migration plan — how P1 lands this without breaking the floor

P1 is **additive + behind a version bump**, so today's 18 unit tests + smoke + regression
keep passing while the backend model + D7 archetype/owner land:

1. **Add new dataclasses in new files** (`backend_spec.py`, `ai_slot.py`,
   `stack_manifest.py`, `integration_spec.py`, `runtime_ai_spec.py`) — zero change to
   existing imports. `AUTO`.
2. **Extend `AppSpec`/`PageSpec` with default-valued fields only** — every new field has
   a default (`archetype=A1_BACKEND`, `owner=RIG_INTERNAL`, `runtime_ai=None`, …), so
   `AppSpec(name=..., ...)` calls in the current tests still construct. Freeze them
   (`frozen=True`) and switch list fields to tuples *inside* `parse()` at the return
   boundary; `to_dict()` keeps emitting arrays so JSON consumers are unaffected. `DRAFT` —
   `frozen=True` will break any test that mutates an `AppSpec` after `parse()`; grep shows
   none today, but P1 must run the suite to confirm.
3. **Bump `schema_version` to `2.0.0`** and add a `from_v1_dict()` adapter so any
   persisted v1 spec JSON loads (missing fields → defaults; absent `archetype` →
   `A1_BACKEND`, absent `owner` → `RIG_INTERNAL`). `AUTO`.
4. **`done_contract.example.yaml` → v2** keeping v1 keys; the studio reads
   `acceptance_profiles[archetype]` (D7 letters) + `owner_overlays[owner]`, with the v1
   frontend list folded into `a4_saas.frontend_builds_and_routes`. `AUTO`.
5. **`tool_allowlist.yaml` → v1.1.0** and `REGISTRY` additions — purely additive. `AUTO`.
6. **`integrations: list[str]` → `tuple[IntegrationSpec]`** is the one **breaking**
   internal change. Mitigation: keep a `legacy_integration_names` property that returns
   the old `["auth","stripe"]` list so `package.json.j2` / existing checks don't change.
   `DRAFT` — highest-risk migration line; P1 lands it with a regression test asserting the
   rendered `package.json` is byte-identical before/after.
7. **Event layer references EVENT-SCHEMA.md** — P1 implements
   `app_studio/runtime/events.py` per EVENT-SCHEMA.md §1 and **does not** create a §05-local
   `EventKind`. The old `runtime/event_schema.py` is retired in favor of `runtime/events.py`.
   `AUTO`.

**P1 done = ** new dataclasses exist + frozen + `to_dict` canonical + the D7 `Archetype`
enum (`A1_BACKEND`/`A2_AI_PRODUCT`/`A3_AUTOMATION`/`A4_SAAS`) + the `Owner` flag frozen +
`runtime_ai`/`SchemaSpec` present + v2 contracts on disk + the event layer pointing at
EVENT-SCHEMA.md + full existing suite green + a new test proving `AppSpec.to_dict()` is
byte-identical across two `parse()` calls of the same text (the D3 floor for the schema
itself) + `test_011_spec_schema_valid` proving every `data/examples/*.json` validates
against the frozen `app_studio/contracts/app_spec.schema.json`.

---

## 12. Open FLAGs (carried to Mike / Round-2 / later sections)

1. **`FLAG` — A1/A4 identity provider** (§3 `AuthSpec`). Own JWT+argon2 users table is the
   MIT-clean V1 default; confirm the spine needs no hosted IdP before P4.
2. **`FLAG` — Card as Pydantic vs YAML** (§7). Recommendation: Pydantic (executed, not
   just read). Mike's call — it sets the pattern for all future cards.
3. **`FLAG` — Runtime-AI fail-closed sub-architecture** (§4a `RuntimeAISpec`). The schema
   carries the contract fields (fail-closed fallback, sandbox, SLO, cache policy); the full
   fail-closed runtime SLO/sandbox spec is owned by another 02-spec section + Round-2 FORK
   #4. A2 freezes the *fields* in P1; the runtime implementation lands when A2 is built (P4).
4. **`DRAFT` — SQLModel vs raw SQLAlchemy 2.0 + Pydantic** (§3). Schema is ORM-agnostic;
   confirm the render target at P2.
5. **`DRAFT` — local Docker daemon on the build node** (§10). The ephemeral-env gate
   assumes it; verify on the RIG fleet at P2/P3 or spec a podman alternative.
6. **`DRAFT` — exhaustive hash-exclusion set** (§9). The list of timing/non-deterministic
   keys dropped before `spec_hash` must be a *test*, not a comment, in P1 (mirrors
   EVENT-SCHEMA.md §2.1's `ts_mono` exclusion test).

---

*Version 2 · Step S · 2026-06-04 · §05 of the RIG App Studio engineering spec.
Re-authored to the **D7 canonical archetypes** (A1_BACKEND / A2_AI_PRODUCT / A3_AUTOMATION
/ A4_SAAS × `owner: {RIG-internal, client}`) — dead FORK-1 set purged. Event vocabulary
references the canonical [EVENT-SCHEMA.md](./EVENT-SCHEMA.md) (MF-2); the missing
AI-product archetype + its `RuntimeAISpec` injected (MF-1); the owner field added across
the data model + phases (MF-1c); invalid `EndpointKind = None` and missing `SchemaSpec`
fixed (MF-4). Implements the data model for the locked decisions; consumed by P1. Parent:
[../../process/IQRSQPI-ENGINEERING.md]. Predecessor evidence: [../01-Q-R-round1.md],
[../decisions-log.md], [03-archetypes-MODEL.md], [EVENT-SCHEMA.md]. All Round-1 numbers
carried with Round-1's own integrity flags; no new numbers invented.*
</content>
</invoke>
