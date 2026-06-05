# 02 — Deterministic / Probabilistic Boundary (Engineering Spec, Step S)

Run under [../../process/IQRSQPI-ENGINEERING.md](../../process/IQRSQPI-ENGINEERING.md)
for [../../process/INTENT.md](../../process/INTENT.md). This section operationalizes
**FORK-2** ([../01-Q-R-round1.md](../01-Q-R-round1.md) §"FORK-2 — Det/Prob line") and
decisions **D2/D3/D4/D5** ([../decisions-log.md](../decisions-log.md)) into a buildable,
testable boundary. It is the single most load-bearing section of the spec: it is what
makes the difference between "vibe-coded" (INTENT explicitly rejects this) and "robust
generator + robust output."

Every line is tagged **AUTO** (settled, derived directly from a locked decision or
existing code), **DRAFT** (a concrete proposal that needs Mike's eyeball but is internally
consistent), or **FLAG** (a genuine open call escalated to the Quality gate).

> Cited research claims reference [../01-Q-R-round1.md](../01-Q-R-round1.md). Per that
> round's integrity flags, **all unaudited numbers are treated as suspect and are not
> reproduced here.** Where a number would be load-bearing, this spec states a *mechanism*
> and a *measurable gate*, not a borrowed benchmark figure.

---

## 0. The one-paragraph law

**AUTO** — The LLM is a **compile-time tool, never a runtime dependency, and never part of
the generator's own control or verification path.** A generated artifact, once produced,
runs with **zero model calls** (D4 carves the one explicit exception: an opt-in,
sandboxed, cache-fronted, fail-closed *product feature*, never the generator). Everything
the generator does *to decide what to build, how to wire it, and whether it passed* is
deterministic code (Python/Jinja/AST). The LLM is allowed to author the *contents* of a
small number of pre-shaped, pre-typed holes — and even those contents are frozen,
content-addressed, and re-verified before they count.

This is directly enforceable against the current code: `app_studio/spec_parser.py`,
`scaffold_generator.py`, `component_emitter.py`, `route_builder.py`, and `determinism.py`
contain **no LLM call today** — Phase 0 is already on the deterministic floor. This spec
defines the rules for *adding* AI without crossing the floor.

---

## 1. The four zones (where AI is allowed vs forbidden)

**AUTO.** Every unit of generation work is classified into exactly one zone. The zone is a
declared property of the generation step, checked statically (§7), not a runtime
discretion.

| Zone | Name | AI allowed? | Examples (real paths) | Enforcement |
|---|---|---|---|---|
| **Z0** | **Generator core / control / verification** | **FORBIDDEN — hard** | `app_studio/studio.py` pipeline, `determinism.py`, the verification gate (§6), schema codegen (§3), the tool registry `contracts/tool_registry.py`, the spec parser | Static scan: no model-client import reachable from these modules (§7.1). CI fails on violation. |
| **Z1** | **Deterministic templates / structure** | **FORBIDDEN** (templates are RIG-owned, byte-stable) | `app_studio/templates/*.j2`, route wiring, `package.json`, migrations, CI/CD manifests, OpenAPI→TS client | Byte-identical reproduction (§5, Tier 1). AI cannot edit a template; it can only fill a declared slot inside a rendered file. |
| **Z2** | **Narrow business-logic slots** | **ALLOWED — the only place** | a single typed function body (~20–50 LOC) inside a pre-rendered, pre-typed template hole (e.g. a FastAPI route handler body, a pricing calc, a data transform) | Cached-completion (§4) + property contracts (§5, Tier 2) + verification gate (§6). |
| **Z3** | **Runtime-AI product feature** | **ALLOWED, opt-in only** (D4) | an archetype's "intelligence engine" feature calling an LLM *at the artifact's runtime* | Sandboxed, cache-fronted, rate-limited, **fail-closed**, own SLO. **Never** in Z0/Z1/Z2 paths. Out of scope for this section beyond the no-cross-contamination rule. |

**The single rule that ties them together (AUTO):** AI authorship is permitted **only in
Z2**, and a Z2 slot is a *hole inside Z1 structure that Z0 verifies*. AI never decides the
shape of the hole, never decides whether the hole's contents pass, and never touches Z0/Z1.

**DRAFT — slot budget.** A V1 archetype caps AI-authored code at a declared fraction of
total LOC. Proposed cap: **≤ 30% of generated LOC** per archetype, matching the
FORK-1 "70-85% deterministic spine" finding. The cap is **measured and asserted** by the
build (count Z2 LOC / total LOC), not aspirational. A run that exceeds the cap is a hard
fail (it means structure leaked into AI authorship). *Needs Mike's number.*

---

## 2. The Z2 slot contract (what a "hole" actually is)

**DRAFT.** A Z2 slot is not "the LLM writes a file." It is a declared, machine-checkable
record. Proposed schema (lives next to the spec contracts, e.g.
`app_studio/contracts/slot.py`, Pydantic, `extra="forbid"` like the existing
`tool_registry.ToolCall`):

```python
# app_studio/contracts/slot.py  (DRAFT — to build in P1)
from pydantic import BaseModel, ConfigDict

class SlotContract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    slot_id: str                 # stable, content-derived (spec_hash + zone path)
    zone: str = "Z2"             # MUST be Z2; validator rejects anything else
    file_path: str               # the Z1-rendered file this slot lives in
    insertion_anchor: str        # the unique template marker the body replaces
    signature: str               # the EXACT typed signature the body must satisfy
    max_loc: int = 50            # hard ceiling on AI-authored lines
    properties: list[str]        # named property-contract ids (§5 Tier 2) — REQUIRED, non-empty
    allowed_imports: list[str]   # import allowlist; anything else = static-scan fail
    forbidden_calls: list[str]   # e.g. ["os.system","subprocess","eval","open"] for a pure calc slot
```

**Invariants (AUTO, each a test):**
- A slot with `zone != "Z2"` is rejected at contract-validation time. *(test: `test_slot_rejects_non_z2`)*
- A slot with an empty `properties` list is rejected — **no AI body may merge without at
  least one property contract** (§5). *(test: `test_slot_requires_property`)*
- The AI is handed *only* `signature`, `properties`, `allowed_imports`, and a docstring —
  **never** the surrounding Z0/Z1 source. This keeps the model from "helpfully" rewriting
  structure. *(test: `test_slot_prompt_excludes_structure`)*
- The rendered file's `insertion_anchor` is unique; replacing it is an AST/string splice,
  not a free-form file write. *(test: `test_anchor_unique_and_spliceable`)*

---

## 3. Schema-first codegen as the single source of truth

**AUTO (locked by D2).** The data/API/type layer is generated from **one schema**, and that
schema — not prose, not the LLM — is the source of truth for every typed boundary.

- The schema is authored deterministically from the parsed `AppSpec`
  (`app_studio/agents/spec_parser.py` is already the deterministic spec extractor).
- **FastAPI emits the OpenAPI document**; the TS/Next client is **generated from that
  OpenAPI doc** (D2: "FastAPI emits OpenAPI → generated TS client"). The OpenAPI document
  is the **deterministic boundary** between the Python backend and the TS frontend — a
  contract artifact, hashed in Tier 1 (§5).
- Migrations are produced from **schema diffs**, not hand- or AI-written (FORK-2:
  "migrations from schema diffs").

**The hard consequence (AUTO):** because types flow *from* the schema *into* every Z2 slot
signature (§2 `signature`), an AI body that doesn't typecheck against the schema-derived
signature **cannot pass the gate** (§6 step T). The schema is what makes the AI's freedom
bounded: it can write the *body*, but the *shape* is non-negotiable and machine-enforced.

**DRAFT — codegen tool pin.** Backend: FastAPI's built-in OpenAPI. Frontend client:
RIG-owned generator over the OpenAPI doc (D5: copy patterns into RIG-owned templates, do
**not** couple to a framework). The OpenAPI→TS generation is **Z1 deterministic** (same
OpenAPI in → byte-identical client out). *Tool choice for the TS-client emitter to be
pinned in P2; must be byte-deterministic or it is wrapped to be.*

---

## 4. Cached-completion reproducibility (how the AI slice replays)

**AUTO (locked by D3, Tier 2).** AI-authored Z2 bodies are made replayable by
**content-addressed cached completion**, exactly as FORK-2 specifies: "key = prompt + model
+ params → replay, don't re-roll."

**The cache contract (DRAFT — to build as `app_studio/runtime/completion_cache.py`):**

```
cache_key = sha256(
    canonical(prompt) ‖ model_id ‖ canonical(decode_params) ‖ slot.signature ‖ slot.slot_id
)
```

- `canonical(...)` is JSON with `sort_keys=True` (mirrors `base.StudioOutput.hash_payload`
  and `spec_parser.spec_hash`, both already `sort_keys=True` in the codebase — reuse, do
  not reinvent).
- `decode_params` includes `temperature`, `top_p`, `seed`, `max_tokens`, and the stop set.
  For generation, **`temperature=0` and a pinned `seed`** are the default (DRAFT).
- On a **hit**, the body is **replayed from cache** — no model call. On a **miss**, the
  model is called once, the result is **verified (§6) before being written to cache**, and
  only a verified body is cached. **An unverified completion is never cached** (so the
  cache can never replay a known-bad body). *(test: `test_cache_only_stores_verified`)*

**Reproducibility tiers (AUTO, restating D3 precisely):**

| Tier | Scope | Binding guarantee | Proof mechanism |
|---|---|---|---|
| **Tier 1** | Z1 templates + Z0 backend-template + OpenAPI doc + frontend client | **byte-identical** | `determinism.artifact_tree_sha256()` (already implemented) over the deterministic file set |
| **Tier 2** | Z2 AI-authored slots | **cached-completion byte-stable** + **property-tested** | cache replay produces identical bytes; properties (§5) hold |

**FLAG — per-archetype file partition.** Round-1 residual #3 ("byte vs behavioral
reproducibility as the binding KPI-1 definition") is still open: *exactly which files in
each archetype are Tier-1 (hashed) vs Tier-2 (property-tested)* must be enumerated
per-archetype in the archetype spec sections. This section defines the **two tiers and how
each is proved**; the **file-level partition per archetype is escalated** — it is
"make-or-break of the robustness thesis" and should not be guessed here.

**DRAFT — batch-invariant fallback.** FORK-2 notes byte-determinism of the *model output
itself* is available on RIG's pinned local fleet (batch-invariant kernels). V1 does **not
depend on this** — Tier-2 reproducibility is delivered by the **cache** (a hit needs no
model at all), so even a non-deterministic model is contained. Batch-invariant inference is
a *defense in depth* for cache-miss regeneration, not a load-bearing assumption. This keeps
KPI-1 honest even if the kernel claim is over-graded.

---

## 5. Property contracts (the behavioral floor under every AI body)

**AUTO.** Every Z2 slot carries ≥1 **property contract** (§2 invariant). A property contract
is a deterministic, generator-authored predicate over the slot's typed I/O — it is **not**
written by the AI (the AI cannot grade its own homework).

**DRAFT — shape.** Property contracts are property-based tests (Hypothesis for Python Z2
bodies; fast-check for any TS Z2 body) plus, where the type permits, exhaustive/golden
fixtures. Examples of the *kind* of property attached to a slot:

- a pricing-calc slot: `result >= 0`, `monotonic in quantity`, `idempotent`, total never
  exceeds declared cap.
- a data-transform slot: output schema validates against the schema-derived type;
  `len(out) <= len(in)`; no key invented that isn't in the schema.
- a pure slot: the `forbidden_calls` allowlist holds (no `os`, `subprocess`, `eval`,
  network) — enforced by static scan **and** asserted as a property.

**Mutation-testing gate (AUTO — folds in Round-1 residual "mutation-testing gate"):** because
the AI may write *both* a body and (in some flows) its tests, vacuous green is a real risk.
The property suite for each archetype is itself mutation-tested (mutmut/cosmic-ray for
Python); a property suite that does not kill injected mutants is a **build failure**. This
is what stops "AI writes code AND tests → vacuously-green."

---

## 6. The verification gate (the 4-stage pipeline every Z2 body must pass)

**AUTO.** No AI-authored body is written into the artifact, and no completion is cached,
until it passes **all four stages, in order, as a hard AND** (mirrors the KPI-bar "'done' =
hard AND, hash-bound into the ProofPacket"). The gate is **Z0 deterministic code** — the
gate itself contains no LLM.

```
   AI body (candidate, in-memory, NOT yet written)
        │
        ▼
  ┌──────────────┐   fail → REJECT (regenerate ≤N, else FAIL_CLOSED, slot left as
  │ S  static    │            a deterministic stub that returns NotImplemented)
  │   scan       │   • allowed_imports honored • forbidden_calls absent
  └──────┬───────┘   • no Z0/Z1 edit • body within max_loc • no secret literal
         ▼
  ┌──────────────┐   fail → REJECT
  │ T  typecheck │   • mypy/pyright (Py) | tsc (TS) against schema-derived signature
  │   + lint     │   • ruff/eslint clean
  └──────┬───────┘
         ▼
  ┌──────────────┐   fail → REJECT
  │ E  sandboxed │   • run the slot's property suite (§5) + golden fixtures
  │   exec       │   • in an isolated subprocess, no network, CPU/mem/time-boxed
  └──────┬───────┘
         ▼
  ┌──────────────┐   fail → REJECT
  │ G  golden    │   • behavioral compare vs frozen golden outputs for this slot_id
  │   compare    │   • + (artifact-level) the deterministic Tier-1 tree hash unchanged
  └──────┬───────┘
         ▼
   PASS → splice into Z1 file at insertion_anchor → write to completion cache (§4)
        → record provenance event (§9)
```

**AUTO — stage definitions are existing or near-existing:**
- Stage **S/T** map onto the ECC web/python hook stack (ruff, mypy, tsc, eslint) already in
  Mike's rules — reused as gate stages, not just editor hooks.
- Stage **E** runs inside the same subprocess discipline `studio.py` already uses for
  npm/vite (`subprocess.run(..., capture_output=True, timeout=...)`), tightened with no-net
  + rlimits.
- Stage **G** reuses `determinism.artifact_tree_sha256()` for the artifact-level check.

**DRAFT — regenerate budget.** On any stage failure the orchestrator may regenerate the
slot up to **N=3** times (each a fresh cache-miss completion that must itself pass the full
gate). After N failures the slot **fails closed**: the artifact is generated with a
deterministic stub (`raise NotImplementedError("slot <id> failed verification")`) and the
ProofPacket records the slot as `UNFILLED`. **The build still produces a runnable,
honest artifact** — it never ships a body that failed the gate. *N is Mike's number.*

---

## 7. Structural authorization (AI cannot emit an unauthenticated mutation)

**AUTO (FORK-2: "Authorization made structural… so AI *cannot* emit an unauthenticated
mutation").** Authz is not something the AI is trusted to remember in a handler body. It is
a **structural property of the Z1-generated route layer** that holds regardless of what the
AI writes in the Z2 body.

**DRAFT — mechanism (FastAPI-native, D2 backend):**
1. Every mutating route (POST/PUT/PATCH/DELETE) is emitted by the **Z1 route template** with
   an **auth dependency pre-wired** (`Depends(require_auth)` / a router-level dependency on
   the protected `APIRouter`). The AI fills only the *body* of the handler (Z2); it **cannot
   add or remove the dependency** because the dependency lives in Z1 template text the AI
   never receives or edits.
2. A **static gate (Z0)** parses the generated FastAPI app's route table (via the app's own
   `app.routes`, deterministically, no LLM) and asserts: **every mutating route has an auth
   dependency in its dependency chain.** A mutating route without auth = **hard build
   failure** (folds in Round-1 residual "OWASP authz/IDOR gate").
3. The same gate asserts **no Z2 body re-exported a router or registered a route** (that
   would be structure-in-a-slot — caught by §6 stage S "no Z1 edit").

**The testable claim (AUTO):** *There is no input spec for which the generator emits a
mutating endpoint reachable without authentication.* This is provable because route
registration is 100% Z1/Z0 and the structural gate fails the build otherwise.
*(tests: `test_every_mutation_route_has_auth_dependency`,
`test_ai_body_cannot_register_route`, `test_idor_object_scope_enforced_by_template`)*

---

## 8. The HARD ASYMMETRY (the verifier may only downgrade a deterministic pass)

**AUTO (FORK-2 calls this "a decision, not a cited result"; D-line confirms it).** This is the
keystone rule and it is stated as a one-directional lattice:

> **An AI verifier may only DOWNGRADE a deterministic PASS to a fail/needs-review.
> It may NEVER UPGRADE a deterministic FAIL to a pass.**

Truth table the gate enforces (AUTO):

| Deterministic gate (§6) | AI verifier opinion | Final verdict | Rationale |
|---|---|---|---|
| **PASS** | (no AI verifier consulted, or "looks fine") | **PASS** | deterministic truth stands |
| **PASS** | "this looks wrong / risky" | **NEEDS-REVIEW (downgrade)** | AI may flag, cheaply, for a human — never auto-overrides a pass into a silent block, but may quarantine |
| **FAIL** | "looks fine to me" | **FAIL** | **AI opinion is inadmissible to flip a fail** |
| **FAIL** | "yep, broken" | **FAIL** | agreement is irrelevant; deterministic fail is terminal |

**Why this is safe and testable (AUTO):** the deterministic gate (§6) is the only thing that
can *grant* a pass. An AI verifier (if used at all in V1 — see FLAG) is a **monotone
restriction operator**: `final = det_pass AND ai_not_blocking`. It is structurally
impossible for the AI to *create* a pass. Encode it as: the function computing `final`
**never reads the AI signal in the FAIL branch** — there is no code path from `ai_verdict`
to a `PASS` output. *(test: `test_ai_cannot_upgrade_deterministic_fail` — fuzz every
combination; assert det-fail ⇒ final-fail for all AI inputs.)*

**FLAG — is an AI verifier even in V1?** V1 is spectator + deterministic replay (D-line). An
AI verifier is *optional* and only ever subtractive. **Recommendation (DRAFT): omit the AI
verifier from V1 entirely** — it adds a probabilistic component for zero determinism
benefit, and the asymmetry means its only legal action (downgrade-to-review) can be
achieved more cheaply by deterministic lints + human spectator review. Escalated so Mike
decides whether the asymmetry rule is *enforced-on-an-absent-component* (cheapest, safest)
or whether a downgrade-only AI reviewer earns its keep in V2.

---

## 9. Provenance: every byte is attributed to a zone

**AUTO (ties to FORK-3 "decision-provenance" moat + KPI-bar "hash-bound ProofPacket").** The
boundary is only credible if it is *visible and auditable*. Every generated file (and every
Z2 slot within a file) emits a provenance record into the run's ProofPacket:

- `zone` (Z0/Z1/Z2/Z3), `source` (template id, OSS-vetted ref, or `ai-authored`),
- for Z2: `slot_id`, `cache_key`, `cache_hit: bool`, `gate_verdict` (PASS / UNFILLED),
  `properties_passed`, `regenerate_count`.
- The **artifact tree hash** (`artifact_tree_sha256`) and the **set of cache_keys** are
  bound into the ProofPacket. "Done" is the hard AND of: Tier-1 hash matches golden ∧ every
  Z2 slot PASS-or-honestly-UNFILLED ∧ structural authz gate green ∧ slot-budget within cap.

This makes the spectator surface (FORK-3) able to render, per the existing prototypes in
`docs/iqrsqpi/prototypes/loop1/`, a **per-decision badge**: deterministic-template (Z1) vs
vetted-OSS vs AI-authored (Z2) — the literal det/prob boundary, on screen, sourced.

---

## 10. Boundary invariants — the testable contract (summary)

**AUTO.** This section is "make it testable." The boundary is enforced by this invariant
suite (each row = at least one test; they live in `app_studio/regression/` alongside the
existing `run_all.py`):

| # | Invariant | Test name (proposed) | Tier |
|---|---|---|---|
| B1 | No model-client import is reachable from Z0 modules (generator/control/verify) | `test_z0_has_no_llm_import` | static |
| B2 | AI authorship occurs **only** in a registered Z2 `SlotContract` | `test_no_ai_write_outside_z2_slot` | static |
| B3 | Every Z2 slot has ≥1 property contract; empty ⇒ reject | `test_slot_requires_property` | unit |
| B4 | The AI prompt for a slot excludes all Z0/Z1 source | `test_slot_prompt_excludes_structure` | unit |
| B5 | Same spec + same model/params ⇒ identical cache_key ⇒ replay, no model call | `test_cache_replay_no_model_call` | integration |
| B6 | Only a gate-PASS body is ever written to the completion cache | `test_cache_only_stores_verified` | integration |
| B7 | Tier-1 file set is byte-identical across two builds (diff dirs) | `test_tier1_byte_identical` (wraps `artifact_tree_sha256`) | integration |
| B8 | A Z2 body that fails any gate stage is never spliced into the artifact | `test_failed_body_not_spliced` | integration |
| B9 | After N regen failures the slot fails **closed** to a stub; build still runs | `test_slot_fail_closed_stub` | integration |
| B10 | Every mutating route has an auth dependency; otherwise build fails | `test_every_mutation_route_has_auth_dependency` | structural |
| B11 | A Z2 body cannot register a route or edit a router | `test_ai_body_cannot_register_route` | structural |
| B12 | det-FAIL ⇒ final-FAIL for **every** AI verdict (asymmetry) | `test_ai_cannot_upgrade_deterministic_fail` | property |
| B13 | Z2 LOC / total LOC ≤ declared cap | `test_slot_budget_within_cap` | unit |
| B14 | Property suites kill injected mutants (no vacuous green) | `test_property_suite_mutation_score` | mutation |
| B15 | Runtime artifact makes zero model calls (except a declared Z3 feature) | `test_artifact_runtime_no_model_calls` | integration |
| B16 | ProofPacket binds Tier-1 hash + all cache_keys + per-slot verdicts | `test_proofpacket_binds_boundary` | integration |

**AUTO — green-on-Phase-0 today.** B1, B7, and B15 are *already satisfied* by the current
codebase (no LLM in the pipeline; `artifact_tree_sha256` exists; runtime has no model). The
spec's job is to keep them green as Z2 is introduced — B1/B7/B15 become **regression
guards** that any future AI addition must not break.

---

## 11. Open calls escalated to the Quality gate (FLAG roll-up)

1. **[FLAG] Tier-1/Tier-2 file partition per archetype** (§4) — *which exact files are
   hashed vs property-tested for A1/A2/A3/A4.* The binding KPI-1 definition; resolve in each
   archetype spec section, not here. (Round-1 residual #3.)
2. **[FLAG] AI verifier in V1?** (§8) — recommendation is **omit for V1**; the asymmetry
   rule still stands as an enforced constraint on an absent component. Mike's call.
3. **[FLAG → DRAFT] Slot budget cap** (§1) — proposed ≤30% Z2 LOC; needs Mike's number.
4. **[FLAG → DRAFT] Regenerate budget N** (§6) — proposed N=3; needs Mike's number.
5. **[FLAG] Z3 runtime-AI sub-architecture** — only relevant if an archetype (the
   "intelligence engine") actually needs runtime AI (Round-1 residual #4). This section
   guarantees Z3 cannot contaminate Z0/Z1/Z2; the Z3 fail-closed sub-arch itself is specced
   elsewhere if/when an archetype claims it.

---

*Step S · section 02 · 2026-06-04 · enforces FORK-2 + D2/D3/D4/D5. The boundary is a
property of the code, proved by the B1–B16 invariant suite, not an aspiration.*
