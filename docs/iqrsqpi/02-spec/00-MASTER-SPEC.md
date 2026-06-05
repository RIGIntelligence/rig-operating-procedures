# 00 — MASTER SPEC (RIG App Studio · IQRSQPI Step S closure)

**Date:** 2026-06-04 · **Role:** the single index + coherence verdict + consolidated
must-fix list + GO/NO-GO for P1. Run under
[../../process/IQRSQPI-ENGINEERING.md](../../process/IQRSQPI-ENGINEERING.md) for
[../../process/INTENT.md](../../process/INTENT.md). Consumes the locked context
([../decisions-log.md](../decisions-log.md) D1–D7, [03-archetypes-MODEL.md](./03-archetypes-MODEL.md),
[../01-Q-R-round1.md](../01-Q-R-round1.md)) and the four red-team reports under
[./redteam/](./redteam/). **No numbers invented here; every claim traces to a cited section,
decision, or red-team file:line.**

---

## 1. The index (section → one line)

| § | File | One line |
|---|------|----------|
| **MODEL** | [`03-archetypes-MODEL.md`](./03-archetypes-MODEL.md) | **CANONICAL** archetype model (D7): 4 app-types — A1 API/service backend (build-first) · A2 AI product (build-last) · A3 automation webapp · A4 full-stack SaaS — × orthogonal `owner: {RIG-internal, client}` flag. **This letters everything.** |
| **01** | [`01-architecture-lattice.md`](./01-architecture-lattice.md) | The generator lattice (L0–L7), the Prime Invariant (LLM only at compile-time slot-fill), the generate/operate split, the Python+TS+OpenAPI polyglot seam (D2), tiered reproducibility (D3). **Carries the DEAD FORK-1 archetype set — must re-letter (see MF-1).** |
| **02** | [`02-det-prob-boundary.md`](./02-det-prob-boundary.md) | The det/prob boundary: 4 zones (Z0 forbidden core, Z1 templates, Z2 AI slots, Z3 runtime-AI), cached-completion replay (D3), the HARD ASYMMETRY (AI may only downgrade a det pass), B1–B16 invariant suite. **Faithful to D1–D5; but "proved by B1–B16" is plan-not-code (MF-3).** |
| **03** | [`03-archetypes.md`](./03-archetypes.md) | The deep per-archetype expansion of MODEL (skeletons, AI slots, golden suites, owner axis, A2 AI-product eval/fail-closed/cache gates). **Faithful to D7; its own drift-flag UNDER-grades the breach (MF-1c).** |
| **04** | [`04-proof-kpi-gates.md`](./04-proof-kpi-gates.md) | The proof system: GateResult contract (no pass without real exit code; mandatory `bound_to`), the 12 KPI gates + 6 folded misses (G01–G18), ProofPacket v2, computed DoD-AND. **Strong skeleton; carries dead archetype identities (MF-1) + runtime gates not content-bound (MF-5).** |
| **05** | [`05-contracts-schema.md`](./05-contracts-schema.md) | The P1 data model: `AppSpec`/`BackendSpec`/`ModelSpec`/`FieldSpec`/`EndpointSpec`/`AISlotSpec`/`StackManifest`, done_contract v2, card schema, event schema. **The thing P1 freezes — carries the dead enum + a field-name divergence with 07 + the event-schema collision (MF-1, MF-2, MF-4).** |
| **06** | [`06-visual-shell.md`](./06-visual-shell.md) | The Tauri spectator shell: 3 role-lenses (Guided-Trust / Mission-Control / IDE-Dense) as pure folds over ONE append-only typed event stream; flip-switch + split-pane; V1 = spectator + replay only (D6). **The most faithful section; owns the event-schema definition the others must converge on (MF-2).** |
| **07** | [`07-build-plan.md`](./07-build-plan.md) | The executable 7-phase plan (P1 contracts → P2 backend → P3 DoD backbone → P4 other archetypes → P5 operate lane → P6 cloud → P7 shell), each with an exact proof-gate command + ISC ledger + `MIN_REAL_TESTS` ladder. **Builds the WRONG four products with ZERO AI-product phase — the most severe breach (MF-1a).** |

> **Reading order for an implementer:** MODEL (letters) → 02 (the boundary law) → 05 (what P1
> freezes) → 04 (how "done" is proven) → 06 (the one event schema) → 01 (the lattice the above
> sit in) → 03 (per-archetype depth) → 07 (the phase commands). MODEL governs all letters.

---

## 2. Cross-section coherence verdict

**VERDICT: SHAKY — coherent reasoning on a real code floor, broken by ONE incomplete edit and
THREE unreconciled contradictions. NOT yet internally consistent enough to freeze P1's enum +
schema. Localized, named, mechanical to fix — not a redesign.**

All four red-teams independently returned **SHAKY** and converged on the same two root causes:

**Root cause A — the D7 re-lettering reached 2 of 7 sections (MODEL, 03) and one supporting
section (06), but NOT 01/04/05/07.** Result: the token `A2` means two opposite things across the
corpus (canonical = *AI product*; 04/05/07 = *FastAPI backend, build-first*), the net-new
AI-product archetype is **absent from the plan of record** (`07`) and the **structural spine**
(`01`), and the owner=client axis exists in no schema. This is the single highest-leverage flaw —
it is what `decisions-fidelity` grades CRITICAL, what `buildability-coherence` grades C1, and what
gets frozen first and is most expensive to unwind. (decisions-fidelity F-1/F-2/F-3/F-4;
buildability C1.)

**Root cause B — the spec describes mechanisms that don't exist yet as if they were proven, and
three load-bearing objects are each defined more than once without reconciliation:**
- the **event stream** is defined three incompatible ways (05 flat snake_case, 06 dotted `node.*`,
  07 PascalCase classes) across two different target files (buildability C2);
- "**green**" has two contradictory definitions (`run_all.py` skip-semantics vs DoD §13 — a
  runtime gate that `skip`s passes one and fails the other) (security A4);
- the **verification model** is contradicted by the shipping `gev_loop.yaml`, which puts Claude
  (evaluator) + Codex (verifier) *in* the verdict path — the exact thing §02 Z0 forbids
  (robustness R1).

**What is genuinely SOLID** (all four red-teams credit these — do NOT relitigate):
- The **P1→P3 serial spine is buildable and matches the verified code floor** (`MIN_REAL_TESTS=6`,
  4 stubs `001/002/004/006`, `artifact_tree_sha256`, real-vs-stub honesty model — all confirmed
  present). The additive-migration plan (05 §11) won't break the 6 green tests.
- The **four-zone model + monotone-down lattice** (`final = det_pass AND NOT ai_veto`), fail-closed-
  to-stub, "AI never sees Z0/Z1 source", and **structural authz** (Z1 pre-wired auth dependency).
- The **GateResult contract** (no pass without real exit code; mandatory `bound_to`; tool
  provenance) and the **computed, tamper-evident DoD-AND** (`packet_sha256` over canonical JSON
  minus itself).
- **D6's three-lens shell** is the strongest section — one stream, three folds, correctly retires
  the old "pick a winner" FLAG and even corrects the mocks where they violate V1=spectator.
- **Determinism discipline** (frozen dataclasses, tuple-not-list, literal-not-live defaults,
  hash-exclusion set as a test) is correct and consistent across 04/05.

The bones are right. The failure is **propagation + reconciliation**, not thesis.

---

## 3. Consolidated, prioritized, deduped MUST-FIX list

Deduped across all four red-teams (the same drift was reported as decisions-fidelity F-1/F-2/F-4 +
buildability C1 → one item MF-1). Each fix names the phase it **blocks** and the red-team source.
Ordered by what gets frozen first / is most expensive to unwind.

### TIER 0 — blocks P1 freeze (the enum + schema get frozen first; fix BEFORE P1 commits)

**MF-1 — Complete the D7 re-lettering across 01/04/05/07; inject the missing AI-product
archetype.** *(blocks P1 + reframes P4 · decisions-fidelity F-1/F-2/F-3/F-4, buildability C1)*
The canonical set is A1 = API/service backend (build-first), A2 = **AI product** (build-last),
A3 = automation webapp, A4 = full-stack SaaS — with `owner: {RIG-internal, client}` orthogonal.
Concretely:
  - **(a)** Re-author `07` P2/P4 to the D7 four. P2 builds **A1 (backend substrate)**; P4 builds
    A4 → A3 → **A2 (AI product, with the eval/fail-closed/cache lane from `03.2`)**. `07` currently
    has ZERO AI-product phase — that gap is the most severe breach (a studio run as written ships
    SaaS+admin+CMS and never builds the AI product). *Blocks P4; reframes the whole plan.*
  - **(b)** Re-letter `05`'s `Archetype` enum to `A1_BACKEND` / `A2_AI_PRODUCT` / `A3_AUTOMATION`
    / `A4_SAAS`; fix the default (`05:115` defaults to the dead `A1_SAAS`). *Blocks P1 — this is
    the frozen enum.*
  - **(c)** Re-letter `01` L2 + §4.1 (the "A1/A3/A4 = A2 + skin" decomposition is structurally
    false for the AI-product archetype — it adds a runtime AI service layer, not a frontend skin);
    re-map `04`'s gate↔archetype applicability matrix; add `owner` to `AppSpec` in `05` (MODEL's
    "build-for-a-client is a switch, not a rebuild" has no schema field today). *Blocks P1
    (schema) + P3 (gate matrix).*
  - **(d)** Upgrade `03`'s self-drift flag from "minor letter re-mapping" to CRITICAL and stop
    claiming build phases "carry over unchanged." *Honesty fix; no phase block.*

**MF-2 — Declare ONE canonical event schema; make 05/07 reference it, not redefine it.**
*(blocks P1 + P6/P7 · buildability C2)*
Three incompatible definitions (05 §8 flat snake `StudioEvent` in `runtime/event_schema.py`; 06 §2
dotted `node.*` with delta-streaming; 07 P7 PascalCase classes in `stream/events.py`) and a 4th
shape (04 `GateResult`). Pick **06's dotted `node.*` vocabulary** (the renderer is the hardest
constraint and 06 is the most detailed), put it in ONE file, and resolve: delta-vs-whole-file
streaming, the `source`/provenance field (06 drops the moat field 05 says "can't be faked at the
UI layer"), and the **card↔node identity** (05 keys by `card_id`, 06 keys by `node` — define the
mapping or unify the unit). The event model is part of what P1 freezes (05 §8) and what P7 replays.

**MF-3 — Build B1/B2/B15 (the no-AI-in-Z0 static-import lint) BEFORE the first LLM-client commit;
re-tag "already satisfied".** *(blocks P2/P3 AI work · robustness R3)*
§02 §10 calls B1/B7/B15 "already satisfied" — true only vacuously (no LLM client exists yet, so
nothing can leak). The guard must exist **before** the thing it guards: the most dangerous commit
in the whole studio is the first one that adds an LLM client. Un-stub B1/B2/B15 as real
static-import-lint regression tests and re-word §02's "proved by B1–B16" → "designed; B1/B7/B15 are
vacuous today, become enforced at first-AI-commit." (This lands as P1/early-P3 test work and is the
guardrail for all later AI slot work.)

### TIER 1 — blocks P3 (the DoD backbone; fix before P3 gates are trusted)

**MF-4 — Reconcile field names + paths between 05's dataclasses and 07's JSON Schema.**
*(blocks P1→P2 round-trip · buildability H2/H3/M4)*
`05` says `BackendSpec.models[]`/`ModelSpec`; `07` P1/P2 says `entities[]` — the `models.py.j2`
template iterates `spec.entities[]`, a field 05's `AppSpec` does not emit (guaranteed
`AttributeError`). Same drift: `auth`(05) vs `auth_model`(07); `tenancy`-top-level(07) vs
`AuthSpec.multi_tenant`+`ModelSpec.is_tenant_scoped`(05). Also unify the ProofPacket home path
(`proof/proofpacket.py` in 04 vs `contracts/proofpacket.py` in 05/07-P1) and the orchestrator
entrypoint (`app_studio.dod.done` in 07 vs `app_studio.proof.run` in 04 — same job, two names).
Also fix `05:255` `EndpointKind = None` (invalid dataclass, won't import) and add the missing
`SchemaSpec` that `request_model`/`response_model` reference.

**MF-5 — Bind every runtime gate to a composite content hash; reconcile the TWO definitions of
"green".** *(blocks P3 · security A1 + A4 + C2)*
  - **(a)** G05/G06/G10/G13/G14 bind only to `artifact_tree_sha256 + opaque "boot id"` — nothing
    hashes the seed fixture, base-image digest, or k6 script, so KPI #3's "reproducibly" is
    decorative (same static hash can pass at p95=400ms and p95=2000ms). Bind to
    `sha256(artifact_tree ‖ seed_fixture_sha ‖ base_image_digest ‖ load_script_sha ‖ slo_params_sha)`.
  - **(b)** `run_all.py` skip-semantics ≠ DoD §13: a runtime gate that `skip`s (missing podman/k6,
    rotted base-image digest, C2) passes `run_all.py` but fails DoD. State the single authoritative
    exit surface and make a `skip`/`error` on any blocking runtime gate a hard DoD fail under both.

**MF-6 — Resolve the GEV-loop contradiction: deterministic gate is the SOLE PASS-grantor.**
*(blocks P3 + the core thesis · robustness R1)*
The shipping `contracts/gev_loop.yaml` puts Claude (evaluator) + Codex (verifier) in the verdict
path (`approval_threshold` gated on `verifier_pass` = an LLM verdict); `regression_005` is a real
passing test policing *which LLM verifies*. §02 Z0 forbids exactly this. Either (1) demote GEV's
LLM roles to **downgrade-only advisory** and rewrite `gev_loop.yaml` so `approval_threshold` reads
the deterministic DoD-AND (G12), not `verifier_pass`; or (2) explicitly scope GEV as a human-dev
loop *outside* the generator and say so in 01/02. Until done, B12
(`test_ai_cannot_upgrade_deterministic_fail`) tests an asymmetry the shipping config violates.

**MF-7 — Close the UNFILLED-on-golden-path hole; `done` must be false if any reachable slot is a
stub.** *(blocks P3 · security B2)*
§02 §6 fail-closes a slot to `raise NotImplementedError` after N regen failures; §02 §9 lets `done`
be true with "PASS-or-honestly-UNFILLED" slots. A stub is trivially mutation-proof and
property-passing → **an app full of UNFILLED stubs is a green ProofPacket of a non-functional app.**
DoD must distinguish "UNFILLED-non-load-bearing" from "UNFILLED-on-a-golden-path" and hard-fail the
latter; the mutation gate (G17) must exempt-and-flag stubs, not silently pass them.

### TIER 2 — blocks P3/P5 honesty; fix before the relevant gate is claimed real

**MF-8 — State the honest reproducibility guarantee; version the cache key; carry completions in
the ProofPacket.** *(blocks P3 repro gate · robustness R2)*
T2 = "this **recorded run replays** byte-stable", NOT "this spec reproduces from cold." Today §04
§6 makes a cache miss on replay a `fail`, so the first build of any spec on a clean checkout is
non-reproducible by the spec's own gate. Separate "new-slot miss" (pass: record+verify+cache) from
"key-match-but-bytes-differ" (fail); version the key by `prompt_template_version` +
`generator_lock_sha256` (so template evolution / CVE-driven signature changes read as
"key changed", a distinct non-blocking status, not "AI drift"); make the ProofPacket carry the
completion bodies (or a content-addressed store it references), so repro doesn't depend on a
volatile cache dir.

**MF-9 — Specify `G09` secrets properly and reconcile it with `G01` (env-config vs env-secret).**
*(blocks P3/P6 · security B4)*
`G09` is one vague table row ("secret-ref lint (own)"). It directly contradicts `G01` (12-factor =
config-from-env) unless you distinguish *config env* from *secret env* — neither gate specifies
this. Specify the secret-reference format, the target secret-manager per deploy target, and a real
pinned entropy/pattern scanner (gitleaks/trufflehog-class), not "lint (own)" with no rules. Also
(security C4) mandate a secret-scrub on captured gate evidence before hashing/rendering — the
Guided-Trust export is customer-facing and currently could leak a seeded DB password into the moat.

**MF-10 — Reconcile property-authorship (§02 §5 vs §04 §7); re-tag the ≤30% slot cap as
unvalidated.** *(blocks P3 mutation gate · robustness R4)*
§02 §5 says property contracts are generator-authored ("AI cannot grade its own homework"); §04 §7
G17 exists *because* "the AI authors both the function and its tests." State explicitly whether AI
ever authors a test; if yes, demote §02 §5 to "AI-authored tests are mutation-gated; only
RIG-authored properties are trusted-by-construction." Re-tag the ≤30% Z2-LOC cap as `FLAG
(unvalidated)` — it is dressed as a FORK-1 derivation but FORK-1's numbers were red-flagged suspect
by the very round it cites (Round-1 integrity flags). Mechanism (measure + fail-if-over) is fine;
the threshold is Mike's number.

### TIER 3 — production-ops gaps; resolve before the owning phase (P3/P6) ships outward

**MF-11 — Model the build-fleet's OWN isolation + the generation egress firewall.**
*(blocks P3/P6 for owner=client · security C3 + C5)*
The G05 boot runs *generated, partially-AI-authored* code against a live DB on RIG's shared Linux
fleet — the highest-risk execution in the system, treated as routine. For a studio that builds apps
for external clients, specify per-build network namespace / isolated bridge so two ephemeral
Postgres can't reach each other or the control plane. Separately, enforce the "generation makes
zero outward calls" invariant with a **no-egress network namespace** (deny-by-default), making a
blocked egress a recorded build-failing event — turning C1 from asserted to enforced.

**MF-12 — Model the hard 80% of DR; make rotted base-image a hard fail.**
*(blocks P6 · security C1 + C2)*
`G13` proves pg_dump round-trip (the easy 20%) but not real RPO (measured write-loss window),
cross-version restore (old dump vs migrated schema — likely under the expand/contract shape), or
tenant-scoped restore. Model these. And make `G16` step-3 (registry digest resolution) **blocking**
for any archetype whose golden path uses that image — a GC'd/rotted digest currently 404s, turns
the runtime-gate suite into silent `skip` (see MF-5b), and the build still computes `done` on
static gates alone. Specify a mirror/pull-through cache so reproducibility doesn't depend on
third-party registries.

### TIER 4 — environment + open-FLAG resolution (do not silently ship a DRAFT — IQRSQPI law 2)

**MF-13 — Name and verify the P3 build/verify node; resolve podman-vs-Docker; resolve the
remaining DRAFT/FLAG register.** *(blocks P3 verification · buildability H1, decisions-fidelity F-6,
all-files FLAG registers)*
P3's proof gate can only go green on a Docker/podman + k6-equipped Linux node — the spec never names
which host or confirms it exists (dev box here is macOS, no stated Docker). Name the node, make a
"generator environment check" a P3 precondition gate, and resolve before P3 starts. Then close the
decision-adjacent FLAGs that gate their sections: **FLAG-A** (`ts_mono` in/out of the
replay-determinism hash — touches D3), **FLAG-C** (template-attached "why" rationale = provenance vs
banned narration — touches the D6 "never narrate" law), the ORM `DRAFT` (SQLModel vs raw SQLAlchemy,
before P2 writes templates), `G06`/`G17`/`G13` thresholds (from real baselines, never fabricated),
and the smoke `_REPO_ROOT` bug (verified: resolves to `/Users/.omx`, raises `FileNotFoundError` on
import — 07 P3 already schedules the fix; do it before P3 gates depend on smoke).

---

## 4. Must-fix → phase-block matrix (at a glance)

| Must-fix | Blocks | Severity | Source (deduped) |
|---|---|---|---|
| **MF-1** re-letter 01/04/05/07 + inject AI-product archetype | **P1 freeze** + reframes P4 | CRITICAL | dec-fid F-1/2/3/4 · build C1 |
| **MF-2** one canonical event schema | **P1 freeze** + P6/P7 | CRITICAL | build C2 |
| **MF-3** build B1/B2/B15 before first LLM commit | P2/P3 AI work | HIGH | robust R3 |
| **MF-4** reconcile 05↔07 field names/paths + fix invalid dataclass | P1→P2 round-trip | HIGH | build H2/H3/M4 |
| **MF-5** content-bind runtime gates + one "green" | **P3** | CRITICAL/HIGH | sec A1/A4/C2 |
| **MF-6** GEV loop ≠ verify path | **P3** + thesis | CRITICAL | robust R1 |
| **MF-7** UNFILLED-on-golden-path hard-fails done | **P3** | CRITICAL | sec B2 |
| **MF-8** honest repro guarantee + cache versioning | P3 repro gate | CRITICAL | robust R2 |
| **MF-9** specify G09 + reconcile with G01 + scrub evidence | P3/P6 | HIGH | sec B4/C4 |
| **MF-10** property-authorship + ≤30% cap re-tag | P3 mutation gate | HIGH | robust R4 |
| **MF-11** build-fleet isolation + egress firewall | P3/P6 (client) | HIGH | sec C3/C5 |
| **MF-12** real DR + rotted-image hard-fail | P6 | HIGH | sec C1/C2 |
| **MF-13** name P3 node + resolve FLAG register + smoke fix | P3 verification | MED | build H1 · all FLAGs |

---

## 5. Overall readiness verdict

**The spec is SHAKY-but-repairable.** Its engineering reasoning is strong, it builds on a real and
verified code floor, and the P1→P3 spine is buildable as written. Every must-fix above is a
*specification reconciliation*, not a thesis failure — the four red-teams agree there is no
architectural redesign required. But **three Tier-0 items (MF-1, MF-2, MF-3) sit on exactly the
artifacts P1 freezes first** — the archetype enum, the schema, and the no-AI-in-Z0 guard — and
freezing them wrong is the most expensive class of error this whole studio exists to prevent
("fragile-studio seed", per buildability-coherence). They are cheap now and a rename-everything
migration later.

---

## 6. P1 GO / NO-GO

> ### NO-GO to start P1 as currently specified. CONDITIONAL-GO after the three Tier-0 fixes land.

**Why NO-GO now:** P1's deliverable is "freeze the typed, versioned `AppSpec` enum + schema + the
contract envelopes." Doing that today freezes (a) the **wrong archetype enum** (`A2_BACKEND` =
the substrate D7 calls A1; no enum value for the net-new AI product; no `owner` field — MF-1), (b)
a schema whose field names don't round-trip with the plan that consumes them (MF-4), and (c) an
event model defined three incompatible ways (MF-2) — and it does so **without** the
no-AI-in-Z0 guard that must exist before any AI lands (MF-3). Freezing now guarantees a re-freeze.

**The exit condition (small, mechanical, one focused pass):** land **MF-1 (a–d)**, **MF-2**, and
**MF-3** — i.e. re-letter 01/04/05/07 to the D7 canonical set + add the AI-product archetype + the
`owner` field, pick the one event schema, and write the B1/B2/B15 import-lint as real tests. These
are re-mappings and reconciliations, not redesigns; MF-4 folds in naturally with the re-letter pass.
The remaining MF-5…MF-13 block **P3 and later**, not P1, and are correctly sequenced for their
phases. Once MF-1/2/3 land, P1 is **GO**.

**The single first action of P1 (once the gate above is met):**

> **Re-letter the `Archetype` enum in `app_studio/agents/spec_parser.py` (per `05` §2, corrected by
> MF-1b) to the D7 canonical four — `A1_BACKEND` (API/service substrate, build-first) /
> `A2_AI_PRODUCT` / `A3_AUTOMATION` / `A4_SAAS` — add the orthogonal `owner: {RIG-internal, client}`
> field to `AppSpec`, and commit `app_studio/contracts/app_spec.schema.json` (JSON Schema draft
> 2020-12) as the frozen, versioned boundary — with `test_011_spec_schema_valid` proving every
> `data/examples/*.json` validates against it and `AppSpec.to_dict()` is byte-identical across two
> `parse()` calls of the same text (the D3 floor for the schema itself, 05 §11).**

This is the correct P1 first action *because* it is the artifact everything else keys off (MODEL is
the routing key for every branch), it is the cheapest possible moment to get the lettering right,
and its proof gate (`python3 -m app_studio.regression.run_all` → "8/8 real tests pass", exit 0) is
already specified in `07` P1 and runs green at 6/6 today.

---

*Master Spec · Step S closure · 2026-06-04. Index + coherence verdict + consolidated must-fix +
P1 GO/NO-GO. All claims cited to the four red-team reports, D1–D7, the canonical MODEL, and the
verified code floor. No numbers invented. ProofPacket or it did not happen.*
