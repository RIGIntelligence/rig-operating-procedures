# Spec §04 — Proof System & KPI Gates

**IQRSQPI Step S · RIG App Studio · written 2026-06-04 · re-authored to D7 canonical archetypes (MF-1)**
Run under [`../../process/IQRSQPI-ENGINEERING.md`](../../process/IQRSQPI-ENGINEERING.md)
for [`../../process/INTENT.md`](../../process/INTENT.md).
Source of requirements: [`../01-Q-R-round1.md`](../01-Q-R-round1.md) §"KPI bar" (12
items) + §"6 misses". Locked decisions honored: [`../decisions-log.md`](../decisions-log.md)
D1–D7. Canonical archetype model: [`03-archetypes-MODEL.md`](./03-archetypes-MODEL.md).
Canonical event vocabulary: [`EVENT-SCHEMA.md`](./EVENT-SCHEMA.md). Existing code this
section binds to: `app_studio/determinism.py`, `app_studio/regression/run_all.py`,
`app_studio/contracts/done_contract.example.yaml`, `app_studio/contracts/gev_loop.yaml`,
`app_studio/studio.py`, `app_studio/smoke.py`.

> **D7 archetype identities are CANONICAL (this section is re-lettered to them — MF-1).** The
> dead FORK-1 set (A1 SaaS / A2 backend / A3 admin / A4 CMS) is PURGED throughout. The canonical
> four (per [`03-archetypes-MODEL.md`](./03-archetypes-MODEL.md), D7):
>
> | Archetype | Identity | Build order |
> |---|---|---|
> | **A1_BACKEND** | API / service backend — the typed FastAPI spine | **build first** (load-bearing spine under all others) |
> | **A4_SAAS** | Full-stack web app / SaaS — auth/DB/billing/portal CRUD | build second (broadest CRUD surface) |
> | **A3_AUTOMATION** | Automation webapp — workflow / integration / scheduler / dashboard | build third |
> | **A2_AI_PRODUCT** | AI product — AI-native (chat / RAG / agent / "intelligence") | **build last** (layers a sandboxed AI service on A1) |
>
> **Owner is an orthogonal flag, not an archetype:** `owner: {RIG-internal, client}`. Same gate
> suite for both; the `client` flag activates white-label/multi-tenant gates (§2 matrix). "Build
> for a client" is a switch, not a rebuild — so it is a ProofPacket field (§5), not a 5th letter.

> **Tag legend.** `AUTO` = spec-confident, build as written. `DRAFT` = right shape,
> a number/path to confirm at build. `FLAG` = open decision or a cited claim with a
> known trap; escalate to Mike.

---

## 0. The thesis (deletable test for this section)

**Every KPI claim in RIG App Studio is an exit code, and every exit code is bound
into a hash that points at the bytes that produced it. "Done" is the hard `AND` of
all gates — a single non-zero exit code makes the run NOT done, full stop.** `AUTO`

Remove this section and "deploys + runs + scales reproducibly" (INTENT KPIs #1, #3)
becomes a narrated claim instead of a verifier-checkable fact — which the doctrine
forbids ("ProofPacket or it did not happen"; FORK-3 integrity: "every 'tests passed
✓' emitted by the real tool exit code").

This section does NOT relitigate locked context (the **4 D7 archetypes** + orthogonal
`owner` flag, compile-time AI, Python/FastAPI + OpenAPI seam, copy-OSS-into-templates,
V1 spectator). It turns the **12-item KPI bar** and the **6 folded misses** into
concrete, hash-bound gates with real file paths.

### Why this binds to existing code, not greenfield

The honesty machinery already exists and the proof system **extends** it; it does not
replace it:

- `determinism.py::artifact_tree_sha256()` is already the canonical Tier-1 byte hash
  (path-independent, symlink-safe, empty-tree-sentinel-aware). **All reproducibility
  gates reuse this function — they do not invent a second hashing scheme.** `AUTO`
- `regression/run_all.py` already encodes the **real-vs-stub** model and an
  exit-code that fails when `real_failed > 0` or `coverage_floor_ok` is false
  (`MIN_REAL_TESTS`). **New gates land as REAL tests (un-stubbing 001, 002, 004, 006),
  raising `MIN_REAL_TESTS` as each lands.** `AUTO`
- `done_contract.example.yaml` already lists `proofpacket` as a required artifact and
  `hard_blocks`. **DoD v2 is the executable closure of that contract.** `AUTO`

---

## 1. Gate taxonomy — the contract every gate obeys

A **Gate** is a named, versioned check that runs a real tool, captures its exit code
and stdout/stderr hash, and writes one `GateResult` into the ProofPacket. `AUTO`

```
GateResult = {
  gate_id:        str        # stable, e.g. "G05.ephemeral-env"
  gate_version:   str        # semver of the gate definition itself
  status:         "pass" | "fail" | "skip" | "error"
  blocking:       bool       # if true, a non-pass fails the build
  exit_code:      int        # real exit code of the underlying tool
  evidence_sha256: str       # sha256 of the captured stdout+stderr+artifacts manifest
  bound_to:       str        # artifact_sha256 the gate ran against (FORK: which bytes)
  started_at:     str        # ISO 8601 UTC
  duration_ms:    int
  tool:           {name: str, version: str, digest: str|null}  # tool provenance
  notes:          str
}
```

**Laws (non-negotiable):** `AUTO`
1. **No gate may report `pass` without a real `exit_code == 0` from a real tool.** A
   gate that cannot run its tool reports `skip` (stub) — never silent `pass`. This is
   the `regression/run_all.py` honesty model, generalized.
2. **`bound_to` is mandatory.** A gate result that does not name the artifact hash it
   verified is invalid — it could be pointing at any bytes. Mirrors the existing note
   in `studio.py:266` that `artifact_sha256` (not `output_hash`) is the canonical
   determinism signal.
3. **`blocking: true` gates form the DoD `AND`.** A non-pass blocking gate ⇒ overall
   `done = false` ⇒ process exit 1. Non-blocking gates (e.g. cost report) annotate
   but do not block.
4. **Tool provenance is captured** (`tool.name/version/digest`) so a gate's verdict is
   reproducible against a pinned tool, not a moving target (see §10 freshness traps:
   Atlas went paid, k6 is AGPL — pinning the tool version is itself part of the proof).

**Gate definitions live at** `app_studio/proof/gates/<gate_id>.py`, each exposing
`run(ctx: GateContext) -> GateResult`. **DRAFT** (directory to create; mirrors the
existing `app_studio/regression/` layout).

**Each `GateResult` is carried on the wire verbatim by a `proof.check_result` event**
([`EVENT-SCHEMA.md`](./EVENT-SCHEMA.md) §3, §4.5) — the engine emits `proof.check_start`
when a gate begins and `proof.check_result` (payload = this `GateResult`, no reshaping)
when it ends. **This file owns the `GateResult` shape; `EVENT-SCHEMA.md` owns the event
that carries it. Neither redefines the other.** `AUTO`

---

## 2. The 12-item KPI bar → 12 concrete gates

Direct mapping from [`01-Q-R-round1.md`](../01-Q-R-round1.md) §"KPI bar". Each row is a
gate; "Bound to" is which artifact hash the gate verifies against. `AUTO` unless noted.

| # | KPI-bar item | gate_id | Tool (pinned) | Blocking | Bound to | Fail condition (exit ≠ 0) |
|---|---|---|---|---|---|---|
| 1 | build-once-deploy-everywhere (12-factor) | `G01.twelve-factor` | RIG static lint (own) | yes | artifact tree | config read from env, not baked; image not env-agnostic |
| 2 | ONE golden deploy path per archetype | `G02.golden-path` | RIG manifest check | yes | deploy manifest | >1 deploy entrypoint, or path not the archetype's golden one |
| 3 | safe migrations (expand→backfill→contract) | `G03.migration-shape` | Alembic + AST lint (own) | yes | migration dir | a migration drops/renames in the same rev that adds |
| 4 | decoupled image+schema rollback | `G04.rollback-decouple` | ephemeral replay | yes | image digest + schema rev | image rollback requires schema rollback (coupled) |
| 5 | **ephemeral-env gate** (§3) | `G05.ephemeral-env` | Testcontainers-free Docker harness | yes | artifact tree | any of DB/migrate/seed/boot/health/e2e/teardown ≠ 0 |
| 6 | **executed k6 load gate that fails the build** (§4) | `G06.load-k6` | k6 (external, AGPL) `FLAG` | yes | running boot | p95 > SLO or error-rate > threshold |
| 7 | baked-in OTel observability (own event schema, OTel as export adapter) | `G07.obs-schema` | schema validator (own) | yes | artifact tree | required span/event names absent from emitted schema |
| 8 | reproducible CI/CD (`npm ci`, SHA-pinned actions, SBOM+SLSA L2) | `G08.cicd-repro` | `npm ci` + action-pin lint + syft | yes | lockfiles + workflow | floating action ref, no lockfile, or no SBOM |
| 9 | enforced secrets contract (reference+vault, not raw env) | `G09.secrets-contract` | secret-ref lint (own) | yes | artifact tree | a raw secret literal or bare-env secret in source |
| 10 | fleet isolation (schema-per-tenant) | `G10.tenant-isolation` | ephemeral 2-tenant probe | yes | running boot | tenant A query returns tenant B rows |
| 11 | AI-free patch lane (CVE bumps never re-roll the LLM) | `G11.patch-no-llm` | generator trace audit | yes | run trace | patch run shows any model call in generator path |
| 12 | **"done" = hard AND, hash-bound into ProofPacket** (§5) | `G12.dod-and` | DoD evaluator (own) | yes | ProofPacket | any blocking gate non-pass; or unbound gate |

**Folded "6 misses"** (01-Q-R §"Residual"→misses) land as additional gates, specified
below: backup/RPO-RTO (§9 → `G13`), OWASP authz/IDOR (§8 → `G14`), cost/latency/token
economics (`G15`, non-blocking report), base-image/registry digest pinning (§11 →
`G16`), mutation-testing on generated tests (§7 → `G17`), generator's own
pinned/vendored supply chain + known-bad canary (§12 → `G18`). `AUTO`

> **DRAFT — gate↔archetype applicability matrix (re-mapped to the D7 four + owner).** Not
> every gate applies to every archetype, and the `owner=client` flag activates the
> multi-tenant gates. Each gate declares `applies_to: [A1_BACKEND, A2_AI_PRODUCT,
> A3_AUTOMATION, A4_SAAS]` plus an optional `owner_gated: [client]` in its definition; a
> gate marked N/A for an archetype records `status: skip, blocking: false` with reason
> `"not-applicable:<archetype>"` — distinct from a stub skip. Indicative shape (filled at
> each archetype's golden-path build):
>
> | Gate | A1_BACKEND | A4_SAAS | A3_AUTOMATION | A2_AI_PRODUCT | owner=client only? |
> |---|---|---|---|---|---|
> | `G05` ephemeral-boot | ✅ | ✅ | ✅ | ✅ | — |
> | `G06` k6 load | ✅ | ✅ | ✅ | ✅ (incl. Z3 SLO) | — |
> | `G10` tenant-isolation | per `tenancy` | ✅ | per `tenancy` | per `tenancy` | **client** (multi-tenant) |
> | `G13` backup/RPO-RTO | ✅ (has DB) | ✅ | ✅ | ✅ | — |
> | `G14` authz/IDOR | ✅ | ✅ | ✅ | ✅ | — |
> | `G19` AI-product gates (§4.1) | — | — | — | ✅ (required) | — |
>
> `G10` is mandatory whenever `owner == client` (per-tenant isolation is a client
> requirement, MODEL Axis 2); for `RIG-internal` apps it applies only if the spec declares
> tenancy. The full matrix is filled at build of each archetype's golden path. `DRAFT`

### 2.1 A2_AI_PRODUCT carries an extra gate family (`G19`) — the build-last archetype's eval/fail-closed/cache lane

**AUTO.** A2_AI_PRODUCT is AI-native: runtime AI is the *product* (D4 Z3 capability —
sandboxed / cache-fronted / rate-limited / fail-closed). Because the runtime LLM is now in
the *artifact's* hot path (never the generator's — §02 Z0/Z3 separation holds), A2 requires
a dedicated gate family the other three archetypes do not, derived from `03.2`:

```
G19 (app_studio/proof/gates/g19_ai_product.py):  (A2_AI_PRODUCT ONLY; N/A elsewhere)
  against the live ephemeral boot of the A2 artifact:
    1. eval-harness  → the declared eval suite runs; quality score >= AI_EVAL_MIN  (DRAFT)
    2. fail-closed   → with the runtime LLM forced to error/timeout, the artifact
                       returns a safe, declared fallback (never a 5xx, never raw error)
    3. cache-front   → identical runtime prompt ⇒ cache hit ⇒ no second model call
    4. rate-limit    → over-budget request is throttled, not silently dropped
    5. sandbox       → the runtime AI feature makes zero calls outside its declared egress
  PASS iff steps 1–5 all exit 0.
  exit_code = first non-zero step (else 0)
  bound_to  = artifact_tree_sha256 + boot id
```

- `AI_EVAL_MIN` is `DRAFT` — set from a real baseline eval run per A2 product, never
  fabricated (01-Q-R red-team lesson). `DRAFT`
- The **runtime-AI capability is also a reusable flag** A1/A3/A4 may switch on (MODEL §"AI-native
  is both an archetype AND a capability"). When any non-A2 archetype sets the runtime-AI flag,
  `G19` becomes `applies_to`-active for that build too. `AUTO`
- This is the gate family `07` P4's **A2_AI_PRODUCT phase (build-last)** wires up; without it a
  studio run would ship the AI product with no eval/fail-closed proof. `AUTO`

---

## 3. `G05` — Ephemeral-env boot gate (the mandatory one)

**The single most load-bearing gate** (01-Q-R: "mandatory ephemeral-env gate …
skipping = hard fail"). It proves KPI #1 ("deploys + runs") empirically, not by
inspection. `AUTO`

### Exact sequence (each step has its own exit code; first non-zero aborts)

```
G05 pipeline (app_studio/proof/gates/g05_ephemeral_env.py):
  1. spin     → start ephemeral Postgres in a throwaway container/namespace
                 (clean volume, random port, no shared state)         exit≠0 ⇒ FAIL
  2. migrate  → run the generated migration chain to head (Alembic)   exit≠0 ⇒ FAIL
  3. seed     → load the deterministic seed fixture                   exit≠0 ⇒ FAIL
  4. boot     → start the generated app against that DB               exit≠0 ⇒ FAIL
  5. health   → GET /health must return HTTP 200 within boot_timeout  ≠200  ⇒ FAIL
  6. e2e      → run the archetype's golden e2e suite against live app exit≠0 ⇒ FAIL
  7. teardown → stop app + drop container + delete volume (always)    exit≠0 ⇒ WARN
  ─────────────────────────────────────────────────────────────────
  GateResult.status = pass  iff steps 1–6 all exit 0 AND health == 200
  GateResult.exit_code = first non-zero step's code (else 0)
  GateResult.bound_to  = artifact_tree_sha256(generated_app_dir)
```

- **Teardown runs in a `finally`** so a failed boot still cleans up; teardown failure is
  a `WARN` (non-blocking) because the gate verdict is already decided by steps 1–6, but
  it is recorded so leaked containers are visible. `AUTO`
- **`/health` is a generated, required endpoint** for A1_BACKEND / A2_AI_PRODUCT /
  A3_AUTOMATION (FastAPI emits it; A4_SAAS inherits it from its A1 backend tier; the
  done_contract should add `health_endpoint` to `required_artifacts`). **DRAFT** — extend
  `done_contract.example.yaml:required_artifacts`.
- **Tooling trap (FLAG, cited):** 01-Q-R warns *"Testcontainers needs privileged Docker
  (Cloud violates local-first); k6 is AGPL (external tool only)."* `G05` therefore uses a
  **RIG-owned thin Docker harness** (subprocess `docker run`/`podman run` with a pinned
  base-image **digest** from §11), NOT the Testcontainers Cloud product, to stay
  local-first per RIG doctrine. `FLAG` — confirm podman-vs-docker on the Linux fleet at
  build (RIG fleet is Linux; macOS dev uses Docker Desktop).
- **Determinism of the gate itself:** seed fixture is content-addressed; `e2e` uses
  fixed clock + fixed seed so the golden e2e is itself replayable (Tier-1 discipline).

### This un-stubs `regression_002`

`regression/run_all.py:test_002_missing_proofpacket` is currently `stub=True` → SKIP
("needs the proof_system runtime to assert"). Once `G05` exists, `regression_002`
becomes a REAL test: *"a run with `G05.status != pass` MUST NOT emit a ProofPacket with
`done: true`."* Flip `stub=False`, raise `MIN_REAL_TESTS` from 6 → 7. `AUTO`

---

## 4. `G06` — Executed k6 load gate that fails the build

Proves KPI #3 ("scales to production load"). 01-Q-R is explicit: an **executed** load
gate that **fails the build** — not a load-test that merely runs. `AUTO`

### Mechanics

```
G06 (app_studio/proof/gates/g06_load_k6.py):
  precondition: G05 boot is live (reuse the same ephemeral env, post-health)
  1. run k6 with the archetype's load script against the live boot
       k6 run --quiet --summary-export=summary.json load/<archetype>.js
  2. parse summary.json thresholds:
       http_req_duration p95  <= SLO_P95_MS
       http_req_failed   rate <= SLO_ERR_RATE
       (k6 exits non-zero itself when a `thresholds` block is violated)
  3. GateResult.exit_code = k6 exit code (k6 already fails the build on threshold breach)
  4. bound_to = artifact_tree_sha256 of the booted artifact
```

- **k6 thresholds are declared IN the load script** (`export const options = { thresholds:
  {...} }`), so k6's own non-zero exit *is* the gate failure — we do not re-implement
  threshold logic, we bind to k6's exit code. `AUTO`
- **SLO numbers per archetype are DRAFT, not invented.** `SLO_P95_MS` and `SLO_ERR_RATE`
  are placeholders to be set per archetype from a real baseline run — **the spec must NOT
  hardcode a fabricated latency number** (01-Q-R red-team caught fabricated numbers; we do
  not repeat that). Initial conservative defaults to confirm at build: `DRAFT`
  `SLO_P95_MS = 500`, `SLO_ERR_RATE = 0.01`, virtual users ramped to a per-archetype
  target. These are starting hypotheses, re-grounded by the first real baseline.
  **A2_AI_PRODUCT's load script targets the runtime-AI path through the cache (D4 cache-front),
  so its SLO is set against cached-completion latency, not raw model latency.** `DRAFT`
- **License (FLAG, cited):** k6 is **AGPL** — used as an **external CLI invoked by
  subprocess**, never linked/vendored into RIG-owned code, exactly as 01-Q-R requires
  ("k6 is AGPL (external tool only)"). Pin the k6 binary version + record its digest in
  `GateResult.tool`. `FLAG` — legal posture on AGPL CLI invocation is conservative
  (subprocess boundary keeps RIG code clean) but confirm with Mike before shipping.
- **Non-flake discipline:** load runs on the deterministic ephemeral env with a fixed
  data shape; thresholds chosen with headroom so the gate fails on regressions, not noise.

---

## 5. ProofPacket schema (v2) — the hash-bound record

The ProofPacket is the **single artifact** that makes a run auditable. It already exists
as a required artifact in `done_contract.example.yaml`; this is its concrete schema. `AUTO`

**Location:** `app_studio/proof/proofpacket.py` (dataclass + `to_dict()`/`from_dict()`
+ JSON Schema at `app_studio/proof/schema/proofpacket.schema.json`). **DRAFT** (paths to
create).

```jsonc
ProofPacket v2 {
  "schema_version": "2.0.0",
  "studio": "rig-app-studio",
  "lane": "D3-RIG-APP-STUDIO-V1",
  "archetype": "A1_BACKEND",               // A1_BACKEND | A2_AI_PRODUCT | A3_AUTOMATION | A4_SAAS (D7)
  "owner": "RIG-internal",                 // RIG-internal | client (D7 orthogonal flag; client ⇒ white-label/multi-tenant gates active)
  "runtime_ai": false,                     // D4 capability flag: true ⇒ G19 (§2.1) is required for this run
  "run_id": "...",                         // references RunEnvelope (done_contract)
  "spec_hash": "<sha256 of canonical spec>",// input identity
  "generated_at_iso": "...",

  // --- Identity of the bytes this packet is ABOUT (the anchor) ---
  "artifact": {
    "artifact_sha256": "<determinism.artifact_tree_sha256>",  // canonical, from studio.py
    "file_count": 0,
    "load_bearing_present": true            // app/main.py (A1/A2/A3 backend) | package.json/App.tsx (A4 frontend)
  },

  // --- Tiered reproducibility proof (§6) ---
  "reproducibility": {
    "tier1_byte": {                         // deterministic spine: backend-template + frontend + OpenAPI doc
      "expected_sha256": "<hash>",
      "replay_sha256":  "<hash>",           // second build of same spec
      "match": true,
      "covered_globs": ["frontend/**","backend/app/templated/**"]
    },
    "tier2_ai_slots": {                     // AI-authored holes (compile-time Z2)
      "slots": [
        { "slot_id": "...", "prompt_sha256":"...", "model":"...", "params_sha256":"...",
          "completion_sha256":"...",        // cached completion → byte-stable replay
          "cache_hit": true,
          "property_tests_passed": 0, "property_tests_total": 0 }
      ],
      "all_cache_hits": true,
      "all_properties_passed": true
    }
  },

  // --- Every gate result (§1) ---
  "gates": [ GateResult, ... ],             // G01..G18 (+ G19 when runtime_ai), in fixed order

  // --- The DoD verdict (§5.1) ---
  "dod": {
    "version": "2.0.0",
    "blocking_gates_total": 0,
    "blocking_gates_passed": 0,
    "done": false,                          // hard AND of all blocking gates
    "first_failure": "G06.load-k6"          // or null
  },

  // --- Non-blocking economics (the cost miss) ---
  "economics": { "wall_ms": 0, "llm_tokens_in": 0, "llm_tokens_out": 0,
                 "llm_calls": 0, "est_cost_usd": 0.0 },

  // --- Supply-chain provenance (§11/§12) ---
  "supply_chain": {
    "base_image_digests": { "...": "sha256:..." },  // §11
    "generator_lock_sha256": "<hash>",              // §12 generator's own vendored deps
    "canary": { "ran": true, "correctly_rejected": true }  // §12 known-bad fixture
  },

  // --- Self-integrity ---
  "packet_sha256": "<sha256 over the canonicalized packet MINUS this field>"
}
```

The `run.start` event ([`EVENT-SCHEMA.md`](./EVENT-SCHEMA.md) §3) carries
`{archetype, owner, spec_hash, stack_manifest_sha}` — its `archetype` + `owner` MUST equal
this packet's, and the sealing `run.sealed` / `proof.packet_seal` event carries this packet's
`packet_sha256`. The ProofPacket and the event log are two views of one truth. `AUTO`

### 5.1 The DoD `AND` is computed, not asserted

`dod.done = all(g.status == "pass" for g in gates if g.blocking)
            and reproducibility.tier1_byte.match
            and reproducibility.tier2_ai_slots.all_cache_hits
            and reproducibility.tier2_ai_slots.all_properties_passed
            and every blocking gate has a non-empty bound_to`  `AUTO`

- **`packet_sha256` is computed last**, over the canonical JSON of the packet with the
  `packet_sha256` field removed, so the packet is self-verifying and tamper-evident.
  Reuse `hashlib.sha256` over `json.dumps(..., sort_keys=True, separators=(",",":"))`.
  `AUTO`
- **Self-reference rule:** a gate result whose `bound_to` does not equal
  `artifact.artifact_sha256` (for artifact-scoped gates) is treated as `error`, not
  `pass` — this is what makes "hash-bound" enforceable, not decorative. `AUTO`
- **Owner-conditional terms:** when `owner == "client"`, the multi-tenant gates
  (`G10` and any `owner_gated:[client]` gate, §2) are blocking; a `skip` on one of them
  for a `client` run is a hard DoD fail (it is not "N/A" for a client app). `AUTO`
- **Runtime-AI-conditional terms:** when `runtime_ai == true` (A2_AI_PRODUCT, or another
  archetype with the D4 flag), `G19` (§2.1) is blocking and a non-pass fails the DoD. `AUTO`

### 5.2 Where the ProofPacket renders (form-factor seam)

Per FORK-3 / D-locks: V1 is **spectator + deterministic replay**. The ProofPacket is the
backing data for the visual surface's **decision-provenance pane** (01-Q-R FORK-3:
"per-decision badges (deterministic-template vs AI-authored vs vetted-OSS), 'why'
rationale"). The shell does NOT re-derive verdicts from the packet — it folds the **`proof.*`
events** ([`EVENT-SCHEMA.md`](./EVENT-SCHEMA.md) §3): each `proof.check_result` (carrying a
`GateResult`) → one badge; each AI slot's `decision.cache` → one provenance row; the seal
greens only on `proof.packet_seal`. The prototypes already exist
(`docs/iqrsqpi/prototypes/loop1/variant-*.html`) and consume this shape. `AUTO` — the proof
system is the data model; the shell is Phase P7.

---

## 6. Two reproducibility tiers (binds decision D3)

D3 is locked: **frontend + backend-template = byte-identical; AI-authored slots =
cached-completion byte-stable + property-tested.** This section makes each tier a gate.
`AUTO`

### Tier 1 — Byte-identical (deterministic floor)

- **Mechanism:** build the same spec twice into two dirs; compare
  `artifact_tree_sha256(dir_a) == artifact_tree_sha256(dir_b)` over the
  `covered_globs` (deterministic spine — frontend + backend templated files only, NOT the
  AI slots).
- **Already proven** by `regression/run_all.py:test_010_model_drift_replay` for the
  current frontend scaffold. **Extend it** to also cover the FastAPI **A1_BACKEND**
  template tree (the spine under every archetype) and to scope the comparison to Tier-1
  globs once AI slots exist. `AUTO`
- **Empty-tree sentinel** (`_EMPTY_TREE_SHA256`) already guards "nothing built reads as
  deterministic" — keep that guard in the gate. `AUTO`

### Tier 2 — Cached-completion byte-stable + property-tested (AI slots)

- **Cache key = `sha256(prompt ‖ model ‖ params)`** → stored completion. Replay returns
  the cached bytes (no re-roll). `cache_hit == true` is required for a reproducible run;
  a cache miss on replay is a `fail` for the reproducibility gate (the AI slot drifted).
  Directly implements 01-Q-R FORK-2: *"cached completions (key=prompt+model+params →
  replay, don't re-roll)."* `AUTO`
- **Property tests** run against the AI-authored function: the slot ships with declared
  invariants (pre/post-conditions) that must hold for generated inputs. `AUTO`
- **Cache store:** `app_studio/proof/completion_cache/` content-addressed by the key
  hash. **DRAFT** (path to create).
- **This is the COMPILE-TIME AI slice (Z2), distinct from A2_AI_PRODUCT's RUNTIME AI (Z3).**
  Tier-2 reproducibility governs the compile-time slot bodies in EVERY archetype; the A2
  runtime-AI feature is gated separately by `G19` (§2.1) and is never part of the
  reproducibility tier (a product's live LLM output is not expected to be byte-stable —
  D4 cache-front + fail-closed is its contract, not byte-determinism). `AUTO`
- **FLAG (cited, do-not-overclaim):** 01-Q-R red-team noted *"byte-repro of AI code is
  impossible" is outdated — batch-invariant kernels (Thinking Machines, Sep 2025) give
  bit-identical inference on a pinned local stack.* We do **not** depend on
  batch-invariant inference for V1; **the cached-completion replay is the binding
  mechanism** and is sufficient. Batch-invariant local inference is an optional future
  hardening (lets us regenerate identically without the cache), not a V1 requirement.
  `FLAG` — confirm we are NOT claiming live bit-identical inference in V1.

---

## 7. `G17` — Mutation-testing gate on generated tests

Folds 01-Q-R miss: *"mutation-testing gate on generated tests (AI writes code AND tests →
vacuously-green risk)."* The risk: the AI authors both the function and its tests, and the
tests pass against any implementation (vacuously green). `AUTO`

```
G17 (app_studio/proof/gates/g17_mutation.py):
  for each AI-authored slot that ships with AI-authored tests:
    1. run mutmut (Python slots) / Stryker (TS slots) on the slot under its tests
    2. compute mutation score = killed_mutants / total_mutants
    3. PASS iff mutation_score >= MUT_MIN  (DRAFT default 0.80)
  exit_code = 0 iff every AI-tested slot meets MUT_MIN
  bound_to  = slot completion_sha256 set
```

- **Only AI-authored tests are gated this way** — RIG-owned golden e2e tests are trusted
  by construction; the vacuous-green risk is specifically AI-writes-its-own-test. `AUTO`
- **Tooling:** `mutmut` (Python, MIT) for backend slots; `Stryker` (JS/TS, Apache-2.0) for
  frontend slots. **DRAFT** — confirm versions + that mutation runtime fits the run
  budget (mutation testing is slow; may run only on changed slots, not the whole tree).
- `MUT_MIN = 0.80` is a `DRAFT` starting threshold, raised per-archetype from real data —
  not a fabricated number.

---

## 8. `G14` — OWASP authz / IDOR gate

Folds 01-Q-R miss: *"OWASP authz/IDOR gate."* D2 + FORK-2 make authorization **structural**
(the generator cannot emit an unauthenticated mutation). This gate proves the structure
holds at runtime. `AUTO`

```
G14 (app_studio/proof/gates/g14_authz.py):  (every archetype with an API surface:
                                              A1_BACKEND / A2_AI_PRODUCT / A3_AUTOMATION,
                                              and A4_SAAS's backend tier)
  against the live ephemeral boot (reuse G05 env), two seeded principals:
    1. unauth   → every state-changing route returns 401/403 (never 200)
    2. tenant-A → request a tenant-B-owned object by id (IDOR probe)
                  must return 403/404, never tenant-B data
    3. role probe → a low-priv principal hitting an admin route → 403
  PASS iff every probe is correctly denied.
  exit_code = number of probes that leaked (0 = pass)
  bound_to  = artifact_tree_sha256 + boot id
```

- Maps to **OWASP API Security Top 10** API1 (BOLA/IDOR) + API5 (BFLA). The probe set is
  generated from the OpenAPI schema (D2 seam): every route with a path-param `{id}` and
  every state-changing verb gets a probe automatically. `AUTO`
- **`G14` overlaps `G10`** (tenant isolation) but is distinct: `G10` proves data-layer
  schema isolation; `G14` proves the API authorization layer. Both blocking. The tenant-B
  IDOR probe (step 2) is **mandatory whenever `owner == client`** (multi-tenant is a client
  requirement, D7 Axis 2); for a single-tenant `RIG-internal` app it degrades to the
  object-ownership probe within one tenant. `AUTO`
- This un-stubs the spirit of `regression_007` (raw-side-effect) into a runtime authz
  assertion. `DRAFT`

---

## 9. `G13` — DB backup / RPO-RTO gate

Folds 01-Q-R miss: *"DB backup/restore + RPO/RTO."* A generated app that cannot restore
its data is not production-grade (KPI #1/#3). `AUTO`

```
G13 (app_studio/proof/gates/g13_backup_rpo_rto.py):  (archetypes with a DB:
                                                       A1_BACKEND / A2_AI_PRODUCT /
                                                       A3_AUTOMATION / A4_SAAS)
  in the ephemeral env, with seeded data:
    1. take a backup (pg_dump / declared backup command)
    2. mutate + corrupt (drop a table)
    3. restore from backup
    4. assert restored data == pre-corruption snapshot (row-hash compare)
    5. measure RTO = wall time of restore; assert RTO <= RTO_TARGET
    6. RPO is structural: backup cadence declared in deploy manifest; assert it exists
  PASS iff restore is byte-faithful AND RTO <= target AND RPO cadence declared
  exit_code = 0 on full pass
```

- **RPO/RTO targets are DRAFT per archetype** — declared, not invented (`DRAFT`
  `RTO_TARGET` placeholder, set from a real restore baseline). The gate proves the
  *mechanism* works and the *target* is declared; it does not assert a fabricated SLA.
- The backup command is part of the generated deploy manifest (golden path, `G02`), so
  this gate also validates `G02`'s completeness. `AUTO`
- **When `owner == client`**, restore is asserted **tenant-scoped** (restore tenant A
  without touching tenant B), not just whole-DB (per-tenant isolation, D7 Axis 2). `DRAFT`

---

## 10. Tool-freshness traps (the gates' own integrity)

01-Q-R flagged tool-freshness traps that would silently rot the gates. Each is handled: `FLAG`/`AUTO` as marked.

| Trap (cited from 01-Q-R) | Handling |
|---|---|
| **Atlas `migrate lint` went PAID (v0.38+)** `FLAG` | `G03` does NOT use Atlas. Use **Alembic** (MIT) + a RIG-owned AST lint for the expand→backfill→contract shape. No paid dependency in the gate path. |
| **Testcontainers needs privileged Docker; Cloud violates local-first** `FLAG` | `G05`/`G13`/`G14`/`G19` use a RIG-owned thin `docker/podman run` harness with a pinned base-image digest, NOT Testcontainers Cloud. Local-first preserved (RIG doctrine). |
| **k6 is AGPL (external tool only)** `FLAG` | `G06` invokes k6 as an external subprocess CLI; never vendored/linked. Tool digest recorded. |
| **SLSA L2 proves provenance, NOT reproducibility** `AUTO` | `G08` claims only provenance from SLSA L2 + SBOM; **reproducibility is proved separately** by the Tier-1 byte hash (§6). The two are not conflated. |
| **PGS / "compiled AI" numbers were fabricated/over-graded** `AUTO` | No gate threshold cites those numbers. All thresholds here (incl. `AI_EVAL_MIN`) are tagged `DRAFT` and set from real baselines, never from the suspect round-1 figures. |

---

## 11. `G16` — Base-image & registry digest pinning

Folds 01-Q-R miss: *"base-image/registry reproducibility."* A reproducible build whose
base image floats by tag is not reproducible. `AUTO`

```
G16 (app_studio/proof/gates/g16_image_pin.py):
  static scan of every generated Dockerfile / compose / k8s manifest:
    1. every FROM / image: MUST be pinned by @sha256:<digest>, never a bare tag
    2. record each digest into ProofPacket.supply_chain.base_image_digests
    3. (optional, networked) verify the digest still resolves in the registry
  PASS iff zero floating image references.
  exit_code = count of floating refs (0 = pass)
```

- Pure static gate (step 1–2 offline; step 3 networked + optional) → keeps the
  **generation path zero-egress** (`studio.py` C1 invariant: generation makes no outward
  calls). The digest is baked at generation; resolution is a separate operate-lane check.
  `AUTO`
- Digests flow into `ProofPacket.supply_chain.base_image_digests` and are reused by `G05`
  (the ephemeral harness pulls by digest, not tag) → one source of truth. `AUTO`

---

## 12. `G18` — Generator supply-chain + known-bad canary

Folds 01-Q-R miss: *"the generator's OWN pinned/vendored supply chain + a known-bad canary
fixture."* The generator must verify ITS OWN integrity, not just the output's. `AUTO`

```
G18 (app_studio/proof/gates/g18_generator_canary.py):  (runs FIRST, before generation)
  1. generator supply-chain: assert the generator's own deps are pinned/vendored;
     hash the lockfile → ProofPacket.supply_chain.generator_lock_sha256
  2. known-bad canary: feed a fixture KNOWN to violate a gate
     (e.g. a spec whose template hole would emit an unauth mutation, or a Dockerfile
      with a floating tag) and assert the gate suite CORRECTLY REJECTS it
       → canary.correctly_rejected MUST be true
  PASS iff generator deps pinned AND canary correctly rejected.
  exit_code = 0 on pass
```

- **The canary is the gates' own smoke test:** if a deliberately-bad fixture passes the
  gate suite, the gates are broken and the whole ProofPacket is untrustworthy → fail
  closed. This is the "tests that test the tests" layer. `AUTO`
- Canary fixtures live at `app_studio/proof/canary/` (one per gate it exercises).
  **DRAFT** (path to create).
- This un-stubs the *intent* of `regression_001` (workflow-bypass) and `regression_006`
  (approval-bypass) into a real "the guard actually catches the bad case" assertion. `AUTO`

---

## 13. DoD v2 — the executable closure

DoD v2 is the machine-checkable successor to `done_contract.example.yaml`'s
`acceptance_criteria` + `hard_blocks`. It is computed by `G12`, not asserted by a human.
`AUTO`

**A run is `done` iff ALL hold (hard `AND`):** `AUTO`
1. Every `blocking: true` gate (`G01–G14`, `G16–G18`, **+ `G19` when `runtime_ai`**) has
   `status == "pass"`.
2. Every blocking gate's `bound_to` equals the run's `artifact.artifact_sha256` (or its
   declared scope, e.g. boot-id for runtime gates).
3. `reproducibility.tier1_byte.match == true`.
4. `reproducibility.tier2_ai_slots.all_cache_hits == true` AND
   `all_properties_passed == true`.
5. `supply_chain.canary.correctly_rejected == true` (G18).
6. The ProofPacket validates against `proofpacket.schema.json` and `packet_sha256`
   recomputes correctly.
7. `regression/run_all.py` exits 0 (`real_failed == 0` AND `coverage_floor_ok`).
8. The DoneContract `forbidden_actions` were not triggered (no writes outside
   `target_dir`, no external API calls in the generator path, etc. — already enforced).
9. **Owner/runtime-AI conditionals (D7/D4):** if `owner == "client"`, every
   `owner_gated:[client]` gate (incl. `G10`) is `pass`, not `skip`; if `runtime_ai == true`,
   `G19` is `pass`.

**Any single failure ⇒ `dod.done = false` ⇒ process exit 1.** Mike's gate is the *last*
`AND`-term, never a substitute for the machine terms: the human approves a run that is
*already* machine-green, per `gev_loop.yaml` governor `approval_threshold:
all_checks_pass`. `AUTO`

### DoD v2 → existing contract reconciliation

- `done_contract.example.yaml:required_tests` ("smoke.py passes / 18 unit tests")
  becomes a **subset** of DoD v2, not the whole of it. **DRAFT** — update the contract to
  reference the gate suite + bump counts as gates land (the file currently hardcodes "14
  checks / 18 tests"; these will move).
- `hard_blocks` ("No rollback path → no ship", "No production evidence → no skill
  extraction") map 1:1 onto `G04` (rollback) and the ProofPacket (production evidence).
  `AUTO`

---

## 14. Exit-code & CLI surface (how a gate run is invoked)

Every gate and the aggregate are CLI-runnable with a real exit code (CI-bindable),
mirroring `regression/run_all.py:__main__` and `smoke.py`'s convention. `AUTO`

```
# Run a single gate:
python -m app_studio.proof.gates.g05_ephemeral_env --artifact <dir>   # exit 0/1

# Run the full proof suite for a run, emit + validate ProofPacket:
python -m app_studio.proof.run --run-id <id> --archetype A1_BACKEND --owner RIG-internal --artifact <dir>
  → writes ProofPacket to .omx/state/rig-sovereign/proofpackets/<run_id>.json
  → exit 0 iff dod.done == true, else exit 1     # the hard AND, as an exit code
```

- `--archetype` takes a D7 value (`A1_BACKEND | A2_AI_PRODUCT | A3_AUTOMATION | A4_SAAS`);
  `--owner` takes `RIG-internal | client` and selects the owner-gated gate set (§2).
  The orchestrator entrypoint name is reconciled in MASTER-SPEC MF-4 (one of
  `app_studio.proof.run` / `app_studio.dod.done` — they are the same job). `AUTO`/`DRAFT`
- Output path mirrors existing `studio.py:_DEFAULT_OUTPUT_ROOT` convention
  (`.omx/state/rig-sovereign/...`). **DRAFT** (subdir `proofpackets/`).
- **CI wiring:** the proof suite is the build's final step; its exit code IS the build's
  pass/fail. SHA-pinned GitHub Actions (`G08`) run it on the generated artifact. `AUTO`

---

## 15. Build order for the proof system (sequenced, dependency-honest)

Aligns with `decisions-log.md` build order (P1 contracts → **P2 A1_BACKEND substrate** →
P3 determinism/DoD backbone → **P4 archetypes A4_SAAS → A3_AUTOMATION → A2_AI_PRODUCT**).
The proof system is **P3**, built against the **A1_BACKEND** spine first (it is the
load-bearing substrate every archetype sits on), then exercised on A4/A3, then extended
with the `G19` AI-product family for the build-last **A2_AI_PRODUCT** in P4. `AUTO`

1. `ProofPacket` dataclass + JSON Schema + `packet_sha256` self-integrity (§5) — incl.
   the `archetype` (D7 enum), `owner`, and `runtime_ai` fields. `AUTO`
2. `Gate`/`GateResult` contract + runner (§1) + `python -m app_studio.proof.run` (§14);
   `proof.check_start`/`proof.check_result` event emission per [`EVENT-SCHEMA.md`](./EVENT-SCHEMA.md).
3. `G05` ephemeral-env (§3) against **A1_BACKEND** → **un-stub `regression_002`,
   `MIN_REAL_TESTS` 6→7.**
4. `G06` k6 load (§4) reusing G05 boot. `FLAG` k6 AGPL posture confirmed first.
5. `G14` authz + `G10` tenant isolation + `G13` backup (§§8,9) reuse G05 env (G10/G14
   tenant probes mandatory under `owner=client`).
6. `G03` migration-shape, `G16` image-pin, `G09` secrets, `G01` 12-factor (static gates).
7. Tier-1/Tier-2 reproducibility (§6) — extend `test_010` to the A1_BACKEND template tree
   + AI-slot cache.
8. `G17` mutation, `G18` generator canary (§§7,12) — un-stub `regression_001/006` intent.
9. `G12` DoD-AND evaluator (§13) + `G08` CI/CD repro + `G15` economics (non-blocking).
10. **`G19` AI-product gate family (§2.1)** wired in P4 when **A2_AI_PRODUCT** is built
    (build-last), and made `applies_to`-active for any A1/A3/A4 run that sets `runtime_ai`.
11. Wire ProofPacket → provenance-pane data via the `proof.*` event fold (FORK-3 surface, P7). `AUTO`

Each step: build → adversarial red-team (does the gate catch its own canary?) → verify
(real exit code) → commit, raising `MIN_REAL_TESTS` as each REAL gate lands.

---

## 16. FLAG register (escalate to Mike before build)

| ID | FLAG | Why it needs Mike |
|---|---|---|
| F1 | **k6 AGPL external-CLI posture** (§4, §10) | Legal: subprocess-invocation of an AGPL CLI is the conservative read, but confirm before shipping the load gate. |
| F2 | **podman vs Docker for the ephemeral harness** (§3) | RIG fleet is Linux (podman/privileged-Docker question); macOS dev uses Docker Desktop. One-way-ish infra choice for `G05/G13/G14/G19`. |
| F3 | **All DRAFT thresholds** — `SLO_P95_MS`, `SLO_ERR_RATE`, `MUT_MIN=0.80`, `RTO_TARGET`, `AI_EVAL_MIN` (§§2.1,4,7,9) | Must be set from REAL per-archetype baselines, never fabricated (01-Q-R red-team lesson). Do not lock until a baseline run exists. |
| F4 | **V1 does NOT claim live bit-identical AI inference** (§6) | Reproducibility binds to cached-completion replay (D3), not batch-invariant kernels. A2_AI_PRODUCT's *runtime* AI is fail-closed/cache-fronted (D4), not byte-stable. Confirm we are not over-claiming inference reproducibility. |
| F5 | **`done_contract.example.yaml` hardcoded counts** ("14 checks / 18 tests", §13) | These move as gates land; needs an update pass so the contract and the gate suite do not drift. |
| F6 | **gate↔archetype↔owner applicability matrix** (§2 DRAFT) | The matrix is re-mapped to the D7 four + the `owner=client` axis; `G19` is A2-only (or any runtime-AI run). Must be filled at each archetype's golden-path build, not guessed now. |

---

*Spec §04 · Proof System & KPI Gates · binds INTENT KPIs #1/#3, 01-Q-R 12-item bar + 6
misses, decisions D1–D7. Re-lettered to the D7 canonical archetypes (A1_BACKEND /
A2_AI_PRODUCT / A3_AUTOMATION / A4_SAAS) + the orthogonal `owner: {RIG-internal, client}`
flag; the dead FORK-1 set (A1 SaaS / A2 backend / A3 admin / A4 CMS) is purged; the missing
AI-product archetype is injected as the build-last A2 with its own `G19` gate family; event
references point to `EVENT-SCHEMA.md`. Every gate = an exit code; every exit code = hash-bound;
"done" = the hard AND. Tags: AUTO (build as written) · DRAFT (confirm path/number at build) ·
FLAG (escalate, see §16).*
