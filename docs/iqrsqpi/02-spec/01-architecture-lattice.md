# IQRSQPI Step S — Architecture & Lattice (RIG App Studio)

Run under [../../process/IQRSQPI-ENGINEERING.md](../../process/IQRSQPI-ENGINEERING.md) for
[../../process/INTENT.md](../../process/INTENT.md). This is **Section 1 of the Spec** — the
value-stream + lattice architecture. It consumes the locked context from
[../01-Q-R-round1.md](../01-Q-R-round1.md) and [../decisions-log.md](../decisions-log.md)
(D1–D7) and does **not** relitigate it.

> **CANONICAL ARCHETYPE SET (D7, locked by Mike 2026-06-04 — see
> [03-archetypes-MODEL.md](./03-archetypes-MODEL.md)).** Archetypes are defined by **app type**;
> owner is an **orthogonal flag**, not a separate archetype:
>
> | # | Archetype | What it is | Build order |
> |---|-----------|------------|-------------|
> | **A1_BACKEND** | API / service backend — the typed FastAPI spine | **build first** (A2/A3/A4 all sit on it) |
> | **A2_AI_PRODUCT** | AI-native offering (chat / RAG / agent / "intelligence engine") | build last (layers a sandboxed AI service on A1) |
> | **A3_AUTOMATION** | Automation webapp (workflow / integration / scheduler / dashboard) | after A4 |
> | **A4_SAAS** | Full-stack web app / SaaS (auth / DB / billing / portal CRUD) | after A1 |
>
> **Owner axis (orthogonal):** `owner: RIG-internal | client`. Same skeleton; `client` adds
> white-label theming, multi-tenancy, per-tenant isolation. **4 archetypes, not 8.**
>
> The dead **FORK-1** set (A1 SaaS / A2 backend / A3 Refine-admin / A4 Astro-CMS) was authored
> against the WRONG backlog (founder-intelligence-os) and is **PURGED** from this section. This
> re-authoring lands **MASTER-SPEC MF-1** for `01` (the lattice).

Every line is tagged **AUTO** (settled, buildable as written), **DRAFT** (sound but needs a
sibling-section or prototype check), or **FLAG** (a real open decision that must escalate).
Research claims are cited to Round-1 forks (`FORK-n`) or the decisions log (`Dn`); no numbers
are invented here.

---

## 0. The two readings of "architecture"

RIG App Studio has **two** architectures that must never be confused, and the whole spec
turns on keeping them apart:

1. **The generator lattice** — the architecture of the *studio itself* (Python/FastAPI engine
   that turns a spec into an app). This must be **robust, deterministic, and replayable**
   (INTENT: "not vibe-coded… a robust *generator*").
2. **The product architecture** — the architecture of each *generated app*
   (A1_BACKEND · A2_AI_PRODUCT · A3_AUTOMATION · A4_SAAS, each with an `owner` flag). This must
   "deploy + run + scale reproducibly" (KPI #1/#3).

> **AUTO — The Prime Invariant.** The LLM lives in the *generator* lattice at exactly one
> layer (the AI-slot filler). It never lives in the *product* runtime path **except** the one
> explicit D4 carve-out — the opt-in, sandboxed, cache-fronted, fail-closed **runtime-AI
> capability** (Z3), which is the first-class *product* of A2_AI_PRODUCT and an opt-in flag on
> A1/A3/A4. The LLM never lives in the generator's control/verification path (`FORK-2`). "AI
> writes the program; AI is not the program — unless the product's declared job *is* runtime
> AI, and then only behind the Z3 sandbox." Compile-time AI is the line for the generator; the
> Z3 sandbox is the line for the product.

This document specifies the **generator lattice**. The product architecture per archetype is
specified in sibling Section 2 (Archetypes, [03-archetypes-MODEL.md](./03-archetypes-MODEL.md)
+ [03-archetypes.md](./03-archetypes.md)); here we define only the seam contracts the
generator must emit (§6) and the reproducibility tiers it must honor (§5, D3).

---

## 1. The value stream (control flow, left → right)

The studio is a **pipeline**, not an agent. One spec enters; one hash-bound ProofPacket and a
runnable app tree exit. The LLM is consulted at exactly one stage.

```
                            ┌─────────────── COMPILE-TIME (LLM allowed, once per slot) ────────────────┐
 INTENT                     │                                                                          │
 (spec text / spec.json)    ▼                                                                          ▼
      │            ┌──────────────┐   ┌──────────────────┐   ┌────────────┐   ┌──────────┐   ┌──────────────┐   ┌───────────┐
      └──────────► │ 1. SPEC      │──►│ 2. DETERMINISTIC │──►│ 3. AI      │──►│ 4. VERIFY│──►│ 5. ASSEMBLE  │──►│ 6. PROOF  │
                   │   COMPILE    │   │    SKELETON      │   │    SLOTS   │   │   GATE   │   │   + EMIT     │   │   SEAL    │
                   └──────────────┘   └──────────────────┘   └────────────┘   └──────────┘   └──────────────┘   └───────────┘
                   spec → typed IR    IR → byte-identical     fill holes in    static→type→   merge skeleton+   hash-bind
                   (Pydantic model)   file tree (Jinja/AST)   pre-cut template  sandbox-exec→  slots into app    every gate +
                   (archetype+owner)  ZERO model calls        slots (cached)    golden+property tree + manifests artifacts
                                                                                ▲ HARD ASYMMETRY: AI verifier may only
                                                                                  DOWNGRADE a deterministic pass, never
                                                                                  UPGRADE a deterministic fail (FORK-2)
```

> **AUTO.** Stages 1, 2, 4, 5, 6 are **pure deterministic functions** of their inputs (same
> input → byte-identical output). Stage 3 is the *only* probabilistic stage, and it is bounded
> by cached completions (`FORK-2`, D3) so that on replay it too is byte-stable. The product's
> own **Z3 runtime-AI feature** (D4) — present when the archetype is A2_AI_PRODUCT or an A1/A3/A4
> with the AI capability flag on — is *generated* deterministically here (the sandbox/cache/
> fail-closed scaffold is Z1 template text); the runtime model calls happen in the *deployed app*,
> never in this pipeline.

### 1.1 Stage definitions

| # | Stage | Input | Output | Det? | Maps to existing code |
|---|-------|-------|--------|------|-----------------------|
| 1 | **Spec Compile** | spec text or `spec.json` | typed `AppSpec` IR (frozen, carries `archetype` + `owner`) | **YES** | `agents/spec_parser.py` → grows into `spec/compiler.py` |
| 2 | **Deterministic Skeleton** | `AppSpec` IR + archetype | byte-identical file tree (no slots filled) | **YES** | `agents/scaffold_generator.py` + `templates/*.j2` + new AST layer |
| 3 | **AI Slots** | skeleton + slot contracts | filled slot bodies (cached completions) | **NO** (cache-stable) | *new* `slots/` package |
| 4 | **Verify Gate** | filled tree | pass/fail per gate + downgrades | **YES** | *new* `verify/` package (regression suite is the seed) |
| 5 | **Assemble + Emit** | verified tree | final app dir + deploy/CI manifests | **YES** | `route_builder` + `readme_writer` + `deploy_advisor` + new manifest emitters |
| 6 | **Proof Seal** | tree + gate results | hash-bound ProofPacket | **YES** | `determinism.artifact_tree_sha256` + `runtime/run_envelope.yaml` + new sealer |

> **DRAFT.** The current code collapses stages 1→2→5 into one straight `AppStudio.execute()`
> with no stage-3 AI slots and no stage-4 verify gate (it has an *optional* `vite build`, not a
> gate). The spec below defines the layers each of these grows into. The growth is **additive**:
> the `Studio` base contract (`base.py`), the determinism hash, and the Jinja templates are kept
> as-is and wrapped, not rewritten.

### 1.2 The HARD ASYMMETRY (the safety rail)

> **AUTO (decision, not a cited result — `FORK-2`).** At Stage 4 the deterministic verifiers
> (typecheck, lint, schema-conformance, golden e2e, OpenAPI-client compile) produce the
> *binding* verdict. An AI reviewer may run *alongside* and may **flag/downgrade** a passing
> result to "needs human review", but it can **never flip a deterministic FAIL to PASS**. The
> control flow is monotone-down: `verdict = det_verdict AND (NOT ai_veto)`. This is the single
> most important rule in the lattice — it is why the generator is robust even where the output
> used AI. Encoded as a one-directional lattice join, not a free-form agent decision. The data
> form of this asymmetry — that no event/field can flip a det FAIL to PASS — is carried in the
> canonical event stream (`proof.check_result`, [EVENT-SCHEMA.md](./EVENT-SCHEMA.md) §4.5).

---

## 2. The layered lattice (the static view, top → bottom)

The value stream is the *control* flow; the lattice is the *dependency* flow. Lower layers
never import upper layers. Each layer is a Python package under `app_studio/`.

```
 ┌──────────────────────────────────────────────────────────────────────────────┐
 │ L7  SURFACE / SPECTATOR        Tauri shell · typed event stream · Monaco panes │  ← V1 read-only (FORK-3)
 ├──────────────────────────────────────────────────────────────────────────────┤
 │ L6  ORCHESTRATION              run() · pipeline driver · run-envelope · gates  │  ← studio.py grows here
 ├──────────────────────────────────────────────────────────────────────────────┤
 │ L5  PROOF & REPRODUCIBILITY    artifact hash · cached completions · ProofPacket│  ← determinism.py grows here
 ├──────────────────────────────────────────────────────────────────────────────┤
 │ L4  VERIFY                     static · typecheck · sandbox-exec · golden · k6 │  ← regression/ grows here
 ├──────────────────────────────────────────────────────────────────────────────┤
 │ L3  GENERATE  ┌───────────── deterministic ──────────────┬──── probabilistic ─┤
 │               │ skeleton (Jinja/AST) · schema-first seam  │  AI-slot filler    │  ← agents/ + templates/ + slots/
 ├───────────────┴───────────────────────────────────────────┴────────────────────┤
 │ L2  ARCHETYPE TEMPLATES   A1_BACKEND · A2_AI_PRODUCT · A3_AUTOMATION · A4_SAAS  │  ← templates/<archetype>/ (× owner)
 ├──────────────────────────────────────────────────────────────────────────────┤
 │ L1  CONTRACTS / IR             AppSpec · SlotContract · ToolCall · ArchetypeDef │  ← contracts/ + spec/
 ├──────────────────────────────────────────────────────────────────────────────┤
 │ L0  SUBSTRATE                  Studio base · run envelope · FS/process sandbox  │  ← base.py (kept as-is)
 └──────────────────────────────────────────────────────────────────────────────┘
```

> **AUTO — Dependency rule.** Imports point strictly **downward**. `L3` may import `L2`, `L1`,
> `L0`; it may **not** import `L4`/`L5`/`L6`. The LLM client is reachable from **L3's
> probabilistic sub-cell only**; static import-linting (a Stage-4 gate, §4) enforces that no
> other layer imports it. This makes the Prime Invariant *mechanically* checkable, not a
> convention.

> **AUTO — L2 is keyed by `(archetype, owner)`.** Each archetype owns one template set; the
> `owner` flag is a deterministic config switch *inside* that set (white-label theming /
> multi-tenant data layer / per-tenant isolation rendered when `owner == client`), **not** a
> separate template tree. This is the lattice realization of D7's "build-for-a-client is a
> switch, not a rebuild." A2_AI_PRODUCT's template set additionally renders the Z3 sandboxed-AI
> service scaffold (the same scaffold A1/A3/A4 render when their AI capability flag is on).

### 2.1 Layer responsibilities

| Layer | Owns | Determinism | Never does |
|-------|------|-------------|------------|
| **L0 Substrate** | `Studio.run()` envelope, error-to-`StudioOutput` wrapping, FS/process sandbox root | pure | business logic |
| **L1 Contracts/IR** | `AppSpec` (incl. `archetype`+`owner`), `SlotContract`, `ArchetypeDef`, `ToolCall` (frozen pydantic) | pure | I/O, rendering |
| **L2 Archetype templates** | one template set per archetype (Jinja + AST recipes), owner-flag rendered within | pure data | call the LLM |
| **L3 Generate** | skeleton render (det) + slot fill (prob) | det floor / prob roof | let prob touch structure/wiring/schema |
| **L4 Verify** | static-scan, typecheck, lint, sandbox-exec, golden, property, k6, import-lint | pure (verdicts) | mutate the artifact |
| **L5 Proof/Repro** | `artifact_tree_sha256`, cached-completion store, ProofPacket sealer | pure | re-roll the LLM on a patch (AI-free patch lane) |
| **L6 Orchestration** | drive 1→6, emit run-envelope + typed event stream, enforce gate AND-logic | pure (given cache) | render UI |
| **L7 Surface** | render the typed event stream; **read-only in V1** | n/a (spectator) | steer the run (Phase-2) |

> **FLAG — L7 surface kit.** `FORK-3` flags that no existing tool renders RIG's
> "decision-provenance / expertise" moat well, and that the React AI-surface kits (CopilotKit /
> assistant-ui / AI-Elements) are competitors — **pick exactly one**, and only after a throwaway
> expertise-rendering prototype + Mike's taste check. L7 is **deliberately the last build phase
> (P7)** in the decisions-log build order; this section does not pick the kit. Escalate at the
> Section-6 (Visual Shell, [06-visual-shell.md](./06-visual-shell.md)) spec. The events L7 folds
> are defined once in [EVENT-SCHEMA.md](./EVENT-SCHEMA.md); L7 defines no new event `kind`.

---

## 3. The generate/operate split (the moat)

> **AUTO (carried, locked — decisions-log).** The generate/operate split is the moat. They are
> two **separate lanes** with separate verbs, separate determinism contracts, and a **frozen
> spec as the only artifact that crosses between them**.

```
   GENERATE LANE  (build the app, once)              OPERATE LANE  (run/maintain it, forever)
   ─────────────────────────────────────             ────────────────────────────────────────
   verb:  build / generate                           verb:  arm / patch / migrate / rollback
   input: spec.json (archetype + owner)              input: frozen spec + the built artifact
   LLM:   allowed (Stage 3 only, cached)             LLM:   FORBIDDEN (AI-free patch lane, FORK-2/KPI-bar)
   output: app tree + ProofPacket + FROZEN SPEC ───► consumed read-only by operate
   det:   byte tiers (D3)                            det:   CVE bumps / migrations NEVER re-roll the model
```

- **AUTO.** The **frozen spec** (the Stage-1 IR serialized + the cached-completion keys for every
  AI slot) is the hinge. Re-running `generate` against the same frozen spec reproduces the app
  byte-for-byte (det tiers, §5). The operate lane *only ever reads* the frozen spec; it never
  asks the model anything (`FORK-2`: "CVE bumps never re-roll the LLM"). **Note:** the operate
  lane's "no LLM" rule is about the *generator's* patch path — it is orthogonal to a generated
  A2_AI_PRODUCT app making Z3 runtime model calls *as its product feature* (D4); those are the
  deployed app's runtime, not the operate lane.
- **DRAFT.** V1 ships the **generate lane** end-to-end and a **dormant operate lane + `arm`
  verb** (decisions-log P5). The patch/migrate/rollback verbs are scaffolded against the
  frozen-spec contract in V1 and activated post-A2_AI_PRODUCT. Section 4 (Operate) specs the
  verbs.
- **AUTO — V1 = spectator + deterministic replay** (carried, locked). The surface (L7) *watches*
  a generate run and can *replay* it from the frozen spec deterministically. No steering. Every
  steering affordance is a determinism hole (`FORK-3` one-way door); steering is Phase-2, gated
  on "does the steered run still produce a frozen, replayable spec?".

---

## 4. The polyglot seam — Python(FastAPI) + TS(Next) + OpenAPI (D2)

This is the load-bearing architectural decision (D2) and the spine of **A1_BACKEND-first**. The
generator is **Python**; the products it emits are **polyglot**; the **OpenAPI schema is the
deterministic boundary** between the two halves of every generated app.

```
            THE GENERATOR (always Python)
            ─────────────────────────────
            app_studio/ (this package)  — Jinja/AST templating, no framework coupling (D5)
                       │ emits ▼
   ┌───────────────────────────────────────────────────────────────────────────┐
   │                       A GENERATED APP (polyglot product)                   │
   │                                                                            │
   │   backend/  (Python · FastAPI)            frontend/  (TS · Next.js)        │
   │   ┌─────────────────────────┐             ┌──────────────────────────┐     │
   │   │ Pydantic models         │             │ React Server/Client comps │     │
   │   │ FastAPI routes          │             │ pages / app router        │     │
   │   │ SQLModel/Alembic migr.  │             │ TanStack Query data layer │     │
   │   └───────────┬─────────────┘             └────────────▲─────────────┘     │
   │               │ FastAPI EMITS                          │ CONSUMES          │
   │               ▼                                        │                   │
   │        ┌──────────────────── openapi.json ────────────┘                   │
   │        │  (the deterministic seam — schema-first, single source of truth) │
   │        │  generated TS client (openapi-typescript / orval) — Stage 2,     │
   │        │  fully deterministic: no LLM ever touches the type boundary      │
   │        └──────────────────────────────────────────────────────────────────┘
   └───────────────────────────────────────────────────────────────────────────┘
```

### 4.1 Seam rules

- **AUTO (D2 / `FORK-2`).** `openapi.json` is **generated from FastAPI's own schema export**, not
  hand-authored. The TS client is **generated from `openapi.json`** by a deterministic tool
  (`openapi-typescript` or `orval`) at Stage 2. The frontend imports only the generated client →
  the type boundary is machine-checked, and **the LLM never authors a cross-language type**
  (`FORK-2`: "schema-first data/API/type layer = single source of truth").
- **AUTO.** Because the seam is a generated artifact, a Stage-4 gate can assert
  `regenerate(openapi.json) == committed openapi.json` and `tsc --noEmit` on the client → drift
  between the two halves becomes a **build failure**, not a runtime 500.
- **AUTO (D2).** The seam **isolates the frontend** — D2 is "PARTIAL reversible: seam isolates
  frontend". If the TS/Next choice changes, only L2's frontend-bearing archetype templates
  (A4_SAAS, A3_AUTOMATION control UI, A2_AI_PRODUCT chat UI) change; the Python generator and the
  A1_BACKEND templates are untouched.
- **DRAFT — the spine + skin decomposition, corrected to D7.** **A1_BACKEND (the FastAPI
  API/service substrate) is load-bearing and builds first** (INTENT, decisions-log P2). The other
  three archetypes are **A1_BACKEND + an archetype-specific layer over the same seam**:
  - **A4_SAAS** = A1_BACKEND + a Next/TS frontend skin + own-Stripe billing (D1) + multi-tenant
    data layer.
  - **A3_AUTOMATION** = A1_BACKEND + job/queue/worker + connector framework + a control UI.
  - **A2_AI_PRODUCT** = A1_BACKEND + a **sandboxed Z3 AI service layer** (cache-fronted,
    rate-limited, fail-closed — D4) + an eval harness + a chat/RAG/agent UI. **A2_AI_PRODUCT is
    NOT "A1 + a frontend skin"** — it adds a *runtime AI service*, a structurally different
    layer; this is the breach the dead FORK-1 lettering hid (MF-1c) and is corrected here.

    The `owner: client` flag adds white-label theming + multi-tenancy + per-tenant isolation on
    top of *any* of the four, as a deterministic rendering switch (§2). *Confirm the
    per-archetype skeleton/slot/golden detail in Section 2
    ([03-archetypes.md](./03-archetypes.md)), re-mapped to these four canonical types.*

### 4.2 No framework coupling (D5)

> **AUTO (D5).** We **copy OSS patterns into RIG-owned deterministic templates** (Jinja/AST). The
> OSS spines (`fastapi/full-stack-fastapi-template` patterns for the A1_BACKEND substrate, etc.,
> `FORK-1`) are **vendored reference**, read at template-authoring time — they are *not* runtime
> dependencies of the generator and the studio does **not** "generate into" Wasp/Encore (pre-1.0 /
> paid-platform coupling, D5). The generator's output is plain FastAPI + plain Next; nothing in
> the lattice binds to a meta-framework.

> **DRAFT — forking inverts maintenance (`FORK-1`).** Copying patterns means RIG owns the
> CVE/upgrade liability of the copied deterministic spine with no upstream auto-update — the
> dominant unmodeled KPI-2 cost. The **AI-free patch lane** (L5/operate) is the architectural
> answer: CVE bumps are deterministic dependency edits, never model re-rolls. *Quantify the
> liability in Section 5 (Reproducibility/Ops).*

---

## 5. Tiered reproducibility wired into the lattice (D3)

D3 is **tiered**, and the tiers map cleanly onto the layers. The artifact hash
(`determinism.artifact_tree_sha256`, already built) is the byte-tier proof; the cached-completion
store is the AI-tier proof.

| Tier | Covers | Layers | Binding proof | Status |
|------|--------|--------|---------------|--------|
| **T1 byte-identical** | frontend + backend templates + generated OpenAPI client + manifests | L2, L3-det, L5 | `artifact_tree_sha256` equal across runs/dirs | **built** (`determinism.py`) |
| **T2 cache-stable** | AI-authored slot bodies | L3-prob | `key = sha256(prompt+model+params)` → replay cached completion, don't re-roll | *new* L5 cache store |
| **T2′ behavioral** | what the AI slot *does* | L4 | property contracts + golden e2e + mutation-testing gate | *new* L4 gates |

- **AUTO (D3).** "Done = T1 byte-equal AND T2 cache-stable AND T2′ property-green", hash-bound
  into the ProofPacket. The existing `studio.py` already computes `artifact_sha256` and
  correctly notes it — **not** the `StudioOutput.output_hash` envelope — is the canonical
  determinism signal (envelope hash includes `job_id`/timing and is intentionally non-repro).
  The lattice keeps that distinction.
- **AUTO (`FORK-2` red-team).** Byte-determinism of the AI slice is **available** on RIG's pinned
  local fleet (batch-invariant kernels, Thinking Machines Sep-2025) — not impossible. But the
  **floor that V1 ships is the cache-store** (T2): we do not *depend* on bit-identical inference;
  we record the completion and replay it. Bit-identical inference is an optimization, not a
  requirement.
- **AUTO — Z3 runtime AI is out of the generator's repro tiers.** The A2_AI_PRODUCT (and AI-flag)
  runtime model calls (D4/Z3) are the *deployed app's* runtime, fronted by the app's own cache +
  fail-closed SLO; they are **not** part of the generator's T1/T2/T2′ tiers. The generator
  reproduces the *scaffold* of the AI service byte-identically (Z1); the app's live AI calls have
  their own product-level SLO. This keeps KPI-1 ("the generator is reproducible") honest and
  separate from the product's runtime behavior.
- **FLAG — vacuously-green risk (`FORK-1`/KPI-bar miss #5).** AI writes the slot **and** its
  tests → tests can pass vacuously. The lattice mitigates with a **mutation-testing gate** at L4
  (kill-rate threshold) + a **known-bad canary fixture** the verifier must reject. *Threshold and
  canary set are specified in Section 5; flagged here because they gate whether T2′ is real.*

---

## 6. Data & control flow — the contracts that move between layers

Three typed artifacts cross layer boundaries. All are frozen pydantic models in L1 (`extra=
"forbid"`, like the existing `ToolCall`).

```
 spec text ──[L3 spec compile]──► AppSpec (IR) ──┬─[L2 archetype]──► ArchetypeDef
   { archetype, owner, schema }                  │
                                                  └─[L3 skeleton]──► file tree (det)
                                                                           │
   SlotContract  ◄──[cut from template holes]─────────────────────────────┘
       │  { slot_id, signature, type-contract, property-tests, golden-fixtures, prompt-template }
       ▼
   [L3 prob fill] ──► SlotFill { slot_id, body, completion_key } ──[L5 cache]──► cached completion
       │
       ▼
   [L4 verify] ──► GateResult[] { gate_id, verdict, evidence_hash, downgrade? }
       │  (AND-folded; AI may only downgrade — §1.2)
       ▼
   [L6 assemble] ──► AppArtifact (dir) + FrozenSpec
       │
       ▼
   [L5 seal] ──► ProofPacket { artifact_sha256, gate_results, frozen_spec_ref, run_id, hash-bound }
```

> **AUTO — the typed event stream is the runtime trace of this flow.** As L6 drives stages 1→6 it
> emits an **append-only typed event log** whose vocabulary is defined **once and canonically** in
> [EVENT-SCHEMA.md](./EVENT-SCHEMA.md) (five dotted families: `run.* · node.* · node.code.* ·
> decision.* · proof.*`). `GateResult` is **carried verbatim** inside `proof.check_result`
> (EVENT-SCHEMA §4.5); the ProofPacket seal is the `run.sealed` / `proof.packet_seal` event. The
> three contracts below (`GateResult`, `ProofPacket`) are the *typed objects*; their *streamed*
> form is the canonical event schema — **this section defines neither event `kind` nor envelope;
> it references EVENT-SCHEMA.md** (MF-2).

### 6.1 Contract definitions

| Contract | Layer | Frozen? | Key fields | Existing seed |
|----------|-------|---------|------------|---------------|
| `AppSpec` | L1 | yes | name, **archetype** (`A1_BACKEND`/`A2_AI_PRODUCT`/`A3_AUTOMATION`/`A4_SAAS`), **owner** (`RIG-internal`/`client`), pages, components, integrations, schema, spec_hash | `agents/spec_parser.py:AppSpec` |
| `ArchetypeDef` | L1 | yes | `archetype_id` (one of the canonical four), `template_set`, `det_layers`, `slot_catalog`, `ai_capability` (bool; always true for A2_AI_PRODUCT, opt-in flag for A1/A3/A4) | *new* |
| `SlotContract` | L1 | yes | slot_id, signature, type_contract, property_tests, golden_fixtures, prompt_template | *new* |
| `SlotFill` | L1 | yes | slot_id, body, completion_key (= sha256(prompt+model+params)) | *new* |
| `GateResult` | L1 | yes | gate_id, verdict (pass/fail/downgrade), evidence_hash, `bound_to` | regression `TestResult` (seed); canonical shape in [04-proof-kpi-gates.md](./04-proof-kpi-gates.md), streamed via [EVENT-SCHEMA.md](./EVENT-SCHEMA.md) §4.5 |
| `ProofPacket` | L1 | yes | artifact_sha256, gate_results[], frozen_spec_ref, run_id, packet_sha256 (hash-bound seal) | `run_envelope.yaml` + `seal_proofpacket` node (seed) |

> **AUTO — the `archetype` + `owner` pair is the routing key.** `AppSpec.archetype` selects the L2
> template set; `AppSpec.owner` switches the white-label/multi-tenant rendering inside it; together
> they are the single branch point every downstream layer keys off (the gate-applicability matrix
> in `04`, the build phase in `07`, the lens labels in `06`). MODEL ([03-archetypes-MODEL.md](./03-archetypes-MODEL.md))
> is the canonical definition of both fields; this lattice consumes them, does not redefine them.

> **AUTO.** The **completion_key** in `SlotFill` is the entire T2 reproducibility mechanism: it
> is the cache lookup, the replay token, and the thing the ProofPacket hash-binds so a reviewer
> can prove "this AI body came from this exact prompt+model+params and was not re-rolled".

> **DRAFT.** `AppSpec` today carries frontend-only fields (`pages`, `components`, `theme`) and **no
> `archetype`/`owner` field**. The spec extends it with (a) the **canonical `archetype` enum** +
> the orthogonal **`owner` flag** (D7 — "build-for-a-client is a switch, not a rebuild" has no
> schema field today; this is where it lands), and (b) a **schema block** (entities/fields/
> relations) — the source of the FastAPI Pydantic/SQLModel models, the migrations, and the OpenAPI
> seam (§4). These are the single biggest L1 change and they are what makes A1_BACKEND-first
> possible. *Enum + owner field freeze and schema-block grammar are specified in Section 2
> ([03-archetypes-MODEL.md](./03-archetypes-MODEL.md) / [05-contracts-schema.md](./05-contracts-schema.md)).*

---

## 7. How the existing `app_studio/` package grows into this

The growth is **additive and back-compatible**. The current single-tier Vite/TS scaffold runner
becomes the A4_SAAS *frontend* template (the broadest CRUD frontend), and the A1_BACKEND FastAPI
tier is added **beneath every archetype** (it is the substrate). Nothing in `base.py`,
`determinism.py`, or the `templates/*.j2` Jinja set is thrown away.

### 7.1 Target package map (lattice → directories)

```
app_studio/
├── base.py                     L0  KEEP — Studio contract, StudioOutput envelope (unchanged)
├── studio.py                   L6  GROW — becomes the pipeline DRIVER (stages 1→6) + event emitter, not a monolith
├── determinism.py              L5  KEEP+GROW — artifact_tree_sha256 stays; add canonical seal helpers
├── cli.py / __main__.py        L6  GROW — add `generate` / `arm` (operate) verbs alongside `build`
│
├── spec/                       L1+L3  NEW — promote spec_parser into a compiler
│   ├── ir.py                       AppSpec + archetype/owner enum + schema block (frozen) — extends agents/spec_parser:AppSpec
│   └── compiler.py                 spec text/json → IR (wraps existing keyword/regex parser)
│
├── contracts/                  L1  GROW — ToolCall stays; add ArchetypeDef, SlotContract, SlotFill, GateResult, ProofPacket
│   └── tool_registry.py            KEEP (already frozen pydantic, extra="forbid")
│
├── runtime/                    L6  GROW — event emission spine
│   ├── events.py                   NEW — the Pydantic event models per EVENT-SCHEMA.md (single home; supersedes any inline copy)
│   ├── event_sink.py               NEW — append-only JSONL writer (runs/<run_id>/events.jsonl)
│   └── run_envelope.yaml           KEEP — already the run-envelope schema
│
├── templates/                  L2  REORG — split flat templates into per-archetype sets (× owner-flag rendering)
│   ├── a1_backend/                 NEW — FastAPI API/service substrate (BUILD FIRST; A2/A3/A4 sit on it)
│   │   └── *.j2                       models/routes/migrations/auth/openapi/docker/ci templates
│   ├── a4_saas/                    A4 frontend = TODAY's vite/ts templates, re-homed; + own-Stripe billing (D1) + multi-tenant layer
│   │   └── *.j2                       app.tsx.j2, component.tsx.j2, route.tsx.j2, ... (existing, moved)
│   ├── a3_automation/              NEW — job/queue/worker + connector framework + control-UI templates
│   └── a2_ai_product/              NEW — sandboxed Z3 AI service scaffold (cache/rate-limit/fail-closed) + eval harness + chat/RAG/agent UI
│
├── agents/                     L3  REFRAME — these become deterministic GENERATORS (not "agents")
│   ├── scaffold_generator.py       KEEP — the L3-det skeleton renderer (Jinja)
│   ├── route_builder.py            KEEP — L3-det
│   ├── component_emitter.py        KEEP — L3-det
│   ├── readme_writer.py            KEEP — L5/L6 manifest emitter
│   └── deploy_advisor.py           GROW — emits the GOLDEN deploy path + CI manifest (KPI-bar)
│
├── slots/                      L3-prob  NEW — the ONLY package that may import the LLM client
│   ├── filler.py                   fills SlotContract holes; writes SlotFill
│   └── cache.py → L5               cached-completion store (T2 reproducibility)
│
├── verify/                     L4  NEW — promote regression/ into the verify gate
│   ├── gates.py                    static · typecheck · lint · sandbox-exec · golden · property · k6 · import-lint
│   └── (regression/run_all.py is the seed; real_tests honesty model carries forward)
│
├── proof/                      L5  NEW — ProofPacket sealer (uses determinism.py + run_envelope)
│   └── sealer.py                   AND-folds GateResults, hash-binds, writes ProofPacket (seals the event log → run.sealed)
│
├── operate/                    OPERATE LANE  NEW (dormant in V1, P5)
│   └── arm.py                      `arm` verb + AI-free patch/migrate/rollback against frozen spec
│
└── workflows/main.yaml         L6  KEEP+GROW — already encodes spec→scaffold→proof→approval gate
```

### 7.2 The migration in three back-compatible moves

1. **AUTO — wrap, don't rewrite.** `AppStudio.execute()` (today a linear parse→scaffold→route→
   readme) is refactored to *call* discrete stage functions (`spec.compiler.compile`,
   `generate.skeleton`, `slots.filler.fill`, `verify.gates.run`, `proof.sealer.seal`) and to
   **emit the canonical event stream** ([EVENT-SCHEMA.md](./EVENT-SCHEMA.md)) as it goes. The
   external `Studio.run()` envelope and JSON output keys are preserved → existing callers
   (`workflows/main.yaml`, `regression/run_all.py`) keep working.
2. **AUTO — A1_BACKEND lands beneath every archetype.** The current Vite/TS output becomes
   `templates/a4_saas/` (the broadest CRUD frontend). `templates/a1_backend/` is added **first**
   (P2) as the standalone FastAPI substrate; A4_SAAS / A3_AUTOMATION / A2_AI_PRODUCT then consume
   A1_BACKEND's backend tier over the OpenAPI seam (§4). The artifact hash already spans the whole
   tree, so adding a `backend/` dir is automatically covered by T1.
3. **DRAFT — verify gate replaces "optional vite build".** Today Stage-4 is an *optional*
   `vite build` (graceful failure). It becomes a **mandatory AND-folded gate set** (L4): the
   KPI-bar's ephemeral-env gate, k6 load gate, and golden e2e are hard-fails (`FORK`/KPI-bar).
   The `regression/run_all.py` honesty model (`real_tests` vs `stub`, `MIN_REAL_TESTS`) is the
   exact seed for the "no vacuous green" discipline at L4.

> **AUTO.** The C1 invariant already enforced in `studio.py` (`run_npm` off by default → "the
> generation path must make zero outward calls") **is the Prime Invariant in miniature** and
> carries forward unchanged: Stage 2/5 emit; network egress (npm install) is opt-in and lives
> outside the deterministic floor.

---

## 8. Open decisions raised by this section (feed Step Q re-question)

| # | Item | Tag | Owner section | Why it matters |
|---|------|-----|---------------|----------------|
| 1 | L7 surface kit (CopilotKit / assistant-ui / AI-Elements — pick one) | **FLAG** | §2.1, Section 6 (Visual Shell) | `FORK-3`: moat under-validated; needs prototype + Mike taste check before any shell spend |
| 2 | `AppSpec` schema-block grammar (entities/fields/relations) | **DRAFT** | §6.1, Section 2 (Archetypes) | the L1 change that makes A1_BACKEND-first + the OpenAPI seam possible |
| 3 | Per-archetype "A4/A3/A2 = A1_BACKEND + archetype layer" decomposition | **DRAFT** | §4.1, Section 2 | A2_AI_PRODUCT adds a runtime AI *service* (not a skin) — if that layering is wrong, build order changes |
| 4 | A2_AI_PRODUCT Z3 sandbox sub-architecture (cache/rate-limit/fail-closed SLO) | **DRAFT** | §4.1/§5, Section 2 | the first-class AI-product archetype injected by D7; its runtime-AI scaffold must be specced before P4 builds A2 |
| 5 | Mutation-test kill-rate threshold + canary fixture set | **FLAG** | §5, Section 5 (Repro/Ops) | gates whether T2′ behavioral reproducibility is real or vacuous |
| 6 | CVE/upgrade liability of copied OSS (KPI-2, unmodeled) | **DRAFT** | §4.2, Section 5 | the AI-free patch lane is the answer but the cost is unquantified |

> **AUTO.** None of these block writing the rest of the Spec. Items 2, 3, and 4 are resolved in the
> Archetypes section; items 1, 5, 6 escalate to their named sections and ultimately to the
> Step-Q re-question / Mike gate per IQRSQPI law #2 ("no DRAFT silently becomes a decision").

---

*Section 1 of the Spec (Step S) · 2026-06-04 · re-authored to the D7 canonical archetype set
(A1_BACKEND · A2_AI_PRODUCT · A3_AUTOMATION · A4_SAAS × owner) — MASTER-SPEC MF-1 for `01`.
Consumes Round-1 forks + D1–D7 (locked, not relitigated). Event vocabulary referenced from
[EVENT-SCHEMA.md](./EVENT-SCHEMA.md) (MF-2), never redefined here. Sibling sections:
2 Archetypes ([03-archetypes-MODEL.md](./03-archetypes-MODEL.md) + [03-archetypes.md](./03-archetypes.md)) ·
[02 Det/Prob Boundary](./02-det-prob-boundary.md) · [04 Proof & KPI Gates](./04-proof-kpi-gates.md) ·
[05 Contracts & Schema](./05-contracts-schema.md) · [06 Visual Shell](./06-visual-shell.md) ·
[07 Build Plan](./07-build-plan.md). Tags: AUTO/DRAFT/FLAG per line.*
