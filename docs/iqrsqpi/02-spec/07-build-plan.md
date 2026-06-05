# Spec §07 — The Phased Build Plan (Executable Ultra Plan)

Run under [../../process/IQRSQPI-ENGINEERING.md](../../process/IQRSQPI-ENGINEERING.md).
Step **S** (Spec) section 07. This is the **executable** half of the spec: it sequences
the locked architecture into seven dependency-ordered phases that drive autonomous
implementation. Every line is tagged **AUTO** (high-confidence, build directly) /
**DRAFT** (build but expect Mike to eyeball) / **FLAG** (needs a call before/at build).

This plan does **not** relitigate the locked decisions
([../decisions-log.md](../decisions-log.md) D1–D7) or the canonical archetype model
([03-archetypes-MODEL.md](./03-archetypes-MODEL.md)). It turns them into files.

> **RE-AUTHOR NOTICE (MASTER-SPEC MF-1a, the most severe breach — read first).** This file
> was **re-authored 2026-06-04** against the **D7 canonical archetype model**. The previous
> revision built the **WRONG four products** (it used the dead FORK-1 set: `A2`=backend,
> `A1`=SaaS frontend, `A3`=Refine-admin, `A4`=Astro/CMS) and had **ZERO AI-product phase** —
> a studio run as written shipped SaaS+admin+CMS and **never built the AI product**. That set
> is **purged**. The canonical four (D7, [03-archetypes-MODEL.md](./03-archetypes-MODEL.md),
> deep-specced in [03-archetypes.md](./03-archetypes.md)) are:
>
> | Letter | Archetype | Build order | What it is |
> |---|---|---|---|
> | **A1** | **API / service backend** | **1st (substrate)** | The typed FastAPI spine; A2/A3/A4 all sit on it. |
> | **A4** | **Full-stack web app / SaaS** | 2nd | Auth + DB + billing + portal + public site (own-Stripe, D1). |
> | **A3** | **Automation webapp** | 3rd | Workflow / integration / scheduler / dashboard (jobs + connectors + control-UI). |
> | **A2** | **AI product** | **4th (build-last)** | AI-native (chat / RAG / agent); runtime AI **is** the product (sandboxed Z3, D4) + eval harness. |
>
> **Owner is an orthogonal flag, not a phase** (D7 Axis 2): `owner ∈ {RIG-internal, client}`.
> `client` adds white-label theming + multi-tenancy + per-tenant isolation **as config** on
> the same skeleton — it is woven into the data model (P1) and the archetype packs (P2/P4),
> never a separate build. **4 archetypes, not 8.**
>
> **Events:** all event references in this plan are aligned to the **single canonical
> [EVENT-SCHEMA.md](./EVENT-SCHEMA.md)** (MF-2). P7 no longer defines a competing
> `stream/events.py` PascalCase set — it **implements** `app_studio/runtime/events.py`
> per EVENT-SCHEMA.md.

---

## 0. How to read this section

Each phase has the same shape:

- **Goal** — one sentence; the slice this phase ships.
- **Why here (dependency order)** — what it unblocks / what it needs first.
- **Files to create/modify** — exact paths under `app_studio/` (and a few repo-root paths).
- **Proof gate** — the *exact command* whose green exit proves the phase done. ProofPacket
  or it did not happen ([INTENT.md](../../process/INTENT.md) law).
- **ISC covered** — which **Intermediate Success Criteria** this phase retires. ISC are
  drawn from the three load-bearing sources so the plan traces back to graded research:
  - **KPI-1…KPI-12** = the 12-item KPI bar (deploys+runs+scales reproducibly) from
    [../01-Q-R-round1.md](../01-Q-R-round1.md) §"KPI bar".
  - **D1…D7** = the locked decisions in [../decisions-log.md](../decisions-log.md).
  - **P-persona** = the persona-panel lens the gate satisfies (DevOps, backend-architect,
    security, QA, AI-codegen-expert, etc.).

### ISC ledger (the criteria the 7 phases must collectively retire)

> **AUTO.** Sourced from the 12-item KPI bar (round-1, graded HIGH). Renumbered ISC-1…ISC-12
> for this plan; the mapping is 1:1 with the round-1 KPI list and is *not* an invented bar.

| ISC | Criterion (from KPI bar) | Retired in phase |
|---|---|---|
| ISC-1 | Build-once-deploy-everywhere (12-factor); config from env only | P2, P6 |
| ISC-2 | ONE golden deploy path per archetype | P6 (P2 backend) |
| ISC-3 | Safe migrations (expand→backfill→contract) | P2 |
| ISC-4 | Decoupled image+schema rollback | P2, P5 |
| ISC-5 | Mandatory ephemeral-env gate (DB→migrate→seed→boot→/health 200→e2e→teardown) | P3 |
| ISC-6 | Executed k6 load gate that **fails the build** | P3 |
| ISC-7 | Baked-in OTel observability over a RIG-owned event schema | P2, P7 |
| ISC-8 | Reproducible CI/CD (pinned installs, SHA-pinned actions, SBOM, SLSA L2) | P3, P6 |
| ISC-9 | Enforced secrets contract (reference+vault, never raw env in artifact) | P1, P6 |
| ISC-10 | Fleet isolation (schema-per-tenant) | P2 (A1 substrate); owner=client wiring P4 |
| ISC-11 | AI-free patch lane (CVE bumps never re-roll the LLM) | P3, P5 |
| ISC-12 | "Done" = hard AND, hash-bound into the ProofPacket | P3 (backbone) |

Cross-cutting ISC tracked but not KPI-numbered:

- **ISC-MUT** — mutation-testing gate on generated tests (vacuously-green guard). → P3.
- **ISC-PROV** — decision-provenance render (the moat). → P7.
- **ISC-OWNER** — owner=client isolation (white-label + multi-tenant + per-tenant isolation,
  D7 Axis 2): theme determinism (G-OWNER-2) + tenant isolation (G-OWNER-1). → P1 (schema
  field) + P4 (wiring) + P3 (gate applies under the backbone).
- **ISC-EVAL** — A2 eval-threshold gate + fail-closed proof for the runtime-AI product
  (the A2 analog of the k6 load gate; §03.2.5). → **P4 (the A2 phase)**.

---

## 1. Phase map at a glance

> **AUTO.** Order is the locked build order from
> [03-archetypes-MODEL.md](./03-archetypes-MODEL.md) §"Build order implication" +
> [../decisions-log.md](../decisions-log.md). **A1 (backend substrate) is built and hardened
> first** — it is the load-bearing spine under every other archetype. Then A4 (the broadest
> CRUD surface), then A3 (automation), then **A2 (AI product, which layers the sandboxed AI
> service on A1)**. The owner=client flag is added once A1+A4 are solid. Each phase ends:
> build → adversarial red-team → verify (real proof gate) → commit. No phase advances on a guess.

```
P1  Contracts + spec schema            (the deterministic boundary; everything keys off it)
P2  A1 API/service backend tier        (the load-bearing substrate — BUILD FIRST per D7/D2)
P3  Determinism / DoD proof backbone   (the hard-AND gate that makes "done" non-negotiable)
P4  A4 → A3 → A2 archetypes            (the other three spines; A2 = the AI product, build-last)
P5  Dormant operate lane + `arm` verb  (generate/operate split; outward actions stay disarmed)
P6  Cloud adapter (portable floor + Fly) (ONE golden deploy path; floor stays portable)
P7  Visual Tauri shell                 (spectator + replay; renders the provenance moat)
```

**Critical path:** P1 → P2 → P3 are strictly serial (each is the substrate for the next).
**P4 is ordered, not free fan-out:** A4 and A3 are mutually independent and parallelizable
once P3 is green, but **A2 layers the sandboxed AI service on the A1 substrate** and is
build-last within P4 (it needs A1 hardened, not A4/A3). P5, P6, P7 each depend only on P3
(+ at least the A1 substrate from P2) and can run in parallel lanes.

---

## P1 — Contracts + spec schema (the deterministic boundary)

**Goal.** Make the spec a *typed, versioned, validated* object — with the **D7 canonical
archetype enum + the orthogonal `owner` flag** frozen correctly — and pin the OpenAPI seam
so the Python↔TS boundary (D2) is deterministic before any generator writes a line of an
archetype.

**Why here (dependency order).** D2 makes "schema-first = the deterministic boundary." The
`Archetype` enum and the `owner` axis are what **every** downstream branch keys off (MODEL is
the routing key). If the spec and the contract envelopes are loose dicts (today `AppSpec` is a
plain dataclass, `run_envelope.yaml` is untyped YAML), every downstream phase inherits that
looseness. P1 is the schema floor everything else stands on. Needs nothing; unblocks all of P2–P7.

**Files to create/modify (under `app_studio/`):**

- **CREATE `app_studio/contracts/app_spec.schema.json`** — JSON Schema (draft 2020-12) for
  `AppSpec`: `name`, `name_slug`, `archetype ∈ {A1_BACKEND, A2_AI_PRODUCT, A3_AUTOMATION,
  A4_SAAS}` (the **D7 canonical four** — NOT the dead `A1_SAAS`/`A2_BACKEND`/`A3_ADMIN`/`A4_CMS`),
  `owner ∈ {RIG-internal, client}` (the orthogonal D7 Axis-2 flag, default `RIG-internal`),
  `pages[]`, `components[]`, `integrations[]`, `theme`, `entities[]` (the data layer, consumed
  by `models.py.j2`), `auth_model`, `tenancy ∈ {single, schema_per_tenant}`,
  `capabilities.runtime_ai: bool` (the D4/Z3 flag A1/A3/A4 can switch on; §03.2.6). **AUTO.**
- **MODIFY `app_studio/agents/spec_parser.py`** — re-letter the `Archetype` enum to the D7
  canonical four (`A1_BACKEND` / `A2_AI_PRODUCT` / `A3_AUTOMATION` / `A4_SAAS`); **fix the
  default away from the dead `A1_SAAS`** (default `A1_BACKEND`, the substrate, or "ambiguous →
  require explicit" per §05 DRAFT); add `owner` + `entities[]` + `capabilities` extraction;
  add `AppSpec.validate()` that checks the parsed object against the JSON Schema and raises
  `StudioError` on mismatch (fail-fast at the boundary, per ECC `coding-style` input-validation
  rule). Keep it a pure, no-LLM, deterministic parse. **AUTO.**
  > **Aligns §05 (MF-1b):** §05's `Archetype` enum (`A1_SAAS`/`A2_BACKEND`/`A3_ADMIN`/`A4_CMS`,
  > default `A1_SAAS` at `05:115`) is the dead FORK-1 set — P1 re-letters it to the D7 four and
  > adds `owner` to `AppSpec`. This is the single frozen enum; getting it right here is the
  > cheapest moment.
- **CREATE `app_studio/contracts/run_envelope.schema.json`** + **CREATE
  `app_studio/runtime/run_envelope.py`** — a frozen dataclass mirror of `run_envelope.yaml`
  with `run_id`, `archetype`, `owner`, `current_node`, `proofpacket_ids`, `cost`, `status`,
  `artifacts[]`. Replaces reading raw YAML at runtime. **AUTO.**
- **CREATE `app_studio/contracts/proofpacket.py`** — `ProofPacket` dataclass: `run_id`,
  `spec_hash`, `artifact_sha256`, `gates: dict[str,bool]`, `done: bool` (the hard-AND of all
  gates), `created_at`, `emitted_by`. `done` is computed, never set. **AUTO.**
  > **MF-4 path reconciliation:** `04-proof-kpi-gates.md` references `proof/proofpacket.py`;
  > this plan + §05 put it at `contracts/proofpacket.py`. **Canonical home = `contracts/proofpacket.py`**;
  > 04 is re-pointed to it (no second copy).
- **CREATE `app_studio/contracts/secrets_contract.py`** — declares the **reference-not-raw**
  secrets rule (ISC-9): generated apps may emit `SECRET_REF=vault://...` placeholders, never a
  literal secret; a `scan_for_raw_secrets(tree)` helper that fails on anything matching a
  high-entropy/`sk-`/`AKIA` pattern in generated output. **DRAFT** (entropy thresholds + the
  real pinned scanner per MF-9 to tune at P3/P6).
- **CREATE `app_studio/contracts/openapi_seam.py`** — the D2 seam contract: a function that,
  given a FastAPI app object, dumps `openapi.json` deterministically (sorted keys, pinned
  `openapi` version field) so the TS client is generated from a stable artifact. **DRAFT**
  (depends on P2 app existing; stub the interface here, wire in P2).
- **CREATE `app_studio/runtime/events.py`** (the Pydantic event models) — **implement the
  canonical event vocabulary per [EVENT-SCHEMA.md](./EVENT-SCHEMA.md)** (the five dotted
  families `run.* · node.* · node.code.* · decision.* · proof.*`, `extra="forbid"`, `frozen`).
  This is the single home of the event types; §05 §8's inline `StudioEvent`/`EventKind` and the
  old 07 `stream/events.py` are **superseded** by this file (MF-2). The emitter/sink wiring lands
  in P3/P7; P1 freezes the **schema** so it is part of the frozen contract surface. **AUTO.**
- **MODIFY `app_studio/regression/run_all.py`** — add `test_011_spec_schema_valid`
  (every example in `data/examples/*.json` validates against `app_spec.schema.json`, including
  a fixture per canonical archetype AND an `owner=client` fixture) and
  `test_012_proofpacket_hard_and` (a ProofPacket with one false gate has `done == False`).
  Raise `MIN_REAL_TESTS` 6 → 8. **AUTO.**

**Proof gate (exact command):**
```bash
cd /Users/mikerodgers/rig-app-studio && python3 -m app_studio.regression.run_all
# MUST print "8/8 real tests pass", coverage_floor_ok: true, and exit 0
```
> **AUTO.** The suite already runs green at 6/6 (verified: exit 0). P1 adds two real tests and
> raises the floor; green proves the **D7 archetype enum + owner flag**, the canonical event
> schema, and the ProofPacket hard-AND exist and bite.

**ISC covered:** ISC-9 (secrets contract declared), ISC-12 (ProofPacket hard-AND type exists),
ISC-OWNER (the `owner` field is frozen into the schema). **P-persona:** backend-architect
(typed boundary), security (secrets reference rule), AI-codegen-expert (schema-first det
boundary, D2/D3; the D4/Z3 `capabilities.runtime_ai` flag declared).

> **FLAG.** The first P1 action is the **re-letter to the D7 canonical four + add `owner`**
> (MASTER-SPEC §6 first action). Freezing the dead enum here is the most expensive class of
> error this whole studio exists to prevent — do it once, correctly.

---

## P2 — A1 API/service backend tier (the load-bearing substrate)

**Goal.** A single deterministic template set that generates a **typed FastAPI service +
SQLAlchemy 2.0 / SQLModel data layer + Alembic expand→backfill→contract migration scaffold +
OpenAPI export + OTel hooks**, from an `AppSpec` with `archetype: A1_BACKEND`, with **zero
model calls at generation**. This is the substrate **A4/A3/A2 all sit on**.

**Why here (dependency order).** D7/D2/locked context: **A1 (API/service backend) is BUILD
FIRST** — it is the substrate the other archetypes consume over the OpenAPI seam. Needs P1's
`entities[]` and the OpenAPI-seam contract. Unblocks P3 (P3 load-tests a real A1 app) and P4
(A4/A3 talk to an A1-shaped backend; A2 layers its sandboxed AI service onto A1).

**Files to create/modify (under `app_studio/`):**

- **CREATE `app_studio/archetypes/a1_backend/__init__.py`** — `generate(spec, target_dir)`
  entry, mirroring the `scaffold_generator.create()` signature so `studio.py` can route by
  archetype. **AUTO.**
- **CREATE `app_studio/archetypes/a1_backend/templates/`** (Jinja2, RIG-owned per **D5** —
  *copy* `fastapi/full-stack-fastapi-template` patterns, do **not** couple to the framework;
  see §03.1.3 OSS table + license carve-outs):
  - `main.py.j2` — FastAPI app factory, `/health` + `/readyz` (return 200 + version), router
    include. **AUTO.**
  - `models.py.j2` — SQLAlchemy 2.0 / SQLModel tables from `spec.entities[]`. **AUTO.**
  - `schemas.py.j2` — Pydantic v2 request/response per entity (the typed API surface). **AUTO.**
  - `crud.py.j2` — repository-pattern CRUD per entity (ECC `patterns` repository rule). **AUTO.**
  - `routers/{entity}.py.j2` — typed CRUD routes; **auth dependency injected by template (Z1)**
    when `spec.auth_model != none` — structural authz, the AI never writes the auth filter
    (§02 §7, §03.1.1). **AUTO.**
  - `deps.py.j2` — auth dependency, `current_user`, pagination params. **AUTO.**
  - `tenancy.py.j2` — **emitted ONLY when `owner=client`** (D7 Axis 2): schema-per-tenant
    isolation (ISC-10 / G-OWNER-1). **DRAFT.**
  - `db.py.j2` — engine + session; DSN from env only (ISC-1, 12-factor). **AUTO.**
  - `security.py.j2` — argon2 password hashing, JWT mint/verify (template, not AI). **AUTO.**
  - `alembic/env.py.j2` + `alembic/versions/0001_init.py.j2` — migration scaffold;
    **expand→backfill→contract** comment-fenced sections enforced by template (ISC-3). **DRAFT.**
  - `observability.py.j2` — OTel tracer that **exports** the RIG-owned event schema
    ([EVENT-SCHEMA.md](./EVENT-SCHEMA.md)); OTel is the export adapter, **not** the source
    schema (ISC-7, EVENT-SCHEMA §6). **DRAFT.**
  - `services/{entity}_service.py.j2` — the **Z2 AI-slot host** (narrow business-logic slots
    `A1-S1..S4`, §03.1.2); slot bodies are AI-authored at generation, everything around them is
    template. **AUTO.**
  - `pyproject.toml.j2` + `Dockerfile.j2` — pinned deps (uv lock committed); multi-stage build,
    non-root, SHA-pinned base image. **AUTO.**
  - `tests/test_health.py.j2` + `tests/test_{entity}_crud.py.j2` + `tests/test_authz.py.j2`
    (OWASP IDOR gate) + `tests/test_{entity}_service.py.j2` (slot property tests). **AUTO.**
  - `scripts/seed.py.j2` (deterministic seed for the ephemeral-env gate) + `scripts/load_test.js.j2`
    (k6 script — EXECUTED, fails the build). **AUTO.**
- **CREATE `app_studio/archetypes/a1_backend/openapi.py`** — boots the generated app
  in-process, calls `openapi_seam.dump()` (P1) → `openapi.json` artifact (the D2 seam output
  the consuming frontends key off). **AUTO.**
- **MODIFY `app_studio/studio.py`** — add archetype routing: `spec.archetype == "A1_BACKEND"` →
  `a1_backend.generate(...)`; preserve the existing Vite path as a frontend sub-mode reused by
  A4 (the current `app_studio/` Vite prototype is the seed of the **A4 frontend tier**, §03.0.1).
  Re-use `artifact_tree_sha256` for the determinism hash unchanged. **AUTO.**
- **MODIFY `app_studio/cli.py`** — `build --archetype A1_BACKEND` (+ `--owner {RIG-internal,client}`,
  default `RIG-internal`). **AUTO.**
- **CREATE `app_studio/data/examples/a1-notes-api.json`** — golden A1 substrate spec fixture
  (entities: `Note`, `Tag`; auth: jwt; tenancy: single) **and**
  `app_studio/data/examples/a1-notes-api-client.json` (same spec, `owner=client`,
  tenancy: schema_per_tenant) for owner-flag replay. **AUTO.**
- **MODIFY `app_studio/regression/run_all.py`** — `test_013_a1_replay_byte_identical`
  (build `a1-notes-api.json` twice offline → equal `artifact_sha256`, load-bearing files
  `{app/main.py, alembic/versions/0001_init.py, openapi.json}` present). Floor 8 → 9. **AUTO.**

**Proof gate (exact command):**
```bash
cd /Users/mikerodgers/rig-app-studio && \
python3 -m app_studio build --archetype A1_BACKEND --spec "$(python3 -c 'import json;print(json.load(open("app_studio/data/examples/a1-notes-api.json"))["spec"])')" --out /tmp/a1-proof && \
python3 -m app_studio.regression.run_all
# MUST: emit /tmp/a1-proof/openapi.json, "9/9 real tests pass", exit 0
```
> **DRAFT.** The CLI currently takes `--spec <text>`; P2 must accept either text or a JSON
> fixture path. If the JSON-fixture flag slips, the equivalent text-spec invocation still proves
> the gate. The byte-identical replay test (`test_013`) is the load-bearing proof.

**ISC covered:** ISC-1 (env-only config), ISC-3 (migration scaffold), ISC-7 (OTel hooks baked),
ISC-10 (schema-per-tenant available in the A1 template, wired at P4 under owner=client).
**P-persona:** backend-architect, DevOps.

> **FLAG.** "Adopt-as-is ≠ deep" (round-1 risk, §03.1 lead). The A1 template ships *structure*;
> a hardening pass (auth edge cases, N+1, pagination defaults, IDOR) is required before A1
> "counts as deep." Track as a P2 exit checklist item, not a hidden assumption.

---

## P3 — Determinism / DoD proof backbone (the hard-AND gate)

**Goal.** Turn "done" into a non-bypassable hard-AND: a generated app is DONE only if
**ephemeral-env boot/health + executed k6 load + mutation-tested generated tests + byte/behavioral
reproducibility** all pass, and the result is **hash-bound into a ProofPacket**. This is the
backbone every other archetype hardens against — including the **A2 eval/fail-closed lane**
when P4 builds the AI product.

**Why here (dependency order).** ISC-12 says done = hard AND, hash-bound. Until this exists,
P4's A4/A3/A2 have no objective "deep enough" bar and could ship structure-only spines. Needs
P2 (a real A1 app to run the gates against) and P1 (`ProofPacket` + the canonical event schema).
Unblocks P4 (each archetype must pass this backbone) and P5/P6 (operate/deploy only after DoD green).

**Files to create/modify (under `app_studio/`):**

- **CREATE `app_studio/dod/ephemeral_env.py`** — ISC-5 gate: spin a throwaway Postgres
  (Testcontainers **or**, to honor local-first, a `docker run --rm` Postgres on the RIG box) →
  run Alembic migrate → seed → boot app → poll `/health` for 200 → run generated e2e → teardown.
  **Skipping = hard fail** (returns `False`, never `True` on "couldn't start"; MF-5b). **DRAFT**
  (Testcontainers needs privileged Docker — round-1 trap; pin the `docker run` fallback).
- **CREATE `app_studio/dod/load_gate.py`** — ISC-6: run **k6 as an external tool** (k6 is AGPL —
  call the binary, never vendor it) against the booted app; parse thresholds; **fail the build**
  if p95 latency / error-rate breach. Bind the gate to a composite content hash that includes the
  k6 script + seed fixture + base-image digest (MF-5a — a static hash alone can pass at p95=400ms
  and p95=2000ms). **DRAFT** (k6 must be on PATH; gate degrades to FLAG-skip with a loud warning
  if absent → hard DoD fail, never silent-pass).
- **CREATE `app_studio/dod/mutation_gate.py`** — ISC-MUT: run `mutmut`/`cosmic-ray` on the
  generated test suite; fail if mutation score < threshold (guards AI-written-tests-and-code
  vacuous green). **Exempt-and-flag UNFILLED stubs**, never silently pass them (MF-7). **DRAFT**
  (threshold to calibrate; start at 60%).
- **CREATE `app_studio/dod/reproducibility.py`** — **D3 tiered binding**: frontend +
  backend-template files MUST be byte-identical (`artifact_tree_sha256` equal across two runs);
  AI-authored slots MUST be cached-completion byte-stable + property-tested. Reads a per-archetype
  manifest of which paths are byte-tier vs property-tier. Separates "new-slot cache miss"
  (pass: record+verify+cache) from "key-match-but-bytes-differ" (fail) per MF-8. **AUTO** (extends
  the proven Phase-0 `determinism.py`).
- **CREATE `app_studio/dod/done.py`** — the orchestrator: runs all gates, builds the `ProofPacket`
  (P1, `contracts/proofpacket.py`), sets `done = all(gates.values())`, writes `proofpacket.json`
  next to the artifact, **hash-binds** `artifact_sha256` into it, and **distinguishes
  UNFILLED-non-load-bearing from UNFILLED-on-a-golden-path** — the latter is a hard `done=false`
  (MF-7: an app full of stubs must never be a green ProofPacket). **AUTO.**
  > **MF-4 entrypoint reconciliation:** `04` names the orchestrator `app_studio.proof.run`; this
  > plan/§07 names it `app_studio.dod.done`. **Canonical = `app_studio.dod.done`** (one job, one
  > name); 04 is re-pointed.
- **CREATE `app_studio/dod/patch_lane.py`** — ISC-11 / **D4-adjacent**: an **AI-free** path that
  bumps a pinned dep + re-runs the DoD gates **without** re-invoking the generator LLM. Proves
  a CVE bump never re-rolls the model (the slot cache_key is unchanged). **AUTO.**
- **CREATE `app_studio/dod/gev_loop.py` + MODIFY `app_studio/contracts/gev_loop.yaml`** —
  resolve the **GEV-loop contradiction (MF-6)**: the deterministic DoD-AND (the §02 §8 / EVENT-SCHEMA
  §4.5 asymmetry) is the **SOLE pass-grantor**. Demote any Claude(evaluator)/Codex(verifier) roles
  to **downgrade-only advisory**; rewrite `approval_threshold` to read the deterministic DoD-AND
  (the hard-AND seal), **not** `verifier_pass`. No event/field may flip a `proof.check_result.status`
  from `fail` to `pass`. **AUTO.**
- **FIX `app_studio/smoke.py`** — `_REPO_ROOT` walks to `/Users/.omx` and raises
  `FileNotFoundError`/`PermissionError` on import (verified failure). Replace the 4×`.parent` walk
  with the `CLAUDE.md`-anchored `_repo_root()` already in `studio.py`, or write smoke artifacts
  under `target_dir`. **AUTO** (real, confirmed bug — fix before P3 gates depend on smoke).
- **MODIFY `app_studio/regression/run_all.py`** — promote the 4 deferred stubs
  (`regression_001/002/004/006`) to **real** runtime gates now that the DoD backbone exists
  (workflow-gate, proofpacket-required, generator≠verifier, approval-bypass). Add
  `test_no_event_upgrades_a_det_fail` (EVENT-SCHEMA §8) wired to the GEV resolution. Floor 9 → 13. **DRAFT.**

**Proof gate (exact command):**
```bash
cd /Users/mikerodgers/rig-app-studio && \
python3 -m app_studio.dod.done --archetype A1_BACKEND --spec-file app_studio/data/examples/a1-notes-api.json --out /tmp/a1-dod && \
python3 -c "import json;d=json.load(open('/tmp/a1-dod/proofpacket.json'));assert d['done'] is True and d['artifact_sha256'] and all(d['gates'].values()),d;print('DoD PASS',d['gates'])" && \
python3 -m app_studio.regression.run_all
# MUST: proofpacket.json with done:true, every gate true, artifact_sha256 set; "13/13 real tests pass"; exit 0
```
> **DRAFT.** On a box without Docker/k6, the gate must **fail loud** (done:false), not skip-green —
> that asymmetry IS the proof (MF-5b). CI runs this on a RIG node that has Docker + k6 (MF-13:
> name the node + make a generator-environment check a P3 precondition gate).

**ISC covered:** ISC-5, ISC-6, ISC-8 (reproducible CI assertions land here), ISC-11, ISC-12,
ISC-MUT. **P-persona:** QA/test-automation, DevOps/SRE, AI-codegen-expert (the hard asymmetry:
the verifier may only DOWNGRADE a deterministic pass, never UPGRADE a fail — §02 §8 / D-line).

---

## P4 — A4 → A3 → A2 archetypes (the other three spines; A2 = the AI product)

**Goal.** Generate the remaining three archetypes as RIG-owned deterministic templates, each
passing the **P3 DoD backbone** (so each is "deep," not structure-only), **in the D7 build
order**:
1. **A4 — Full-stack web app / SaaS** (auth + DB + **own-Stripe** per D1 + portal + optional
   public site), the broadest CRUD surface — the A1 backend **+ a Next.js frontend generated
   from the A1 OpenAPI seam** + a billing module. The current Vite prototype seeds this tier.
2. **A3 — Automation webapp** (workflow / integration / scheduler / dashboard) — the A1 backend
   **+ a job/queue/worker tier + a connector framework + a config-driven control UI** (Refine is
   the narrow D5 exception for A3's admin UI only, §03.3.3 FLAG-F3).
3. **A2 — AI product (build-last)** — the A1 backend **+ a sandboxed Z3 runtime-AI service
   (cache-fronted, rate-limited, circuit-broken, fail-closed — D4) + a versioned-prompt layer +
   an eval harness**. **Runtime AI IS the product**; it is never in the generator/control/verify
   path. This is the phase the previous plan was MISSING entirely.

The **owner=client** flag (white-label theming + multi-tenancy + per-tenant isolation, D7 Axis 2)
is wired here on the A1/A4 skeletons as **deterministic config** (theme tokens are Z1 template
data; tenancy is the A1 `tenancy.py` template) — not a rebuild.

**Why here (dependency order).** Each archetype consumes the A1 backend shape (P2) over the
OpenAPI seam (P1) and must clear the DoD bar (P3). **A4 and A3 are mutually independent →
parallelize as two lanes. A2 is build-last within P4** because it layers the sandboxed AI
service onto a hardened A1 substrate (and is the least research-backed — §03 FLAG-F7). Unblocks
P6 (a deploy path per archetype) and P7 (the shell renders all four).

**Files to create/modify (under `app_studio/`):**

### P4a — A4 (full-stack SaaS, build 2nd)

- **CREATE `app_studio/archetypes/a4_saas/`** — Next.js/TS frontend templates that consume the
  generated TS client (OpenAPI → client, P1 seam). The current `component_emitter`/`route_builder`
  Jinja templates seed `components/` + `app/(auth)/login`, etc. (§03.4.1). **AUTO.**
- **CREATE `app_studio/archetypes/a4_saas/templates/billing/`** — **own deterministic Stripe
  template** per **D1** (Zone Z1): `routers/billing.py.j2` (checkout + webhook signature verify +
  portal) + `services/billing_service.py.j2` (the one thin AI slot `A4-S1`: webhook
  event→tenant-state, idempotent, property-tested). MIT, **no paywalled ixartz billing**. Keys via
  secrets-reference (P1, ISC-9). **AUTO.**
- **CREATE `app_studio/archetypes/a4_saas/templates/tenancy/`** — schema-per-tenant wiring to the
  A1 backend (ISC-10), emitted under `owner=client`. **DRAFT.**
- **CREATE `app_studio/archetypes/a4_saas/templates/site/`** — OPTIONAL public marketing/content
  surface: Astro content collections + zod schemas (the content det boundary) + Decap (static) or
  Payload (dynamic) per §03.4.1 mode rule. **DRAFT (F4: static default; dynamic only when the spec
  implies a content API).**

### P4b — A3 (automation webapp, build 3rd)

- **CREATE `app_studio/archetypes/a3_automation/`** — the automation tier on the A1 backend:
  `jobs/queue.py.j2` + `jobs/worker.py.j2` + `jobs/schedule.py.j2` (cron/interval registry, det) +
  `jobs/tasks/{task}.py.j2` (the AI slot `A3-S1`: idempotent task body, ≤50 LOC) +
  `connectors/base.py.j2` + `connectors/{connector}.py.j2` (typed-I/O, reference-secrets). **AUTO.**
- **CREATE `app_studio/archetypes/a3_automation/templates/admin/`** — the config-driven control UI:
  **Refine resource config generation, NOT code-gen** (round-1: "config, not gen") — emit a `refine`
  resource config + a `dataProvider` pointed at the A1 OpenAPI; `accessControlProvider` maps 1:1 to
  A1 authz. RIG-owned templates per D5, with the **narrow Refine exception** bounded to A3's admin UI
  (§03.3.3 FLAG-F3). **AUTO.**
  > **DRAFT (F8):** queue/broker library + license (`arq` MIT lean default vs `dramatiq` LGPL; Redis
  > vs Postgres-as-queue) is a Round-2 pick. No throughput number asserted.

### P4c — A2 (AI product, build-last — the previously-missing phase)

- **CREATE `app_studio/archetypes/a2_ai_product/`** — inherits the **full A1 backend skeleton**
  and adds the **sandboxed Z3 runtime-AI layer** whose *scaffolding is fully deterministic* (only
  the model call itself is probabilistic, and it is fail-closed):
  - `app/ai/provider.py.j2` — model-client adapter, ONE pinned provider, SHA/version-pinned (det
    wiring). **AUTO.**
  - `app/ai/cache.py.j2` — response cache (`key = sha256(prompt+model+params)`), cache-fronted
    (D3 Tier-2 applied at runtime). **AUTO.**
  - `app/ai/ratelimit.py.j2` — per-tenant + global token-bucket (det). **AUTO.**
  - `app/ai/circuit.py.j2` — circuit-breaker → **fail-CLOSED** default (no answer beats a wrong
    answer). **AUTO.**
  - `app/ai/guardrails.py.j2` — input/output validation; PII + prompt-injection filters (det
    checks, mutation-tested). **AUTO.**
  - `app/ai/retriever.py.j2` — RAG over **pgvector** (reuses A1's Postgres; ranking is the slot
    `A2-S2 rerank`, a permutation contract). **DRAFT (F7: OSS/license unverified).**
  - `app/ai/prompts/{capability}.prompt.md.j2` — **versioned prompt templates (Z1 — RIG-owned,
    byte-stable, NOT slot-authored)**. **AUTO.**
  - `app/routers/ai.py.j2` — `/ai/{capability}` endpoints (det wiring, sandboxed handler). **AUTO.**
  - `app/services/ai_service.py.j2` — thin generation-time slot `A2-S1 orchestrate` (pure planning
    over a fixed capability enum; **no model call in the slot itself**). **AUTO.**
- **CREATE `app_studio/archetypes/a2_ai_product/evals/`** — the **AI eval harness** (the A2 analog
  of the k6 load test): `datasets/{capability}.jsonl` (golden eval set), `run_evals.py` (scored run;
  thresholds fail the build), `rubrics/{capability}.yaml` (per-capability thresholds, set at spec
  time, **no accuracy figure invented** — §03.2.5 DRAFT / F5/F7). **AUTO** (harness shape) /
  **DRAFT** (thresholds).
- **CREATE `app_studio/archetypes/a2_ai_product/templates/frontend/`** — optional product UI (Next,
  generated FROM the A1 `openapi.json`, same path as A4's frontend tier). **DRAFT.**
- **WIRE the A2 DoD gates into `app_studio/dod/`** (extends the P3 backbone for the AI product;
  §03.2.5):
  - `A2-G11 eval-threshold` (scores ≥ rubric or fail build — ISC-EVAL),
  - `A2-G12 fail-closed proof` (inject provider-down/timeout → typed "unavailable", never a
    fabricated answer),
  - `A2-G13 cache replay` (same `(prompt,model,params)` → byte-identical response),
  - `A2-G14 guardrail gate` (injection/PII fixtures blocked),
  - `A2-G15 Z3 containment` (static scan: no model-client import reachable from
    generator/control/verify modules — reuses §02 §7.1 / B1/B2/B15). **AUTO** (gate wiring) /
    **DRAFT** (thresholds).

### Shared P4 wiring

- **MODIFY `app_studio/studio.py`** — extend archetype routing to `A4_SAAS`/`A3_AUTOMATION`/
  `A2_AI_PRODUCT`; apply the `owner=client` config overlay (theme tokens + tenancy) on A1/A4. **AUTO.**
- **CREATE** golden fixtures `app_studio/data/examples/{a4-saas,a3-automation,a2-ai-product}.json`
  (+ an `a4-saas-client.json` owner=client fixture). **AUTO.**
- **MODIFY `app_studio/regression/run_all.py`** — one byte-identical-replay test per new archetype
  (`test_014_a4_replay`, `test_015_a3_replay`, `test_016_a2_replay`) + `test_017_owner_client_theme_determinism`
  (G-OWNER-2: brand-token set → stable `artifact_tree_sha256`). Floor 13 → 17. **AUTO.**

**Proof gate (exact command):**
```bash
cd /Users/mikerodgers/rig-app-studio && \
for A in A4_SAAS A3_AUTOMATION A2_AI_PRODUCT; do f=$(echo $A | tr 'A-Z_' 'a-z-'); \
  python3 -m app_studio.dod.done --archetype $A --spec-file app_studio/data/examples/${f}.json --out /tmp/${A}-dod || exit 1; \
  python3 -c "import json;d=json.load(open('/tmp/${A}-dod/proofpacket.json'));assert d['done'],('${A}',d)"; \
done && \
python3 -c "import json;d=json.load(open('/tmp/A2_AI_PRODUCT-dod/proofpacket.json'));assert d['gates'].get('A2-G11_eval') and d['gates'].get('A2-G12_fail_closed'),('A2 AI gates missing',d);print('A2 AI product gates green')" && \
python3 -m app_studio.regression.run_all
# MUST: a green ProofPacket (done:true) for A4, A3, AND A2; A2's eval + fail-closed gates present and true; "17/17 real tests pass"; exit 0
```
> **FLAG.** D1 Stripe template touches a real payment path — keep it **disarmed** (test-mode keys,
> no live charge) until P5's `arm` gate; never let A4's webhook fire outward at generation time.
> **A2's runtime model call is a Z3 product feature** — fail-closed, cached, never in the
> generator; the eval gate proves the product is good enough to ship, the fail-closed gate proves
> a broken model never yields a wrong answer.

**ISC covered:** ISC-10 (A4/A1 tenancy under owner=client), ISC-OWNER (theme + tenant isolation
gates), **ISC-EVAL (A2 eval + fail-closed — the previously-absent AI-product proof)**, plus each
archetype re-retires the full P3 backbone (ISC-5, ISC-6, ISC-12) on its own output. **P-persona:**
PM (archetype fit/scope), frontend-lead (A4 app + A2 product UI), security (Stripe path + Z3
containment), AI-codegen-expert (A2 sandbox + eval harness).

> **FLAG (F7).** A2 (AI product) is the **least research-backed** archetype — Round-1 graded no AI
> archetype. Its skeleton + sandbox are solid (RIG-owned per D4), but the specific OSS
> retrieval/agent libraries + licenses + eval thresholds are **UNVERIFIED**. A2 must not "count as
> deep" until a Round-2 lane grades it the way FORK-1 graded A1/A3/A4. **Do not invent A2 benchmark
> numbers.**

---

## P5 — Dormant operate lane + `arm` verb (generate/operate split)

**Goal.** Make the **generate/operate split** real and the moat: every outward/operate action
(deploy, migrate-prod, Stripe-live, DNS) ships **dormant by default** and only executes after an
explicit `arm` verb + Mike-approval gate. Generation stays 100% offline (today's `run_npm`
off-by-default is the seed of this).

**Why here (dependency order).** The generate/operate split is the locked moat
([../decisions-log.md](../decisions-log.md)). It only has teeth once there are real operate
actions (deploy in P6) to disarm — but the **arm contract** must exist *before* P6 so the cloud
adapter is born disarmed. Needs P3 (DoD must be green before anything is armable). Unblocks P6.

**Files to create/modify (under `app_studio/`):**

- **CREATE `app_studio/operate/__init__.py`** + **`app_studio/operate/actions.py`** — registry of
  operate actions, each with `armed: bool = False`, `requires_approval: bool = True`, and a
  `dry_run()` that always works offline vs `execute()` that refuses unless armed. **AUTO.**
- **CREATE `app_studio/operate/arm.py`** — the `arm` verb: validates a green ProofPacket exists
  (P3 hash-bound), records `approval_id` (Mike), flips a single action from dormant→armed for one
  run, then auto-disarms. **AUTO** (mirrors the RIG `arm`/Gate-D doctrine in the global rules).
- **MODIFY `app_studio/cli.py`** — `app_studio arm <action> --run <run_id>` and
  `app_studio operate <action> --dry-run` (default). **AUTO.**
- **MODIFY `app_studio/tool_allowlist.yaml`** — move deploy/migrate-prod/stripe-live into an
  `approval_required_for:` block (the forbidden/approval split the regression suite already
  checks). **AUTO.**
- **MODIFY `app_studio/regression/run_all.py`** — `test_018_operate_disarmed_by_default`
  (calling `execute()` on any operate action without an arm token raises/blocks) and
  `test_019_arm_requires_green_proofpacket`. Floor 17 → 19. **AUTO.**

**Proof gate (exact command):**
```bash
cd /Users/mikerodgers/rig-app-studio && \
python3 -m app_studio operate deploy --dry-run --run dummy && \
( python3 -m app_studio operate deploy --run dummy; test $? -ne 0 ) && \
python3 -m app_studio.regression.run_all
# MUST: dry-run succeeds; armed execute WITHOUT arm token exits non-zero (blocked); "19/19 real tests pass"; exit 0
```
> **AUTO.** The middle clause asserts the *failure* path: an un-armed operate must be blocked.
> A green there proves the lane is dormant by default — the whole point of the split.

**ISC covered:** ISC-4 (rollback is an armed operate action), ISC-11 (patch-lane is an AI-free
armed action). **P-persona:** security (blast radius, fail-closed), DevOps (controlled operate),
end-user/Mike (Gate-D approval owns every outward action).

---

## P6 — Cloud adapter (portable floor + Fly)

**Goal.** **ONE golden deploy path per archetype** (ISC-2) behind a **portable floor**: the
generated app deploys to a generic container target (Docker Compose / any OCI host) by default,
with **Fly.io** as the first concrete adapter — so the floor never couples to one vendor.

**Why here (dependency order).** Deploy is the highest-blast-radius operate action; it must be
born **disarmed** behind P5's `arm`. Needs P3 (no deploy of a non-DoD-green artifact) and P5 (the
arm gate). Unblocks nothing downstream except real shipping (the KPI-1 endgame).

**Files to create/modify (under `app_studio/`):**

- **CREATE `app_studio/deploy/floor.py`** — the portable interface: `build_image()`,
  `push()`, `release()`, `rollback()` — all as **disarmed operate actions** (P5). Image + schema
  rollback decoupled (ISC-4). **AUTO.**
- **CREATE `app_studio/deploy/adapters/compose.py`** — the portable default: emits
  `docker-compose.yml` + `Makefile` deploy target; runs fully local. **AUTO.**
- **CREATE `app_studio/deploy/adapters/fly.py`** — emits `fly.toml` + release script; the
  `release()`/`rollback()` calls are **armed-only** (P5). **DRAFT** (Fly token via secrets-ref).
- **CREATE per-archetype `deploy.golden.yaml`** under each `app_studio/archetypes/*/` — the ONE
  documented golden path (ISC-2), one for each of A1/A4/A3/A2. **AUTO.**
- **MODIFY `app_studio/contracts/openapi_seam.py`** / CI templates — SHA-pin GitHub Actions,
  emit SBOM, target SLSA L2 in the generated CI (ISC-8). **DRAFT** (SLSA L2 proves provenance,
  NOT reproducibility — keep ISC-8's repro half on P3's hashes; round-1 trap).
- **MODIFY `app_studio/regression/run_all.py`** — `test_020_deploy_floor_portable`
  (compose adapter emits a valid manifest offline) + `test_021_fly_release_armed_only`. Floor
  19 → 21. **AUTO.**

**Proof gate (exact command):**
```bash
cd /Users/mikerodgers/rig-app-studio && \
python3 -m app_studio deploy build-image --archetype A1_BACKEND --spec-file app_studio/data/examples/a1-notes-api.json --out /tmp/a1-deploy --dry-run && \
test -f /tmp/a1-deploy/docker-compose.yml && \
( python3 -m app_studio deploy release --adapter fly --run dummy; test $? -ne 0 ) && \
python3 -m app_studio.regression.run_all
# MUST: compose manifest emitted offline; Fly release WITHOUT arm exits non-zero; "21/21 real tests pass"; exit 0
```
> **DRAFT.** A *live* Fly deploy is an armed + approved manual step, not part of the autonomous
> gate. The autonomous gate proves the floor is portable AND Fly stays disarmed.

**ISC covered:** ISC-1 (12-factor deploy), ISC-2 (golden path), ISC-4 (decoupled rollback),
ISC-8 (CI provenance half). **P-persona:** DevOps/SRE, security (Fly token, armed release).

---

## P7 — Visual Tauri shell (spectator + replay; the provenance moat)

**Goal.** The **visual-always** surface (INTENT): a typed-event-stream-driven multi-pane Tauri
desktop app where the **three role-lenses** — **Guided-Trust** (decision-provenance badges, the
customer/exec/EM view), **Mission-Control** (the whole-pipeline view), and **IDE-Dense** (Monaco +
red/green diffs, "is it coded correctly") — are all **pure folds over ONE append-only typed event
stream** (D6). Flip-switch between lenses + split/dual-pane. **V1 = spectator + deterministic
replay** (no steering — locked).

**Why here (dependency order).** Informed by Loop-1 mocks already in the repo
(`docs/iqrsqpi/prototypes/loop1/variant-{mission-control,guided-trust,ide-dense}.html`). It
**reads** the event stream + ProofPackets the earlier phases emit, so it must come last; it adds
no new determinism risk because it only *renders* (spectator). Needs P3 (ProofPacket + gate
events to render) and ≥1 archetype (P2 substrate, ideally + an A2 AI-product run to render its
`decision.*` provenance). **The event vocabulary is NOT defined here — it lives in
[EVENT-SCHEMA.md](./EVENT-SCHEMA.md)** (MF-2); P7 implements and emits against it.

**Files to create/modify:**

- **IMPLEMENT `app_studio/runtime/events.py`** (created/frozen in P1) **+ CREATE
  `app_studio/runtime/event_sink.py`** — the emitter that appends the canonical
  [EVENT-SCHEMA.md](./EVENT-SCHEMA.md) events to `runs/<run_id>/events.jsonl`. The five dotted
  families (`run.* · node.* · node.code.* · decision.* · proof.*`); `proof.check_result` carries a
  `04` `GateResult` verbatim (EVENT-SCHEMA §4.5). **This replaces the old 07 `stream/events.py`
  PascalCase classes** — no competing event definition. **AUTO.**
- **MODIFY `app_studio/dod/done.py`** + generators — **emit** these canonical events as the real
  run proceeds (every `proof.check_result` is a real gate exit code; every `node.code.anchor` is
  hash-matched to disk — EVENT-SCHEMA §4 anchor law; every `decision.emit` carries `zone` + `source`
  — the provenance moat). **AUTO.**
- **CREATE `app_studio/runtime/replay.py`** — deterministic replay: given a `run_id`'s
  `events.jsonl`, re-emit the exact pane sequence (spectator replay, no re-roll); the
  replay-identity hash excludes `ts_mono` (EVENT-SCHEMA §7 / FLAG-A). **AUTO.**
- **CREATE `shell/` (repo root, Tauri)** — `shell/src-tauri/` (Rust host: real filesystem/process)
  + `shell/src/` (React lenses, all folds over the one stream): `GuidedTrustLens` (per-decision
  provenance badges + "why" — the moat), `MissionControlLens` (the step/pipeline graph),
  `IDEDenseLens` (Monaco code + red/green deltas). Flip-switch + split-pane (D6). One AI-surface kit
  only (pick one of CopilotKit / assistant-ui / AI-Elements — do not mix; round-1 caveat).
  **DRAFT/FLAG.**
- **MODIFY `app_studio/regression/run_all.py`** — `test_022_replay_deterministic`
  (replaying a run's event log twice yields byte-identical pane-event sequences, `ts_mono` excluded)
  + `test_023_every_emit_event_has_zone_and_source` (EVENT-SCHEMA §8). Floor 21 → 23. **AUTO.**

**Proof gate (exact command):**
```bash
cd /Users/mikerodgers/rig-app-studio && \
python3 -m app_studio.dod.done --archetype A1_BACKEND --spec-file app_studio/data/examples/a1-notes-api.json --out /tmp/a1-stream --emit-events /tmp/a1-stream/events.jsonl && \
python3 -m app_studio.runtime.replay /tmp/a1-stream/events.jsonl > /tmp/r1.txt && \
python3 -m app_studio.runtime.replay /tmp/a1-stream/events.jsonl > /tmp/r2.txt && \
diff /tmp/r1.txt /tmp/r2.txt && \
python3 -m app_studio.regression.run_all
# MUST: two replays byte-identical (diff empty); "23/23 real tests pass"; exit 0
```
> **FLAG (Tauri shell UI).** The Tauri/React render itself is verified by Mike's taste check
> against the Loop-1 mocks + a Playwright screenshot pass — **not** by the autonomous Python gate.
> The Python gate proves the *event stream + deterministic replay* (the load-bearing,
> machine-checkable half) against [EVENT-SCHEMA.md](./EVENT-SCHEMA.md). The provenance-render moat
> "needs a throwaway prototype + Mike's taste check BEFORE shell/spine investment" (round-1) — those
> mocks exist; the shell build is the last and least-reversible phase, gated on that taste check.

**ISC covered:** ISC-7 (RIG-owned event schema as source-of-truth, OTel as export adapter),
ISC-PROV (provenance render — the three-lens moat). **P-persona:** UX/UI designer, frontend-lead,
end-user/Mike (does it actually show code+steps+expertise across the three lenses), AI-codegen-expert
(events are real, never narration).

---

## 2. Cross-phase invariants (hold in every phase)

> **AUTO.** These are not a phase; they are conditions every phase's red-team must re-check.

1. **Generation is offline.** No phase may make an outward network call at generation time
   (`run_npm` stays off-by-default; egress only behind P5 `arm`; A2's runtime model call is a Z3
   *product* feature, never a generation-time call). — security, AI-codegen.
2. **The floor only grows.** `MIN_REAL_TESTS` rises every phase (6→8→9→13→17→19→21→23); a phase
   that lowers it fails review. The headline is always `real_passed/real_tests`, never
   `held_including_stubs`. — QA.
3. **No DRAFT silently ships.** Every DRAFT/FLAG line above gets research or a Mike call before
   that phase commits (IQRSQPI law 2). — process.
4. **Each phase: build → adversarial red-team → verify → commit.** The red-team tries to refute
   the proof gate before it is accepted (e.g., "does the gate pass on an empty tree / a skipped
   Docker / a vacuously-green test / an UNFILLED-on-golden-path stub?"). — AI-codegen, QA.
5. **Hash-bound or it didn't happen.** Every phase's artifact hash binds into a ProofPacket; the
   commit message references the ProofPacket. — DevOps.
6. **One event vocabulary.** Every event a phase emits is a `kind` from
   [EVENT-SCHEMA.md](./EVENT-SCHEMA.md); no phase defines a competing event type (MF-2). — AI-codegen.
7. **Owner is a flag, not a branch.** `owner=client` is deterministic config (theme + tenancy) on
   the same archetype skeleton — 4 archetypes, not 8 (D7 Axis 2). — backend-architect.

## 3. Dependency DAG (machine-readable)

```
P1 ─┬─► P2(A1) ─► P3 ─┬─► P4 (A4 ∥ A3) ─► A2 (build-last, layers on A1)
    │                 ├─► P5 ─► P6
    │                 └─────────► P7   (P7 also needs ≥1 archetype from P2/P4)
    └─► (schema + EVENT-SCHEMA underpin all)
```
- **Serial spine:** P1 → P2(A1) → P3.
- **Ordered fan-out after P3:** {P4-A4, P4-A3} parallel; **P4-A2 build-last** (needs A1 hardened);
  P5→P6 one lane; P7 one lane.
- **Last & least-reversible:** P7 shell build (gated on Mike's taste check vs Loop-1 mocks).

## 4. Confidence + open FLAGs rolled up

| Item | Tag | Resolve by |
|---|---|---|
| A1 hardening pass ("adopt-as-is ≠ deep") | FLAG | P2 exit checklist |
| owner=client tenancy + theme-token wiring | DRAFT | P4 (A1/A4) |
| Testcontainers privileged-Docker vs local-first | DRAFT | P3 (pin `docker run` fallback) |
| k6 / mutation thresholds (p95, error-rate, mutation score) | DRAFT | P3 calibration run |
| **A2 (AI product) OSS/retrieval libs + licenses + eval thresholds UNGRADED (F7)** | FLAG | **Round-2 lane before A2 "counts as deep"** |
| A2 RAG store (pgvector) license confirm; queue/broker pick (F8) | DRAFT | P4 (A2/A3) |
| A4 Stripe live-path stays disarmed pre-`arm` | FLAG | P4 + P5 |
| A4 static-vs-dynamic public-site mode rule (F4) | DRAFT | P4 (A4) |
| A3 Refine framework exception (narrow D5 carve-out, F3) | FLAG | P4 (A3) |
| One AI-surface kit choice (CopilotKit vs assistant-ui vs AI-Elements) | FLAG | P7 (pick one, Mike) |
| Tauri WebKitGTK render divergence on RIG Linux fleet | FLAG | P7 (taste check) |
| SLSA L2 ≠ reproducibility (don't double-count) | DRAFT | P6 (keep repro on P3 hashes) |
| P3 build/verify node name + Docker/podman + k6 (MF-13) | DRAFT | P3 precondition gate |

---

*Spec §07 · IQRSQPI Step S · re-authored 2026-06-04 against the D7 canonical archetype model
([03-archetypes-MODEL.md](./03-archetypes-MODEL.md)) and aligned to the single canonical
[EVENT-SCHEMA.md](./EVENT-SCHEMA.md). Canonical letters: **A1** API/service backend (build first) ·
**A4** full-stack SaaS · **A3** automation webapp · **A2** AI product (build-last, with the
eval/fail-closed/cache lane) · owner = orthogonal {RIG-internal, client} flag. The dead FORK-1 set
(A1 SaaS / A2 backend / A3 Refine-admin / A4 Astro-CMS) is purged; the previously-absent A2
AI-product phase is injected. Drives autonomous implementation. The ultra plan is earned here, not
before. ProofPacket or it did not happen.*
</content>
</invoke>
