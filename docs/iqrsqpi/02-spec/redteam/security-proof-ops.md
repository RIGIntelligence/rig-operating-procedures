# Red-Team — SECURITY, PROOF & OPS

**Dimension:** Security · Proof system · Production ops
**Targets:** `02-det-prob-boundary.md`, `04-proof-kpi-gates.md` (read against the actual
code they claim to bind to: `determinism.py`, `regression/run_all.py`,
`contracts/done_contract.example.yaml`, `contracts/gev_loop.yaml`).
**Posture:** default skepticism. Goal = refute the spec, not endorse it.
**Verdict:** **SHAKY** — the *architecture* of the proof system is genuinely strong and
mostly exit-code/hash-bound as claimed, but several load-bearing gates are **named-but-vague
or actively contradicted by the code they cite**, and two production failure modes are
unmodeled. None of this is fatal; all are fixable before P3. But shipped as-is, the studio's
central promise ("ProofPacket or it did not happen") has holes a determined operator (or a
sloppy build) walks through.

Severity legend: **CRITICAL** (the proof claim is false / a gate can green a bad build) ·
**HIGH** (a real production failure mode is unmodeled or a gate is unbuildable as written) ·
**MEDIUM** (a gap that erodes trust or will bite at build) · **LOW** (tighten-up).

---

## Part A — Are the 12 KPI gates *real* (exit-code-bound, hash-bound)?

**Short answer: the framing is real; ~4 of the 12 are real-as-specified; the rest are real
in *shape* but their teeth are asserted, not yet specified.** The gate contract (§1
`GateResult`, Laws 1–4) is the best part of the whole spec — `no pass without exit_code==0`,
mandatory `bound_to`, tool-provenance capture. That is the right skeleton. The problem is the
gap between the skeleton and the muscle.

### A1. **CRITICAL — "every exit code is bound to a hash" is FALSE for the runtime gates as written.**
The thesis (§0) says *"every exit code is bound into a hash that points at the bytes that
produced it."* But the runtime gates — `G05` (ephemeral-env), `G06` (load), `G10` (tenant),
`G13` (backup), `G14` (authz) — bind to `artifact_tree_sha256 + "boot id"` (§3, §8, §9). **A
"boot id" is not a hash of anything.** A boot is a live process against a live DB with a
*seeded fixture*; nothing in the spec hashes the running state, the seed, the DB image
*content*, or the k6 script that produced the p95. So the chain is:

> exit_code(G06=pass) → bound_to = artifact_tree_sha256(static files) + opaque boot-id

The static-artifact hash does **not** entail the dynamic behavior the gate actually
measured. Two different seed fixtures, two different k6 scripts, or a different base-image
*digest at pull time* all produce the same `artifact_tree_sha256` yet a different load result.
The gate can pass at p95=400ms today and the *same* `bound_to` can pass at p95=2000ms
tomorrow — the hash binding is decorative for exactly the gates whose whole point is dynamic
proof (KPI #3). **Fix:** every runtime gate must bind to a composite content hash:
`sha256(artifact_tree ‖ seed_fixture_sha ‖ base_image_digest ‖ load_script_sha ‖ slo_params_sha)`.
Without it, KPI #3 ("scales reproducibly") is narrated, not proven — the precise failure the
thesis claims to forbid.

### A2. **HIGH — k6 thresholds (`G06`) use placeholder SLOs the spec itself admits are unset.**
§4 is honest that `SLO_P95_MS=500`/`SLO_ERR_RATE=0.01` are "starting hypotheses." But a gate
whose threshold is a placeholder **is not a build-failing gate** — it is a build-passing gate
with a TODO. Until a real baseline exists, `G06` will either (a) be set generously enough to
never fire (theater), or (b) flap. The spec sequences `G06` at build step 4 (§15) but the
SLO can only come from "the first real baseline" — a **chicken-and-egg** the build plan does
not resolve. **Fix:** specify a *baseline capture run* as a distinct, non-gating step that
*produces* the SLO, then a *ratchet* (regression-relative: "p95 ≤ 1.15× last green baseline"),
so the gate has teeth from run #2 without a fabricated absolute. Relative thresholds are the
only honest way to gate load before you have a number.

### A3. **MEDIUM — `G11` (AI-free patch lane) "generator trace audit" is named-but-vague.**
The gate claims to fail "if a patch run shows any model call in the generator path." But there
is **no specification of what a "trace" is, where it comes from, or how a model call is
detected.** §02 B1 (`test_z0_has_no_llm_import` — static, no model-client import reachable
from Z0) is the *real* mechanism, and it is strong. But §04 `G11` describes a *runtime trace
audit*, which is a different and weaker thing (you can import-ban statically; runtime tracing
requires instrumenting every egress). The two specs describe the same guarantee with two
different, unreconciled mechanisms. **Fix:** make `G11` *be* the static-import-ban gate (B1)
applied to the patch lane, not a hand-wavy runtime trace. Delete the "trace audit" framing or
specify the tracer (and then explain why static B1 isn't sufficient).

### A4. **MEDIUM — the regression honesty model has a real loophole the spec inherits.**
`04` leans hard on `regression/run_all.py` as the honesty backbone, un-stubbing gates to raise
`MIN_REAL_TESTS`. But reading the code: the exit gate is `failed==0 AND real_failed==0 AND
coverage_floor_ok`. `_held(status)` returns True for `FLAGGED`, `BLOCKED`, `REJECTED`. So a
test that returns `FLAGGED` (a *soft* signal) counts as `real_passed` and never trips
`real_failed`. That's defensible for the current guard tests, but as the proof system folds
runtime gates in, **a gate that degrades to `FLAGGED`/`skip` on tool error will read as "held"
and the build stays green.** Law 1 (§1) says a gate that can't run reports `skip` not `pass` —
good — but `run_all.py`'s `_held` treats `skip`... actually as *not* held (correct), yet the
ProofPacket DoD (§5.1) only checks `g.status == "pass"`. **These two honesty models are not
the same** and the spec uses them interchangeably. A `skip` is a hard fail under DoD §13 term
1 but a *non-fail* under `run_all.py`. Reconcile, or a gate that silently `skip`s (Testcontainers
not privileged on the fleet, podman missing, k6 binary absent) **passes `run_all.py` while
failing DoD** — and which one is the build's real exit code? **Fix:** state the single
authoritative exit surface (§14 implies `python -m app_studio.proof.run` is it) and make
`run_all.py` a *subset* with identical skip-semantics, or the studio has two contradictory
definitions of "green."

### A5. **LOW — `G12` DoD-AND is computed (§5.1) — this part is genuinely real.** Credit where
due: `dod.done = all(pass) AND tier1.match AND all_cache_hits AND all_properties AND every
bound_to non-empty`, with `packet_sha256` over canonical JSON minus itself. That is a real,
tamper-evident, computed AND. It is the strongest gate in the doc. Keep it; make the other 11
worthy of it.

---

## Part B — Ephemeral-boot · load · mutation · OWASP authz · secrets-vault · supply-chain-canary: specified or named-but-vague?

| Gate | Verdict | Why |
|---|---|---|
| **G05 ephemeral-boot** | **Specified (good), one CRITICAL gap** | 7-step sequence with per-step exit codes + `finally` teardown is real and buildable. **But:** see B1 below. |
| **G06 load (k6)** | **Half-specified** | Mechanics real (bind to k6 exit on threshold breach), but SLO is a placeholder ⇒ no teeth yet (A2). |
| **G17 mutation** | **Named, under-specified** | tool named (mutmut/Stryker), `MUT_MIN=0.80` DRAFT. **But:** see B2 — the *scope* loophole is unhandled. |
| **G14 OWASP authz/IDOR** | **Specified (good)** | unauth/IDOR/role probes auto-generated from OpenAPI; §02 §7 makes authz *structural* (Z1-pre-wired dependency). This is the strongest security gate. One gap: B3. |
| **G09 secrets-contract** | **Named-but-VAGUE** | see B4 — this is the weakest "security" gate and the spec barely specifies it. |
| **G18 supply-chain-canary** | **Specified in intent, vague in coverage** | see B5 — single canary ≠ canary-per-gate, and "correctly_rejected" is a single boolean. |

### B1. **HIGH — `G05`'s `/health == 200` proves liveness, not readiness, and the seed is the blind spot.**
A FastAPI app returns `/health 200` the instant Uvicorn binds — *before* the DB pool is warm,
before migrations are confirmed applied at the app layer, before any real query path is
exercised. The gate proves "the process started," which is weaker than "the app works." The
golden e2e (step 6) is supposed to cover this, but the e2e is per-archetype and **its
existence/depth is deferred to each archetype spec** — so `G05`'s real strength is entirely a
forward reference to artifacts that don't exist yet. Worse: the **seed fixture is
content-addressed but its *adequacy* is unspecified.** A trivial seed (one row) lets every
gate pass while proving nothing about scale or tenant-cross-contamination. **Fix:** require
`/health` to be a *readiness* probe (DB round-trip + migration-head check), and require the
seed fixture to satisfy a declared minimum shape per archetype (≥2 tenants for `G10`/`G14`,
≥N rows for `G06`), gated by `G18`'s canary.

### B2. **HIGH — `G17` mutation gate has a scope loophole that re-opens the vacuous-green hole it exists to close.**
`G17` says "only AI-authored *tests* are gated" (§7) and §02 §5 says property contracts are
"generator-authored, not AI" — so the AI "cannot grade its own homework." Good in principle.
**But** §02 §6 allows the AI to author a body that ships with AI-authored tests ("in some
flows"), and §6 also lets the slot **fail closed to a `NotImplementedError` stub** after N=3
regen failures. A `NotImplementedError` stub is *trivially mutation-proof* (no logic to
mutate) and *trivially property-passing if the property only asserts type/signature*. So the
escape hatch is: AI can't write a passing body → slot stubs out → mutation score on an empty
body is vacuously fine → **the build ships an `UNFILLED` slot and still computes `done`**,
because §02 §9 says "every Z2 slot PASS-or-honestly-UNFILLED." **An app full of `UNFILLED`
stubs is a green ProofPacket of a non-functional app.** The honesty is real (it's *recorded*
as UNFILLED) but "done" must NOT be true with any UNFILLED slot that is reachable on a golden
path. **Fix:** DoD must distinguish "UNFILLED-but-non-load-bearing" from "UNFILLED-on-a-golden-
path" and hard-fail the latter; mutation gate must exempt-and-flag stubs, not silently pass
them.

### B3. **MEDIUM — `G14` proves *deny on probe*, not *deny on the unprobed route*.** The probe set
is "auto-generated from the OpenAPI schema: every route with `{id}` + every state-changing
verb." That catches modeled routes. It does **not** catch a route the AI body *registered*
(§02 B11 forbids this structurally — good) nor a route that exists but isn't in the OpenAPI
doc (FastAPI lets you mount sub-apps / raw Starlette routes that bypass the schema). The
structural authz gate (§02 §7 step 2) inspects `app.routes` directly — *that* is the real
guard, and it's stronger than `G14`'s schema-derived probes. **`G14` should bind to `app.routes`
(the runtime route table), not the OpenAPI doc**, or an off-schema mutating route is invisible
to the IDOR probe. As written, the OWASP gate trusts the schema to be complete, which is the
exact assumption an attacker (or a careless template) breaks.

### B4. **HIGH — `G09` secrets-vault is the vaguest security gate and the spec under-delivers it.**
The entire specification of `G09` is one table row: *"secret-ref lint (own) … a raw secret
literal or bare-env secret in source."* That is **named-but-vague** to the point of being a
stub. There is no spec for: (a) what a "secret reference" *is* (Vault path? SOPS? sealed-secret?
cloud secret-manager ARN?), (b) what vault the generated app targets, (c) how secrets are
injected at *deploy* time (the §01 KPI bar said "reference+vault, not raw env" — but the whole
12-factor gate `G01` *requires* config-from-env, which is in direct tension: env is the
12-factor channel, yet secrets-in-env is forbidden — these two gates contradict unless you
distinguish *config* env from *secret* env, which neither gate specifies). A regex that greps
for `AKIA`/`sk-`/`-----BEGIN` literals is the floor, and even that isn't specified. **This is
the gate most likely to ship as theater.** **Fix:** specify the secret-reference format, the
target secret-manager per deploy target, the env-config-vs-env-secret distinction that
reconciles `G01`↔`G09`, and a real entropy/pattern scanner (e.g. gitleaks/trufflehog-class,
pinned) — not "lint (own)" with no rules.

### B5. **MEDIUM — `G18` canary is a single boolean over a single fixture; the gates' self-test is shallow.**
§12 is the right idea (the gates need a known-bad canary or they're untrusted), but the
ProofPacket field is `canary: {ran: bool, correctly_rejected: bool}` — **one canary, one
boolean.** The 12+ gates each have a distinct failure mode; one canary cannot exercise all of
them. §12 text says "one per gate it exercises" and "canary fixtures live at
`proof/canary/`" — but the *ProofPacket schema* (§5) only records a single aggregate boolean,
so per-gate canary results are not bound into the proof. A gate could be silently broken
(always-pass) and the single canary (which exercises a *different* gate) still reads
`correctly_rejected: true`. **Fix:** `canary` must be a *map* `{gate_id: {fixture_sha,
correctly_rejected}}` covering every blocking gate, and DoD must require *every* blocking
gate's canary to have fired. A self-test that doesn't cover every gate it vouches for is a
false assurance.

---

## Part C — Unmodeled production failure modes

### C1. **CRITICAL — DB restore is gated (`G13`) but RPO/RTO under a *real* failure topology is not modeled.**
`G13` takes a `pg_dump`, drops a table, restores, compares row-hashes, measures RTO. That
proves the *mechanism* exists. It does **not** model the failure modes that actually cause data
loss in production: (a) **point-in-time recovery** (PITR / WAL replay) — `pg_dump` is a logical
snapshot, not continuous; RPO under pg_dump-only is "since last dump" which for a real app is
hours of lost writes, and the gate never measures *that* RPO, it only asserts "a cadence is
declared in the manifest" (§9 step 6 — a *string in YAML*, not a tested recovery point); (b)
**restore into a schema that has since migrated** (restore an old dump against new code — the
expand/contract migration shape `G03` makes this likely and `G13` never tests it); (c)
**multi-tenant restore** (restoring tenant A must not resurrect tenant B's deleted rows). The
gate proves "we can round-trip a dump in a clean room," which is the *easy* 20% of DR. **The
hard 80% — RPO as an actual measured write-loss window, cross-version restore, tenant-scoped
restore — is unmodeled.** For a studio whose KPI #1 is "production-grade," shipping pg_dump
round-trip as "backup/RPO-RTO proven" is the kind of overclaim the round-1 red-team explicitly
punished.

### C2. **HIGH — base-image pinning (`G16`) pins the digest at *generation*, but nothing re-verifies it at *boot/deploy*, and the pinned digest can rot.**
`G16` asserts every `FROM` is `@sha256:…` and records it. Good — kills tag-floating. **But:**
(a) a pinned digest can be **deleted from the registry** (GHCR/Docker Hub garbage-collect
untagged digests; a base image you pinned 6 months ago may 404 on the next clean build) —
§11 step 3 (registry resolution) is marked *"optional, networked"*, so the one check that
catches a rotted digest is **non-blocking**; (b) `G05`/`G13`/`G14` "pull by digest" but if that
digest is gone, the ephemeral gate **errors**, and per Law 1 an errored gate is `skip`/`error`
— which (see A4) may not fail the build under `run_all.py` semantics. So a rotted base image
can turn the entire runtime-gate suite into `skip` and the build still computes `done` on the
static gates alone. **Fix:** registry-resolution must be **blocking** for any archetype whose
golden path uses that image, and a `skip` on a runtime gate due to a missing image must be a
hard DoD fail, not a soft skip. Also: no mirror/pull-through-cache strategy is specified, so
the studio's reproducibility depends on third-party registries not GC-ing — an external
dependency the "local-first" doctrine is supposed to eliminate.

### C3. **HIGH — fleet isolation is `schema-per-tenant` (`G10`) but the *generator/proof fleet's own* isolation is unmodeled.**
The spec models tenant isolation in the *generated output*. It does **not** model isolation of
the **build fleet itself**. The ephemeral-env gates run `docker/podman run` on RIG's shared
Linux fleet (§3, F2). Concurrent builds of two different client apps (owner=client, per
`03-archetypes-MODEL.md`) will: (a) compete for the same Docker daemon / port space / volume
namespace — §3 says "random port, clean volume" but not *network* isolation, so two ephemeral
Postgres on a shared bridge network can reach each other; (b) a malicious or buggy generated
*seed fixture* / Z2 body executes in stage-E sandbox (§02 §6 "no network, rlimits") — but the
**G05 boot is a full app with a real DB, not the stage-E sandbox**, and nothing says the boot
is network-isolated from the fleet's other tenants' boots or from the fleet control plane.
For a studio that builds **apps for external clients**, a generated app booting on a shared
fleet with reachable neighbors is a cross-tenant blast-radius the spec never bounds. **Fix:**
specify per-build network namespace / ephemeral isolated bridge, and state the trust boundary
for the G05 boot (it runs *generated*, partially-AI-authored code against a live DB on shared
infra — that is the highest-risk execution in the whole system and §04 treats it as routine).

### C4. **MEDIUM — secrets in the *proof artifacts themselves* are unmodeled.** The ProofPacket
captures stdout/stderr hashes (`evidence_sha256`) and the GateResult notes. Gate stdout from a
booting app, a failing migration, or a k6 run **routinely contains connection strings,
seeded credentials, tokens in error traces.** The spec hashes evidence but never says the
*raw* evidence (which must exist to be hashed and to be useful for debugging) is scrubbed.
The decision-provenance pane (§5.2, FORK-3) renders this to a **customer-facing "Guided-Trust"
view** (per D6). A ProofPacket that leaks a seeded DB password into the shareable trust layer
is a security incident built into the moat. **Fix:** mandate a secret-scrub pass on all
captured evidence before hashing/rendering; the Guided-Trust export must be proven scrubbed.

### C5. **MEDIUM — no gate proves the *generator's egress is actually zero* at runtime.** §02 B1
is a *static import ban* (strong, real). But §16/`G16` step-3 and §11 admit *networked*
checks exist in the operate lane, and §04 never specifies an enforced **egress firewall** on
the generation process. "Generation makes no outward calls" (`studio.py` C1 invariant) is
asserted by code structure, not enforced by a sandbox. A transitive dependency of the
generator (not the LLM client, just any pip dep) phoning home would violate the reproducibility
+ supply-chain claims and no gate catches it. **Fix:** run generation under a no-egress network
namespace (deny-by-default) and make a *blocked* egress attempt a recorded, build-failing
event — turning the C1 invariant from asserted to enforced.

### C6. **LOW — `done_contract.example.yaml` is a template full of `null`s and stale counts.** The
contract the DoD claims to be "the executable closure" of has `created_at: null`, `objective:
null`, `run_id: null`, and hardcoded "all 14 checks / 18 unit tests" (the spec's own F5 flags
this). Nothing validates the nulls are filled before a build is allowed. §04 DoD term 8 says
`forbidden_actions` are "already enforced" — **I found no enforcement code; they are YAML
strings.** The spec asserts an enforcement that the cited code does not contain. **Fix:**
either point to the actual enforcement (and if it doesn't exist, drop "already enforced") and
add a contract-completeness gate (no `null` in required fields) before build.

---

## What would make me flip the verdict to SOLID

1. **Bind runtime gates to a composite content hash** (A1) — seed ‖ image-digest ‖ load-script ‖
   SLO-params — so KPI #3's "reproducibly" is true, not decorative.
2. **One authoritative green** (A4): reconcile `run_all.py` skip-semantics with DoD §13 so a
   `skip`/`error` on any blocking runtime gate is a hard fail under *both*, and a rotted
   base-image (C2) cannot turn the runtime suite into a silent skip.
3. **Close the UNFILLED-on-golden-path hole** (B2): `done` must be false if any reachable slot
   is a `NotImplementedError` stub; the mutation gate must flag, not pass, stubs.
4. **Specify `G09` secrets properly** (B4) and reconcile it with `G01` (env-config vs env-secret).
5. **Model the hard 80% of DR** (C1) and the **build-fleet's own isolation** (C3) — the two
   genuinely unmodeled production failure modes for a *client-app* studio.

The bones are good — the gate contract, the computed DoD-AND, the structural authz, the
tiered reproducibility, the honesty-machinery reuse are all real and better than most. The
spec earns SHAKY (not WEAK) because every flaw above is a *fixable specification gap*, not a
broken thesis. But shipped as written, at least four gates are theater and two DR/isolation
failure modes are unowned — enough that "ProofPacket or it did not happen" would, in those
seams, certify builds that did not actually happen the way the packet claims.

---

*Red-team · SECURITY/PROOF/OPS · written against 02 + 04 and the code they bind to · graded
by severity · default-skeptical per doctrine.*
