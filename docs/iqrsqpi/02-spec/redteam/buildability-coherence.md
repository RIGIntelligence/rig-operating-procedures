# Red-Team — Buildability & Cross-Section Coherence

**Dimension:** Can an implementer build every phase from what is specified? Do the
contracts (§05) match the archetypes (§03/MODEL) match the proof gates (§04) match the
build plan (§07)? Where would they get stuck?

**Method:** Read 01-Q-R-round1, decisions-log (D1–D7), INTENT, 03-archetypes-MODEL,
03-archetypes (long), 04, 05, 06, 07. Cross-checked every claim against the **actual
code floor** (`app_studio/`) — ran the regression suite, reproduced the smoke bug,
grepped the spec_parser. Numbers below are observed, not invented.

**Verdict: SHAKY.** The proof backbone, schema, and build order are genuinely coherent
*with each other* and *with the code floor* — P1→P3 is buildable as written. But a
**post-D7 archetype re-lettering was applied to ONE section (03) and not the other three
(04, 05, 07)**, so the same token `A2` means two opposite things across the spec, and the
event stream that three sections all depend on is defined **three incompatible ways**. An
implementer who follows 05/07 builds the wrong thing under the right name; one who follows
06 builds an event schema 05 can't consume. These are re-mappings, not redesigns — fixable
in a focused pass — but until fixed, the spec is internally contradictory on its single
most load-bearing identifier.

---

## CRITICAL — must fix before P1 commits

### C1. The archetype identities in §04, §05, §07 are the SUPERSEDED FORK-1 set. `A2` means two opposite things.

D7 (decisions-log, 2026-06-04, "LOCKED, Mike confirmed") and `03-archetypes-MODEL.md`
**explicitly supersede** the old A1=SaaS / A2=backend / A3=admin / A4=CMS lettering. The
canonical model is:

| ID | D7 / MODEL / 03-long (canonical) | §04, §05, §07 (still say) |
|---|---|---|
| **A1** | **API/service backend — BUILD FIRST, substrate** | SaaS web app (`A1_SAAS = "a1_saas"`) |
| **A2** | **AI product** (AI-native; build P4-**last**, layers on A1) | FastAPI backend, **BUILD FIRST** (`A2_BACKEND`) |
| **A3** | Automation webapp | Refine admin/CRUD |
| **A4** | Full-stack SaaS | Astro/Payload CMS |

Evidence, verbatim:
- `03-archetypes.md:28` — "**A1 | API / service backend | 1st (substrate)**".
- `03-archetypes.md:312` — "**A2 is an AI-native offering** … build-order **P4-last**."
- `05-contracts-schema.md:95` — `A2_BACKEND = "a2_backend" # FastAPI typed backend (BUILD FIRST, substrate)`.
- `05:115` — `archetype: Archetype = Archetype.A1_SAAS` (default = SaaS).
- `07-build-plan.md:67,136` — "**P2 — A2 FastAPI backend tier (the load-bearing substrate — BUILD FIRST)**".
- `04-proof-kpi-gates.md:120,387` — "A4 Astro/Payload CMS", "A1/A2/A3 only; A4 CMS N/A".

**Why this is CRITICAL, not cosmetic:** `archetype` is the **routing key for every branch
in the system** — `studio.py` archetype routing (07 P2), the `acceptance_profiles[archetype]`
selector (05 §6), the `applies_to: [A1,A2,A3,A4]` gate matrix (04 §2), the per-archetype
golden deploy path (07 P6), the per-lens node DAG (06). An implementer building P2 from
07 writes `app_studio/archetypes/a2_backend/` and a `Archetype.A2_BACKEND` enum — which is
the substrate D7 calls **A1**. The decisions-log build order (line 45) even mixes both:
"P4 **A1/A3/A4** archetypes … P2 **A2** backend tier" — i.e. it builds A2 *first* and A1
*later*, the exact inverse of the canonical "A1 is built first." The MODEL's own build
order (03-MODEL:39-43) says **A1 first, then A4, A3, A2-last**.

**Where the implementer gets stuck:** they don't — that's the danger. Both lettering
schemes are self-consistent *within* their sections, so nothing throws. P1 ships an enum
named `A2_BACKEND`; P2 builds a FastAPI backend under it; everyone is happy until A2 (the
AI product, per D7/03) is built in P4 and there is **no enum value for it** and the name
`A2` is already taken by the backend. The contradiction surfaces as a rename-everything
migration at the worst possible time (after the schema is frozen and tests are bound to the
old names). **This is a fragile-studio seed.**

**Fix:** re-letter §04, §05, §07 to the D7/MODEL canonical set in one pass *before* P1
freezes the enum. Specifically: `Archetype` enum becomes `A1_BACKEND` (substrate),
`A2_AI_PRODUCT`, `A3_AUTOMATION`, `A4_SAAS`; `acceptance_profiles` keys, the 07 phase
labels, and the 04 applicability matrix all follow. The *content* of P2 (build the FastAPI
substrate first) is correct — only its **label** (A2→A1) and the enum are wrong.

### C2. The `StudioEvent` / event stream is defined THREE incompatible ways across §05, §06, §07.

Three sections each define the typed event the spectator surface consumes (FORK-3 / D6),
and **no two agree on the field names, the `kind` vocabulary, or the casing**:

| Source | Envelope | `kind` vocabulary | Casing |
|---|---|---|---|
| `05 §8` | `StudioEvent{seq, run_id, card_id, kind, payload_hash, payload, source, proof_ref}` | flat enum: `card_start, code_emitted, diff, gate_result, decision, card_done, run_done` | snake_case |
| `06 §2` | `{seq, kind, payload, …}` (no `card_id`, no `source`, no `payload_hash`) | **dotted**: `node.enter, node.exit, node.kind, node.code.open, node.code.delta, node.code.anchor` | dotted.snake |
| `07 P7` | `stream/events.py` typed events | **PascalCase classes**: `RunStarted, GateStarted, GatePassed/Failed, FileEmitted, DecisionMade, ProofPacketEmitted` | PascalCase |

Evidence: `05:564-572` (EventKind enum), `06:129,161-162,180-182` (`node.code.delta`,
`node.enter.after`), `07:421-423` (`RunStarted`/`FileEmitted`/`DecisionMade`).

**Why CRITICAL:** these are not three views of one schema — they are three schemas. 06's
streaming-code pane appends `node.code.delta` hunks (06:181); 05's `CODE_EMITTED` carries a
whole `{file, sha, hunk}` payload at once (05:558) — **opposite streaming models** (delta
vs whole-file). 06 has no `source` field, but 05 makes `source` "the provenance moat …
lives in the schema so it can't be faked at the UI layer" (05:574-577) — so building the
06 envelope **drops the moat field**. 07 P7's proof gate (`test_021_replay_deterministic`,
07:433) replays an event log; 05 says the same `AppSpec` "re-emits the identical event
sequence" (05:548). **Which schema does `stream/replay.py` replay?** All three sections
claim ownership: 05 §8 ("the spectator surface consumes"), 06 §2 ("the event envelope"),
07 P7 ("the RIG-owned versioned event schema, ISC-7 source-of-truth"). 04 §5.2 then says
"each GateResult → one badge" consuming a *fourth* shape (`GateResult`, not an event).

**Where the implementer gets stuck:** P7 says "CREATE `app_studio/stream/events.py` — the
RIG-owned versioned event schema" (07:420) but 05 already specified
`app_studio/runtime/event_schema.py` (05:544) with a *different* schema. Two files, two
schemas, one stream. The implementer cannot satisfy both `done_contract`'s
`every_endpoint_has_operation_id`-style binding and 06's renderer without picking one and
rewriting the other two sections — undocumented work the plan doesn't budget.

**Fix:** declare ONE canonical event schema (recommend 06's dotted `node.*` vocab since the
*renderer* is the hardest constraint and 06 is the most detailed) in ONE file, and make 05
§8 and 07 P7 reference it instead of redefining it. Reconcile streaming model
(delta-vs-whole), the `source`/provenance field, and the `card_id`-vs-`node` identity
(05 keys events by `card_id`; 06 keys by `node` — are cards and nodes the same unit? 05:505
says a card is "build one slice of an AppSpec"; 06:399 says nodes are
`scaffold_generator/route_builder/...` agent boundaries — **not** obviously the same
granularity).

---

## HIGH — blocks a phase or hides real work

### H1. P3's proof gates require Docker + k6 on the build node; the gate that proves "deploys+runs" can't run on the box the spec is being built on.

`G05` (ephemeral-env), `G06` (k6 load), `G10/G13/G14` (tenant/backup/authz) all "reuse the
G05 boot" and need a **local Docker/podman daemon + k6 binary** (04 §3,§4; 07 P3:214-219).
05:649 flags it: "confirm the RIG fleet has a local Docker daemon on the build node; if not
the gate needs a podman/nerdctl alt." 07 F2 and 04 F2 both flag podman-vs-Docker as
**unresolved**. The proof gate command (07:248) runs `app_studio.dod.done` which invokes
the ephemeral env — **on a box without Docker it returns `done:false` by design** (07:254,
"fail loud, not skip-green"). That is correct behavior, but it means **P3 cannot be
*verified* (green ProofPacket) except on a Docker+k6-equipped RIG node**, and the spec
never names which node that is or confirms it exists. The dev box here is macOS Python 3.14
with no stated Docker. **An implementer on the wrong box cannot get P3 to green** and has no
documented path to the right one. This is buildable but **not verifiable as specified** —
INTENT's law is "ProofPacket or it did not happen."

**Fix:** name the build/verify node (the spec references "RIG fleet … Linux" but no host),
confirm Docker/podman + k6 presence as a P3 *precondition* gate (G18-style "generator
environment check"), and resolve F2 before P3 starts, not during.

### H2. `done.py` / the entire `proof/` tree is referenced as if it exists; it does not, and 04 and 07 disagree on its layout.

07 P3 says CREATE `app_studio/dod/ephemeral_env.py`, `dod/load_gate.py`, `dod/done.py`,
etc. 04 §1 says gates live at `app_studio/proof/gates/<gate_id>.py` and the orchestrator is
`app_studio/proof/run` (04:543-547), ProofPacket at `app_studio/proof/proofpacket.py`
(04:220). **05 and 07 P1 put ProofPacket at `app_studio/contracts/proofpacket.py`**
(07:106). So the ProofPacket dataclass has **two specified home paths** (`proof/` vs
`contracts/`) and the gate orchestrator has two names (`dod/done.py` vs `proof/run`).
Verified: neither `app_studio/dod/` nor `app_studio/proof/` exists today. The proof-gate
command in 07 P3 (`python3 -m app_studio.dod.done`) and the one in 04 §14
(`python -m app_studio.proof.run`) are **different entrypoints for the same job**. An
implementer must pick one and the other section's proof-gate command then fails.

**Fix:** unify the directory (`app_studio/proof/` vs `app_studio/dod/`) and the ProofPacket
path between 04, 05/07-P1, and 07-P3. Pick one entrypoint name.

### H3. P2 generates `entities[]`; P1's schema calls them `models[]`/`ModelSpec`. The data-model field name diverges between §05 and §07.

05 §3 defines the data model as `BackendSpec.models: tuple[ModelSpec]` with
`ModelSpec.fields` (05:165-196), and the JSON object graph (05:57-68) uses
`backend.models`. **07 P1/P2 calls the same thing `entities[]`**: "add `archetype` +
`entities[]` extraction" (07:99), "SQLModel tables from `spec.entities[]`" (07:155),
`app_spec.schema.json … entities[]` (07:96). So P1's JSON Schema (07) declares
`entities[]`, but P1's dataclasses (05) declare `models[]/BackendSpec`. The
`a2_backend/models.py.j2` template (07:155) iterates `spec.entities[]` — a field 05's
`AppSpec` does not have. **The template will `KeyError`/`AttributeError` on the schema P1
actually produces.** Same drift on `auth`: 05 has `BackendSpec.auth: AuthSpec`; 07 P1 has a
flat `auth_model` string (07:97,99) and `tenancy ∈ {single, schema_per_tenant}` as a
top-level field (07:97) that 05 models as `AuthSpec.multi_tenant` + `ModelSpec.is_tenant_scoped`.

**Fix:** reconcile field names (`models`/`entities`, `auth`/`auth_model`,
`tenancy`/`AuthSpec.multi_tenant`) between 05's dataclasses and 07's JSON Schema. They are
the **same P1 deliverable** described twice with different names — guaranteed to not
round-trip.

### H4. P3 promises to "promote the 4 deferred stubs to real gates" but 04 says the SAME stubs are un-stubbed by DIFFERENT gates, and the math doesn't add up.

Verified code floor: `MIN_REAL_TESTS = 6`, stubs are `regression_001/002/004/006`. The plan
raises the floor 6→8 (P1) →9 (P2) →13 (P3) →16 (P4) →18 (P5) →20 (P6) →21 (P7). But:
- 07 P1 (07:120) "Raise `MIN_REAL_TESTS` 6→8" by adding `test_011/012` — **leaves the 4
  stubs as stubs**, so real count goes 6→8 with 4 stubs still present. OK.
- 04 §3 (04:172) says G05 un-stubs `regression_002` raising floor **6→7**. 04 §15
  un-stubs 001/006 via G18, 007-spirit via G14. **04's numbering (6→7) contradicts 07's
  (P1 already took it to 8, P2 to 9, P3 to 13).** Two sections renumber the same suite from
  the same starting point along different paths.
- 07 P3 (07:241-243) promotes `001/002/004/006` "9→13" (i.e. +4 real). But `002` was
  *already* promoted by G05 per 04 §3. **Double-counted.** And `test_004` (wrong_agent_role)
  has no gate in 04 that un-stubs it — 04 only maps 001(G18), 002(G05), 006(G18),
  007-spirit(G14). **`regression_004` is promised "real" by 07 P3 with no specified
  mechanism.**

**Fix:** make ONE section own the `MIN_REAL_TESTS` ladder and the stub→gate mapping. Map
all four stubs (001/002/004/006) to specific gates with no double-count, and give `004` an
actual un-stub mechanism (none currently exists).

---

## MEDIUM — coherent but under-specified; implementer will improvise

### M1. Card unit (§05 §7) vs node unit (§06) vs gate unit (§04) — three "units of work," relationship undefined.
05 iterates **cards** (`BuildCard`, one per AppSpec slice, the GEV-loop unit). 06 renders
**nodes** (`scaffold_generator/route_builder/...` agent boundaries + `gev_loop` steps).
04 runs **gates** (G01-G18). Events are keyed by `card_id` in 05 but by `node` in 06. Are
N cards = N nodes? Does one card emit many node events? The spectator surface "colors the
card row by determinism_tier" (05:528) but 06 colors **node** rows. An implementer wiring
05's events into 06's renderer must invent the card↔node mapping. Spec it.

### M2. SQLModel pinned by 05/07, but 05 itself flags raw-SQLAlchemy-2.0 as an open `DRAFT` (05:699, F4).
07 P2 hardcodes `models.py.j2 — SQLModel tables` and `pyproject` pins (07:155,165) before
the ORM choice is confirmed (05 §3 DRAFT, 04/07 don't even flag it). If P2 builds SQLModel
templates and P2-exit flips to raw SQLAlchemy, the whole template set is rewritten. Resolve
the ORM `DRAFT` *before* P2 writes templates, or the "adopt-as-is ≠ deep" hardening pass
(07 FLAG) compounds with an ORM swap.

### M3. The owner=`client` flag (D7, 03 §axis-2) has NO schema field anywhere in §05.
03-MODEL and 03-long make `owner: RIG-internal | client` an orthogonal axis adding
white-label theming + multi-tenancy + per-tenant isolation. 05's `AppSpec` (05:100-120) has
**no `owner` field** — only `AuthSpec.multi_tenant` and `ModelSpec.is_tenant_scoped`, which
are necessary-but-not-sufficient (no theming/white-label slot, no `owner` discriminator).
An implementer cannot build "build-for-a-client is a switch, not a rebuild" (D7) because the
switch isn't in the schema. Add `owner` to `AppSpec` (or document that owner=client is
deferred past V1, which contradicts D7's "keeps it to 4 archetypes").

### M4. `EndpointKind = None` default is an invalid dataclass (will not import).
05:255 — `kind: "EndpointKind" = None` with `EndpointKind` an `Enum` and no `Optional`.
Minor, but it's in the "AUTO, buildable as written" tier and **won't construct** as typed
(None is not an `EndpointKind`). Also `request_model`/`response_model` reference named
schemas that no object in §05 enumerates (no `SchemaSpec`) — the TS-client seam can't
resolve them. Small, real, P1-blocking-at-import.

### M5. 06's live-preview iframe "breaks determinism on replay" — flagged but unresolved, and it's in the moat pane.
06:352,522 flag that the live-preview payload (iframe vs captured-response) is a `DRAFT`
that "breaks determinism on replay … confirm against the real A2 boot gate." Since V1's
whole thesis is **deterministic replay** (D6, 05 §8, 07 P7), an undecided non-deterministic
element *in the surface that demonstrates determinism* is a contradiction to resolve before
P7, not during.

---

## What is genuinely SOLID (credit where due)

- **P1→P3 serial spine is buildable and matches the code floor.** `MIN_REAL_TESTS=6`,
  the 4 stubs, `artifact_tree_sha256`, the real-vs-stub honesty model — all verified
  present and exactly as the spec describes. The additive-migration plan (05 §11) is sound:
  new files + default-valued fields + version bump won't break the 6 green tests.
- **The smoke `_REPO_ROOT` bug 07 P3 promises to fix is REAL and reproduced:**
  `_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent` resolves to
  `/Users/.omx/...` and raises `FileNotFoundError: '/Users/.omx/state/rig-sovereign'` on
  import. 07:237-240 diagnosed it correctly. Good catch, correctly scheduled.
- **The proof-gate-per-phase + hash-bound ProofPacket + hard-AND DoD** (04) is internally
  consistent and genuinely binds KPI claims to exit codes. The "no gate passes without a
  real exit code; skip≠pass" law is the right backbone.
- **Determinism discipline** (frozen dataclasses, tuple-not-list, literal-not-live
  defaults, hash-exclusion set as a test) is correctly reasoned and consistent across 05/04.
- **The dependency DAG** (07 §3) is acyclic and correctly sequenced *given* the labels are
  fixed (C1).

---

## Bottom line

The spec's *engineering reasoning* is strong and the *floor it builds on is real*. The
failure is **coherence drift from an incomplete D7 re-lettering**: 03 was updated to the
canonical archetype model, 04/05/07 were not, so the system's primary routing key is
ambiguous, and the event schema — depended on by 04, 05, 06, 07 — was authored four times
without reconciliation. None of these are "the idea is wrong"; all are "two sections say
different things about the same object." That is exactly the class of flaw that compiles
fine and ships a fragile studio. Fix C1 + C2 + H3 before P1 freezes the enum and the
schema, because those three are what get *frozen* first and are most expensive to unwind.

---

*Red-team · dimension: buildability & cross-section coherence · 2026-06-04. Claims
cross-checked against `app_studio/` code floor (regression suite run, smoke bug reproduced,
spec_parser grepped). No numbers invented; all citations are file:line.*
