# TIER-0 VERIFICATION — RIG App Studio spec freeze gate

**Date:** 2026-06-04 · **Role:** independent verification that the three Tier-0 must-fixes
(MASTER-SPEC MF-1, MF-2, MF-3) landed across `02-spec/01..07`, EVENT-SCHEMA.md, and the code
floor — the gate that unblocks P1. **Verdict at bottom.**

Method: full-corpus grep for surviving dead FORK-1 archetype references; per-section read of the
archetype identities; confirmation that 05 freezes a clean enum + owner + EVENT-SCHEMA reference;
confirmation 07 has an A2 AI-product phase; confirmation EVENT-SCHEMA.md is canonical; execution of
the regression suite.

---

## A. All sections use the D7 four + owner flag — ✅ PASS

D7 canonical identities (the ONLY legal set):
`A1_BACKEND` (FastAPI spine, build-first) · `A2_AI_PRODUCT` (AI-native, sandboxed Z3 runtime AI) ·
`A3_AUTOMATION` (automation webapp) · `A4_SAAS` (full-stack SaaS) — each × orthogonal
`owner: {RIG-internal | client}`.

| § | Identities used | Owner flag | Dead FORK-1 in body? |
|---|---|---|---|
| **01** lattice | A1_BACKEND · A2_AI_PRODUCT · A3_AUTOMATION · A4_SAAS (L2 §140, §4.1) | yes (`× owner`) | No — only a purge notice (§23) |
| **03** archetypes | §03.1 A1 backend · §03.2 A2 AI product · §03.3 A3 automation · §03.4 A4 SaaS | yes (§03.0.2) | No — Refine/Astro/Decap are **subordinated OSS-reuse detail under A3/A4** (D7-sanctioned re-map), not archetype identities |
| **04** proof/KPI | A1_BACKEND · A4_SAAS · A3_AUTOMATION · A2_AI_PRODUCT (gate matrix §150) | yes (`owner_gated:[client]`) | No — only the purge-directive header (§15) |
| **05** contracts | frozen `Archetype` enum (§124-128) | yes (`Owner` enum §131, `owner` field §153) | No — purge notice §15 only |
| **07** build-plan | P2=A1 · P4=A4→A3→**A2 AI product** | yes (owner overlay §467) | No — purge notice §16 + Refine/Astro as A3/A4 OSS detail |
| **02** boundary | letter-agnostic (zones Z0–Z3) | n/a | No |

**Confirmed:** the only place "A2 backend / A1 SaaS / A3 admin / A4 CMS" survives is inside
explicit purge/correction directives and the historical `redteam/` reports (which are *supposed*
to describe the dead set). Final grep for any LIVE dead-enum token returned **NONE**.

**One staleness defect found and FIXED during this pass:** `03-archetypes.md` carried a stale
`FLAG F0` (§03.−1 and the §03.6 register row) still asserting that 05/07 "use the pre-D7 letters"
and that build phases "carry over unchanged." Both were factually false post-re-letter and violated
MF-1d (which orders that claim retracted). Both occurrences are now marked **RESOLVED**, with the
"carry over unchanged" claim explicitly retracted (the AI-product archetype is structurally net-new).

---

## B. 05 freezes a clean Archetype enum + owner + references EVENT-SCHEMA.md — ✅ PASS

`05-contracts-schema.md`:
- **Enum (§2, lines 124-128):** `class Archetype(str, Enum)` = `A1_BACKEND="a1_backend"` /
  `A2_AI_PRODUCT="a2_ai_product"` / `A3_AUTOMATION="a3_automation"` / `A4_SAAS="a4_saas"`. Clean D7
  four, str-Enum, no dead value.
- **Owner (§131):** `class Owner(str, Enum)` = `RIG_INTERNAL` / `CLIENT` — orthogonal flag, NOT a 5th
  archetype.
- **Default (§152-153):** `archetype: Archetype = Archetype.A1_BACKEND` (the build-first substrate —
  MF-1b satisfied; the dead `A1_SAAS` default is gone). `owner: Owner = Owner.RIG_INTERNAL`.
- **owner realization wired through schema:** `AuthSpec.multi_tenant` (§377) + `ModelSpec.is_tenant_scoped`
  (§242) are the owner=client half of the switch — "build-for-a-client is a config switch, not a
  rebuild" now has schema fields (was MF-1c's gap).
- **A2 invariant:** `archetype == A2_AI_PRODUCT ⇒ runtime_ai is not None` (§454).
- **Event source (§18-19):** "Canonical event source: EVENT-SCHEMA.md (MF-2). §8 no longer defines
  the event vocabulary — it references EVENT-SCHEMA.md and does not redefine it." ✅

---

## C. 07 has an A2 AI-product phase — ✅ PASS

`07-build-plan.md`:
- **P4c (§425-453): "A2 (AI product, build-last — the previously-missing phase)."** Creates
  `app_studio/archetypes/a2_ai_product/` (inherits full A1 backend skeleton + sandboxed Z3 runtime-AI
  service: cache-fronted / rate-limited / fail-closed, D4), `.../evals/` (AI eval harness), optional
  product UI, and wires the A2 DoD gates (the `G19` family).
- Build order is D7-correct: **P2 = A1 substrate**, **P4 = A4 → A3 → A2** (A2 build-last because it
  layers the AI service on a hardened A1).
- ISC-EVAL ledger entry (§84-85) tracks the A2 eval-threshold + fail-closed gate. The previously-fatal
  "ZERO AI-product phase" breach (MF-1a) is closed.

---

## D. EVENT-SCHEMA.md exists and is canonical — ✅ PASS

`02-spec/EVENT-SCHEMA.md` (19 KB) exists. It is the single source of truth resolving MF-2:
- One-sentence law: the engine emits an append-only, ordered, content-addressed JSONL event log;
  every event is one of the closed, dotted-`kind` types defined there; no consumer invents an event,
  **no other spec file defines a competing event type.**
- Adopts **06's dotted `node.*` vocabulary** per MF-2 (renderer is the hardest constraint).
- 05, 06, 07, and the shell now **reference** this file; none redefines the vocabulary. The prior
  three-incompatible-definitions collision (05 flat snake / 06 dotted / 07 PascalCase + 04 GateResult)
  is resolved.

---

## E. No-AI lint exists and the regression passes — ✅ PASS

- **Lint exists:** `app_studio/checks/check_no_ai_in_deterministic_zone.py` (the B1/B2/B15 static-import
  guard — no model-client import reachable from Z0/generator/verify modules).
- **Wired as a real test:** `regression_011 no_ai_in_deterministic_zone` — status `pass`, `stub: false`,
  severity `critical`. This is the MF-3 deliverable: the guard exists *before* the first LLM client, as
  a real (non-vacuous) regression, not a re-tagged "already satisfied" stub.
- **Regression run** (`python3 -m app_studio.regression.run_all`):
  - **`"headline": "7/7 real tests pass"`**, `real_tests: 7`, `real_passed: 7`, `real_failed: 0`,
    `failed: 0`, `coverage_floor_ok: true`, **exit 0**.
  - The coverage floor moved 6 → 7 (the no-AI lint is the new 7th real test). 4 deferred stubs remain
    honest SKIPs (never counted as proof).
  - (Benign warning only: `essence check unavailable: No module named 'services.essence'` — readme_writer
    optional dependency, unrelated to Tier-0.)

> Note on the code-side `Archetype` enum: it is **frozen in the spec** (05 §2) but not yet written into
> `app_studio/`. That is correct and expected — Tier-0 is the **spec-freeze gate**, and the *first P1
> action* (MASTER-SPEC §6) is to write that exact enum into code. The code-side proof obligations for
> Tier-0 are (1) the no-AI lint and (2) a green floor — both confirmed present and green.

---

## VERDICT

| Check | Result |
|---|---|
| (a) all sections use D7 four + owner flag | ✅ PASS (one stale `03` F0 flag found + fixed) |
| (b) 05 freezes clean enum + owner + references EVENT-SCHEMA | ✅ PASS |
| (c) 07 has an A2 AI-product phase | ✅ PASS (P4c) |
| (d) EVENT-SCHEMA.md exists + canonical | ✅ PASS |
| (e) no-AI lint exists + regression passes | ✅ PASS (7/7 real, exit 0) |

**TIER-0: DONE.** All three Tier-0 must-fixes (MF-1 re-letter + AI-product injection, MF-2 one event
schema, MF-3 no-AI lint before first LLM commit) are landed across the corpus and proven against the
code floor. The only outstanding item — a stale F0 flag in `03` — was corrected during this
verification.

**P1: GO.** The exit condition in MASTER-SPEC §6 is met. The frozen artifacts (the `Archetype` enum,
the `owner` field, the schema, the one event vocabulary, the no-AI-in-Z0 guard) are correct and
self-consistent. P1's first action — write the D7 enum + `owner` into
`app_studio/agents/spec_parser.py` and commit `app_studio/contracts/app_spec.schema.json` as the
frozen boundary — is now safe to execute without risking a re-freeze.

---

*TIER0-VERIFY · 2026-06-04 · independent spec-freeze verification. Grep + per-section read + live
regression. ProofPacket: `7/7 real tests pass`, exit 0.*
