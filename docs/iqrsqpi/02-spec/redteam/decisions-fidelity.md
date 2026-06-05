# Red-Team — Dimension: FIDELITY TO LOCKED DECISIONS (D1–D7 + INTENT)

**Verdict: SHAKY.** The *canonical model* (`03-archetypes-MODEL.md`) and its deep
expansion (`03-archetypes.md`) honor D7, and `02-det-prob-boundary.md` + `06-visual-shell.md`
honor D1–D6 faithfully. But **four of seven spec sections (01, 04, 05, 07) still carry the
DEAD pre-D7 backlog** — the exact FORK-1 product set D7 was written to kill — and the
*executable build plan* (`07`) would, if run as written, build the **wrong four products**
with **no AI-product archetype at all**. `03` self-declares this drift as a minor
"letter re-mapping," which materially understates it. This is not cosmetic; it is a
fidelity breach in the load-bearing structural doc (`01`) and the plan-of-record (`07`).

Severity scale: **CRITICAL** (a locked decision is violated in a doc that drives the build)
· **HIGH** (drift will produce wrong output unless caught) · **MED** (inconsistency / honesty
gap) · **LOW** (cosmetic / tracked).

---

## What the spec gets RIGHT (refutation attempts that FAILED)

These I tried hard to break and could not. Credit where due — they are SOLID.

- **D7 archetype re-author is correct in the canonical pair.** `03-archetypes-MODEL.md`
  and `03-archetypes.md` define exactly **4 app-type archetypes** — A1 API/service backend,
  A2 AI product (net-new), A3 automation webapp, A4 full-stack SaaS — with **owner as an
  orthogonal `{RIG-internal, client}` flag** (`03.0.2`, gates G-OWNER-1/2), explicitly
  "4 archetypes, not 8." This matches D7 verbatim. ✔
- **AI = archetype AND capability is honored** in the canonical pair + `02`. A2 is the
  first-class AI-native archetype; the **runtime-AI capability is the reusable Z3 flag**
  (`02` §Z3 table line 51; `03.2.6`) that A1/A3/A4 can switch on — D4's
  sandboxed/cache-fronted/rate-limited/fail-closed, **never** in the generator/control/
  verification path. `02` B15 even adds a test (`test_artifact_runtime_no_model_calls`). ✔
- **D2 (compile-time AI) is faithful** — `02` line 24: "LLM is a compile-time tool, never a
  runtime dependency, never part of the generator's control or verification path." ✔
- **D6 visual shell IS the 3-lens model, correctly.** `06` builds GUIDED-TRUST /
  MISSION-CONTROL / IDE-DENSE as three **folds over one append-only typed event stream**,
  with flip-switch + split/dual-pane + shared cursor, Guided-Trust as the shareable export.
  It correctly *retires* the old "pick one winner" FLAG (D6 superseded it) and even
  **corrects the mocks** where they violate a locked decision (guided-trust's enabled
  "Accept hunk" → forced disabled to honor V1=spectator). This is the strongest section. ✔
- **D1 (own-Stripe MIT)**, **D3 (tiered repro)**, **D4 (runtime-AI carve-out)**, **D5 (copy
  patterns, no framework coupling)** are all stated correctly where they appear. ✔
- **No invented numbers** in `03`/`06`; both explicitly refuse to fabricate (`03` line 13,
  `06` §1 "every number in the mocks is illustrative"). Honors the doctrine + Round-1's
  fabrication catches. ✔

So the *intent* is internalized. The failure is **propagation**: the locked model did not
reach four of the seven sections.

---

## FINDINGS (graded)

### F-1 — CRITICAL — The executable build plan (`07`) builds the WRONG four products
`07-build-plan.md` P4 (line 262–290) reads literally:
> "**A1** SaaS web app … **A3** Refine admin/CRUD … **A4** Astro/Payload CMS"
and P2 (line 67, 136) = "**A2 FastAPI backend**." These are the **dead FORK-1 identities**
D7 explicitly superseded ("Supersedes the wrong-backlog FORK-1 set (A1 SaaS / A2 backend /
A3 admin / A4 CMS)"). Worse: **`07` contains ZERO AI-product phase** (`grep` for
AI-product/AI-native archetype in `07` = 0 hits). D7's net-new A2 (AI product) — the whole
reason for the re-author — **does not exist in the plan of record**. The owner=client flag
appears only as "multi-tenant" sprinkled into the old A1=SaaS, not as the orthogonal axis.
**If P4 is executed as written, RIG builds SaaS+admin+CMS and never builds the AI product.**
This is a direct, build-driving violation of a locked decision. → **MUST re-author `07` P2/P4
to the D7 four (A1 backend-first → A4 SaaS → A3 automation → A2 AI product) + the owner flag.**

### F-2 — CRITICAL — `01-architecture-lattice.md` (the structural spine) bakes the dead set in
`01` L2 (line 110): "ARCHETYPE TEMPLATES  **A1 SaaS · A2 FastAPI · A3 Refine · A4 Astro/CMS**"
and §4.1 (line 219–221): "**A2 (FastAPI backend) … builds first**; A1/A3/A4 are
backend-plus-a-frontend-skin." This is the pre-D7 lettering AND the pre-D7 product identities,
embedded in the doc every other section treats as the architecture source of truth (`03`,
`06` both cite `01-architecture-lattice.md`). It has **0 hits** for D7, MODEL, owner, or
AI-product. The "A1/A3/A4 = A2 + skin" thesis (line 220, risk-row 3 line 402) is **structurally
wrong under D7**: A2 (AI product) is NOT a frontend skin over a backend — it adds a runtime
AI service layer + eval harness (`03.2`). The lattice's core decomposition assumption is built
on the dead model. → **MUST re-letter + re-identify L2 and §4.1; the "skin over backend"
generalization fails for the AI-product archetype.**

### F-3 — HIGH — `03`'s own drift-flag UNDERSTATES the breach (honesty gap)
`03` line 37–42 flags the sibling drift but frames it as benign: *"only the archetype labels
drift … zone model, BackendSpec, gate taxonomy, and build phases are letter-agnostic and carry
over unchanged."* **This is false in two ways:**
(a) It is **not just labels** — the old set has **no AI-product archetype** and carries dead
*product identities* (SaaS/admin/CMS), which D7 killed outright. Re-lettering A2→A1 does not
conjure the net-new AI-product archetype into `01/04/05/07`; that archetype is simply absent.
(b) "Build phases carry over unchanged" is **contradicted by F-1**: `07` P4's phases ARE the
old products; they do not carry over — they must be rewritten. Calling a CRITICAL structural
gap a tracked-letter-nit (F0) risks it being deferred indefinitely. → **MUST upgrade the `03`
flag to CRITICAL and stop claiming the phases are letter-agnostic.**

### F-4 — HIGH — `04`, `05` propagate dead identities into gates + schema
`04-proof-kpi-gates.md` (line 120, 387, 588) routes gates by the **old products**: "A4 CMS
N/A", "A2 backend", "A4 (CMS) skips G10". `05-contracts-schema.md` (line 48, 153, 428) pins
the data model to "**A2 (FastAPI backend, BUILD FIRST)**" and "**A3 admin/CRUD**." A gate
matrix and a contract schema keyed to archetypes that no longer exist will mis-apply gates
(e.g. an AI-product eval gate has no home; the A2-G11..G13 eval/fail-closed/cache gates from
`03.2` are absent from `04`). → **MUST re-map `04` gate↔archetype matrix and `05` archetype
references to the D7 four; add the A2 AI-eval/fail-closed/cache gates to `04`.**

### F-5 — MED — Owner=client axis missing everywhere except the canonical pair
The orthogonal `{RIG-internal, client}` flag (D7 Axis 2) — white-label theming, schema-per-
tenant, per-tenant isolation as *config not rebuild* — exists only in `03.0.2`. `01/04/05/07`
either omit it or smuggle "multi-tenant" into the old A1=SaaS as if tenancy were SaaS-specific.
Under D7 tenancy is an **owner-flag concern on ANY archetype**, not a property of one product.
→ **SHOULD thread the owner flag through `01` (lattice), `04` (G-OWNER gates), `07` (a
build-order note: owner=client added after A1+A4 solid, per MODEL line 43).**

### F-6 — MED — `06` is faithful but two FLAGs touch a locked decision boundary
`06` is the most faithful section, but: **FLAG-C** (template-attached "why" rationale =
provenance vs banned narration) sits right on the D6/FORK-3 "never narrate" law. The spec's
lean (provenance, because it's a fixed property of a vetted template, not the live run) is
reasonable and self-consistent, but it is **un-adjudicated** and the entire moat's integrity
claim rests on it. **FLAG-A** (`ts_mono` in/out of the replay-determinism hash) touches D3's
reproducibility binding — if mis-set, replay stops being byte-identical. Neither violates a
decision *yet*; both must be closed before `06` counts as locked. → **SHOULD get Mike's
explicit call on FLAG-C (narration boundary) and FLAG-A (repro hash) — they are decision-
adjacent, not mere detail.**

### F-7 — LOW — INTENT "~4 archetypes, each as deep as a single-product" — A2 has no depth proof
INTENT: "fixed set of ~4 archetypes, each built as deep and bulletproof as a single-archetype
product." `03.2` (F7, line 387–391) honestly admits A2's spine/grade is **UNVERIFIED** (Round-1
graded no AI archetype) and forbids inventing benchmarks. That honesty is correct and is NOT a
fidelity violation — but it means the **net-new archetype that defines D7** is the least-proven
of the four against the INTENT depth bar. → **NOTE: A2 needs a Round-2 grading lane before it
can claim "as deep as #1," or the INTENT promise is unmet for 1 of 4.**

---

## Why "SHAKY" not "WEAK", and not "SOLID"
- Not **SOLID**: a locked decision (D7) is contradicted in the *plan of record* (`07`) and the
  *structural spine* (`01`) — and the net-new AI-product archetype is absent from both. That is
  a real, build-driving breach (F-1, F-2), not a quibble.
- Not **WEAK**: the canonical model is correct, D1–D6 are faithfully encoded where they live,
  the drift is **localized, named, and mechanical to fix** (re-letter + re-identify 4 docs;
  inject the A2 AI-product phase/gates), and `03` already flags it (just under-graded). The
  foundation is right; the propagation is incomplete.

A studio built from `07`/`01` as they stand today ships the wrong four products. That is the
fragile-studio outcome this dimension exists to prevent. Close F-1..F-4 and re-grade.
