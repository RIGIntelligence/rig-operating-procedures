# Red-Team — Robustness & Determinism (the core thesis)

**Dimension:** ROBUSTNESS & DETERMINISM — the det/prob boundary, cached-completion
reproducibility, the verification gate + HARD ASYMMETRY, and whether the robustness claim
rests on a *mechanism* or an *assertion*.
**Inputs read:** spec §01 (architecture-lattice), §02 (det/prob boundary), §04 (proof/KPI
gates); `decisions-log.md` (D1–D7); `01-Q-R-round1.md` (graded research + KPI bar);
**plus the actual code** `app_studio/determinism.py`, `regression/run_all.py`, `studio.py`,
`contracts/gev_loop.yaml`.
**Stance:** default skepticism. Goal was to *refute* the thesis on this dimension.
**Date:** 2026-06-04.

---

## VERDICT: SHAKY

The boundary *design* is genuinely good — better than most "deterministic codegen" hand-waving
I've seen. The four zones, the monotone `final = det_pass AND (NOT ai_veto)` lattice, the
fail-closed stub, and the "AI never sees Z0/Z1 source" rule are real mechanisms, not vibes. The
Phase-0 floor (`artifact_tree_sha256`, the real-vs-stub honesty model) is honest and already
green.

But the spec is **SHAKY, not SOLID**, because the robustness claim leaks at three load-bearing
seams where the doc asserts a property that the *current artifacts contradict or do not yet
implement*. The most serious one — R1 — is a live contradiction inside the repo right now:
**the only verification path that actually exists today (`gev_loop.yaml`) puts two LLM agents in
the generator's control/verification path**, which is exactly what §02 Z0 declares "FORBIDDEN —
hard." A spec that contradicts the running config it cites is not yet airtight. Every other
finding is a place where the word "proved" should read "designed, not yet built."

The thesis is **refutable as written**, but **repairable**. None of the holes are fatal to the
idea; all are fatal to the claim "the boundary is a property of the code, proved by B1–B16" (§02
closing line) — because today it is a property of the *plan*, and one cited config violates it.

---

## CRITICAL findings (must-fix — the claim fails without these)

### R1 — The verification path already contains AI, contradicting the Prime Invariant. `CRITICAL`

**Refutation.** §02 §1 Zone **Z0** = "Generator core / control / **verification**" → AI
**"FORBIDDEN — hard"**, enforced by "static scan: no model-client import reachable from these
modules." §01 §0 Prime Invariant: the LLM "never lives in the generator's
control/verification path." §04 §1 Law 1: "No gate may report pass without a real exit_code == 0
from a real tool."

But the **actual** verification path that ships in the repo today is `contracts/gev_loop.yaml`,
and it reads:

- `evaluator: agent: Claude Code, model: sonnet` — step 4 `evaluator_critiques_output`.
- `verifier: agent: Codex CLI` — step 6 `verifier_final_check`, output `final_verdict`.
- `governor: ... approval_threshold: all_checks_pass` gated on `verifier_pass`.

So the run's gate to Mike (`step 7`, `gates: [verifier_pass]`) is **downstream of an LLM
verifier's verdict**. That is an AI in the verification path with *upgrade* power over whether a
run reaches approval — the precise thing §02 §8 swears is "structurally impossible." The spec
(§02, §01) never once mentions `gev_loop.yaml` or reconciles its GEV roles against the four-zone
model. Two incompatible verification models coexist in the corpus; the boundary doc silently
assumes its own and ignores the one with running config.

This is not pedantic: `regression_005` (`test_005_same_family_verifier`) is a **real, passing
test today** whose entire purpose is to police *which LLM family verifies* — proving the team's
own live model is "an LLM verifies the output," not "a deterministic gate verifies the output."
The det-gate model in §02 and the GEV-loop model in the contracts are in direct conflict.

**Why it's CRITICAL.** The robustness thesis *is* "AI is not in the verification path." If the
only verification artifact that exists puts AI in the verification path, the thesis is currently
false-in-practice, and the §02 §8 asymmetry ("AI may only downgrade") is enforced on a component
(`ai_verifier`) that the *other* spec file treats as the primary verdict-giver.

**Must-fix.** Pick one model and make the docs agree:
1. Either **demote GEV's evaluator/verifier to advisory-only** (downgrade-only per §02 §8) and
   make a deterministic gate suite (§04 G01–G18) the *sole* verdict source feeding
   `verifier_pass` — and **rewrite `gev_loop.yaml`** so `approval_threshold` reads from the
   deterministic DoD-AND, not from `verifier_pass: <LLM verdict>`; or
2. explicitly scope GEV as a *human-dev* loop outside the generator, distinct from the
   spec-time pipeline — and say so in §01/§02.
   Until one is done, B12 (`test_ai_cannot_upgrade_deterministic_fail`) tests an asymmetry the
   shipping config violates.

---

### R2 — Cached-completion reproducibility is real *as caching*, but the spec overstates it as
*reproducibility*; on cache-miss it is undefined and the "drift = fail" rule punishes legitimate
regeneration. `CRITICAL`

**Refutation.** §02 §4 and §04 §6 make the cache the binding T2 mechanism: "On a hit, the body
is replayed from cache — no model call." True and testable. But the *reproducibility* claim
(KPI-1: "runs reproducibly") is only as strong as **what happens on a cache miss**, and there the
spec is contradictory:

- §04 §6: "a cache miss on replay is a `fail` for the reproducibility gate (the AI slot
  drifted)." So a fresh machine / cleared cache / new slot **cannot** produce a reproducible run
  by definition — it *must* miss, therefore *must* fail the repro gate. The cache makes *replay*
  byte-stable, but **the first build of any spec on any clean environment is non-reproducible by
  the spec's own gate**, and any environment without the prior cache directory can never satisfy
  KPI-1. The "reproducibility" is really "**replayability of one prior recording**," which is a
  weaker and machine-bound property than INTENT's "byte-reproducibly on the deterministic floor"
  implies.

- The cache key (`sha256(prompt ‖ model ‖ params ‖ signature ‖ slot_id)`, §02 §4) **does not
  include the cache contents' provenance chain**. If the prompt-template that generates `prompt`
  changes by one token, the key changes and every prior cached body silently misses → mass repro
  "drift" failures that are actually *intended* template evolution. There is no migration story
  for the cache across generator versions. §01 §3 says "CVE bumps never re-roll the LLM" via the
  AI-free patch lane — but a CVE bump that touches a dependency *referenced in a slot's
  `allowed_imports` or signature* changes the slot signature → changes the key → forces a
  re-roll. The patch lane's "no re-roll" guarantee has an unhandled escape hatch.

- §02 §4 says temperature=0 + pinned seed is "the default (DRAFT)" but §04 §6 F4 explicitly says
  V1 does **not** depend on bit-identical inference. So on a legitimate cache miss the model is
  re-rolled at temp 0 on a **non-batch-invariant** stack and the result may differ byte-wise from
  the cached body → the repro gate fails not because the *app* is wrong but because the *cache is
  cold*. The mechanism is sound for "prove this exact run replays"; it is **not** sound for
  "prove this spec reproduces," which is what the KPI claims.

**Why it's CRITICAL.** KPI #1 ("deploys + runs, reproducibly") is the studio's reason to exist
(INTENT deletable-test). If "reproducibly" silently means "iff you carry the original cache
directory and never change a prompt template," that is a materially weaker guarantee than the
INTENT sentence sells, and it will surface as confusing red builds the first time someone builds
a known-good spec on a clean checkout.

**Must-fix.**
1. State the honest guarantee precisely: **T2 = "this recorded run replays byte-stable"**, NOT
   "this spec reproduces from cold." Put the cold-build behavior in writing: a cache miss on a
   *new* slot is `pass` (record + verify + cache); a cache miss on a slot that *had* a committed
   completion for the *same key* is `fail`. The current §04 §6 conflates the two.
2. Define cache-key versioning + a migration/repin path so prompt-template evolution and
   CVE-driven signature changes don't read as "AI drift." Bind `prompt_template_version` and
   `generator_lock_sha256` into the key namespace, and make "key changed because generator
   changed" a *distinct, non-blocking* status from "key matched but completion differs."
3. Make the **ProofPacket carry the completions themselves** (or a content-addressed store the
   packet references), so reproducibility does not depend on an out-of-band cache dir that can
   evaporate. §04's ProofPacket stores `completion_sha256` but not a guaranteed-resolvable body.

---

## HIGH findings (must-fix before the boundary can be called "proved")

### R3 — The entire boundary is *specified*, not *built*; §02's closing claim ("a property of the
code, proved by B1–B16") is false today. `HIGH`

**Refutation.** §02 §10 lists 16 invariants "each = at least one test … they live in
`app_studio/regression/`." I read `regression/run_all.py`. It contains **ten** tests
(`regression_001`–`010`), **four of which are stubs** (`001/002/004/006` return `SKIP`), and
**none** of B1–B16 exist by those names. The real assertions are: allowlist-text checks
(003/007), YAML-text checks (005/008/009), and one genuine determinism test (010,
`test_010_model_drift_replay`). That last one is good and real. But:

- B1 (`test_z0_has_no_llm_import`) — **does not exist.** §02 claims it's "already satisfied." It
  is satisfied *trivially* because there is no LLM client in the repo at all yet — not because a
  static import-lint enforces it. The moment Z2/`slots/` lands (the whole point of the spec), B1
  must become a *real* enforced gate, and nothing in the codebase enforces it now. "Already
  green" (§02 §10) is true only in the vacuous sense "no AI exists to leak."
- B7/B15 same: green because the pipeline is empty of AI, not because a guard holds the line.
- The asymmetry function (§02 §8 `final = det_pass AND ai_not_blocking`), the slot contract, the
  completion cache, the verification gate's four stages — **zero of these exist in code.** They
  are well-drawn, but the robustness rests on them, and they are drawings.

**Why it's HIGH not CRITICAL.** It's honest *plan*-stage work; the spec mostly tags these
`DRAFT`/`NEW`. The problem is the **rhetoric**: §02's last line and the "AUTO — green-on-Phase-0
today" para read as *proof claims* when they are *plan claims*. Robustness on this dimension is
asserted-by-roadmap. The single most dangerous moment for the whole studio is the first commit
that adds an LLM client, because that is when B1/B2/B15 stop being vacuous — and the enforcement
for that exact moment is not yet written.

**Must-fix.** Before any `slots/` or LLM-client code lands: implement **B1, B2, B15 as real
static-import-lint regression tests** (un-stub them, raise `MIN_REAL_TESTS`), so the guard exists
*before* the thing it guards. Re-word §02 §10 / §01 §1.1 to say "designed; B1/B7/B15 are vacuous
today and become enforced at first-AI-commit," not "already satisfied."

### R4 — The det-gate cannot fully *prevent* vibe-slop; it bounds it. The 70-85%/≤30% split is
asserted, and the property contracts have an unmodeled authorship gap. `HIGH`

**Refutation.** The thesis is "verification gate + asymmetry prevents vibe-coded slop." It
prevents *structurally invalid* slop (won't typecheck, edits a template, registers a route, calls
`os.system`) — genuinely. It does **not** prevent **plausibly-wrong business logic**, and the
spec's defense against that is the property contract — which has a hole:

- §02 §5: "A property contract … is **not** written by the AI (the AI cannot grade its own
  homework)." Good rule. But §04 §7 G17 exists *specifically because* "the AI authors both the
  function and its tests." So which is it? §02 says properties are generator-authored; §04 §7
  gates AI-authored tests. **The two sections disagree on who writes the behavioral floor.** If
  properties are truly all RIG-authored, G17 (mutation testing AI tests) is testing tests that
  §02 says don't exist; if the AI does write some tests, §02 §5's "cannot grade its own homework"
  is violated and mutation-testing is a *mitigation*, not a *guarantee*.
- The generator-authored property contract for a *novel domain slot* is itself hard to write
  well. A pricing-calc's properties (`>=0`, monotonic, idempotent) are doable; an arbitrary
  "narrow business-logic function" the spec keeps citing may have properties that are as hard to
  specify as the code — at which point the human writing the property *is* doing the hard part,
  and the AI slot's value shrinks. The spec never bounds *which* business logic is property-able.
  Slop-prevention is only as strong as the property author's coverage, and that's a human
  bottleneck the spec doesn't price.
- §02 §1 "DRAFT — slot budget ≤30% Z2 LOC" is presented as derived from FORK-1's "70-85%
  deterministic spine." But 01-Q-R explicitly **red-flagged FORK-1's numbers** ("treat all
  unaudited numbers as suspect"; PGS was fabricated). The ≤30% cap is therefore an
  unvalidated number dressed as a derived one. As a *mechanism* (measure Z2 LOC / total, fail if
  over) it's fine; as a *threshold* it's a guess, and §02 §11 admits "needs Mike's number."

**Why it's HIGH.** "Prevent slop" is over-claimed; "bound and quarantine slop" is what the gate
delivers, which is still strong. But the property-authorship contradiction (R4a) is a real
internal inconsistency that changes whether T2′ is a *guarantee* or a *best-effort*.

**Must-fix.** Reconcile §02 §5 vs §04 §7: state explicitly whether AI ever authors a test, and if
yes, demote §02 §5's claim to "AI-authored tests are mutation-gated; only RIG-authored properties
are trusted-by-construction." And re-tag the ≤30% cap as `FLAG (unvalidated)`, not a FORK-1
derivation, since FORK-1's numbers are flagged suspect by the very round it cites.

---

## MEDIUM findings (robustness erosions, not refutations)

### R5 — `artifact_tree_sha256` is byte-reproducible for *content* but not against the
environment that produces it. `MEDIUM`

The hash (real, good code) covers relative path + bytes, excludes `node_modules/dist/.git`. But
"same spec → byte-identical tree" depends on **everything that writes a byte into a templated
file being deterministic**: no wall-clock (`canonical_stamp` handles this — good), no host paths,
no locale/encoding drift, no tool-version strings baked into generated files (e.g. a generated
`package-lock.json` or an OpenAPI doc that embeds a FastAPI version, or `openapi-typescript`
output that varies by tool minor version). §02 §3 / §04 §6 pin "the OpenAPI→TS generation is Z1
deterministic" *by assertion* ("must be byte-deterministic or it is wrapped to be"). The wrapping
is the unbuilt part. Tier-1 is only as deterministic as the **least deterministic tool in the
emit path**, and the spec lists several third-party emitters (orval/openapi-typescript, syft
SBOM, alembic autogenerate) whose byte-output stability across versions is unproven. `test_010`
proves it for *today's pure-Jinja frontend*; it does **not** yet prove it for the FastAPI +
OpenAPI + generated-client tree that A2-first depends on.

**Must-fix-lite.** Extend `test_010` to the A2 backend + OpenAPI + TS-client tree *before*
declaring Tier-1 covers them (§04 §6 says "extend it" — it isn't extended yet), and add a
tool-output-stability canary per third-party emitter (does `orval vX` produce identical bytes
twice, and across the pinned patch range?).

### R6 — Alembic `--autogenerate` is non-deterministic and is on the determinism floor. `MEDIUM`

§04 §3 G03 derives migrations from "schema diffs (Alembic)." Alembic autogenerate output ordering
and naming is **known to vary** (op ordering, auto-named constraints/indexes). If a generated
migration file is in the Tier-1 hashed set, two builds can diverge purely from autogenerate
nondeterminism — a Tier-1 failure that is a tool artifact, not a real drift. The spec treats
migrations as deterministic (Z1, §02 §1) without flagging this. Either migrations must be
**rendered from the schema by a RIG-owned deterministic emitter** (consistent with D5's
"copy patterns, don't couple") or excluded from Tier-1 and behaviorally gated instead.

### R7 — The HARD ASYMMETRY is sound *only if* the deterministic gate is the *only* grantor of
PASS — but §04 §13 DoD term 7 folds in `regression/run_all.py` exit 0, which today depends on
`coverage_floor_ok` (a count), not on behavioral correctness. `MEDIUM`

The asymmetry (`final = det_pass AND NOT ai_veto`) is genuinely safe as a lattice. But "det_pass"
is only as strong as the deterministic gates behind it. Today DoD term 7 = "`run_all.py` exits 0,"
and `run_all.py` exits 0 when `real_failed==0 AND real_tests>=6`. Six text/YAML-grep tests + one
determinism test is a *thin* `det_pass`. The asymmetry correctly prevents AI from flipping a
fail, but a thin det-gate means few things ever *become* a fail. The robustness rail is real; the
thing it's bolted to is currently lightweight. As gates G01–G18 land this strengthens — but until
then "det_pass" is mostly "the allowlist YAML still says the forbidden words."

---

## What is genuinely SOLID (so the fixes target the right things)

- The **four-zone model + monotone-down lattice** (`final = det_pass AND NOT ai_veto`) is a
  correct, testable safety construction. The instruction "the function computing `final` never
  reads the AI signal in the FAIL branch" (§02 §8) is exactly right and easy to enforce.
- **Fail-closed-to-stub** (§02 §6, `raise NotImplementedError`) is the correct failure mode — an
  honest unfilled slot beats a shipped bad body. This is anti-slop done properly.
- **"AI never sees Z0/Z1 source"** (§02 §2 invariant, `test_slot_prompt_excludes_structure`) is a
  strong structural defense against the model "helpfully" rewriting structure.
- **Structural authz** (§02 §7: auth dependency lives in Z1 template the AI never touches;
  static gate asserts every mutating route has it) is a real mechanism, not a hope — *if* G14 is
  actually built.
- `determinism.py` and the **real-vs-stub honesty model** (`MIN_REAL_TESTS`, stubs return SKIP and
  can't inflate the headline) are the most trustworthy things in the repo. The discipline that
  produced `test_010` is exactly what the rest needs.

---

## Where the robustness claim rests on assertion vs mechanism (the scorecard)

| Claim | Mechanism exists? | Verdict |
|---|---|---|
| Det/prob boundary is airtight | Design yes; **`gev_loop.yaml` puts AI in verify path** | **R1 — leaks today** |
| AI cannot leak into control/verify path | B1 static-lint **not built**; vacuously true (no AI yet) | **R3 — asserted** |
| Cached-completion reproducibility is real & testable | Replay: real. Cold-build repro: **undefined/fails** | **R2 — overstated** |
| Verification gate prevents vibe-slop | Bounds structural slop (real); business-logic slop **bounded not prevented** | **R4 — over-claimed** |
| HARD ASYMMETRY prevents upgrade-to-pass | Lattice correct; det-gate behind it is **thin today** | **R7 — sound but lightweight** |
| Tier-1 byte-identical | True for today's frontend; **A2/OpenAPI/Alembic unproven** | **R5/R6 — partial** |

The boundary is a **property of the plan**, not yet "a property of the code, proved by B1–B16."
That sentence (§02 close) is the single most over-stated line in the corpus and should be
re-tagged until the guards exist.

---

## TOP 3 MUST-FIX

1. **Reconcile `gev_loop.yaml` with the Z0 boundary (R1).** The shipping verification config puts
   Claude/Codex *in* the verdict path; §02 forbids exactly that. Make the deterministic gate suite
   the sole PASS-grantor and demote GEV LLM roles to downgrade-only advisory — or scope GEV out of
   the spec-time pipeline. Until then the core thesis is contradicted by a file it cites.
2. **State the honest reproducibility guarantee and define cold-build + cache-versioning (R2).**
   T2 = "recorded run replays," not "spec reproduces from cold." Separate "new-slot miss" (pass)
   from "key-match-but-bytes-differ" (fail), version the cache key by prompt-template + generator
   lock, and carry completions in/with the ProofPacket so repro doesn't depend on a volatile dir.
3. **Build B1/B2/B15 (the no-AI-in-Z0 static-import lint) BEFORE the first LLM client lands, and
   re-tag "already satisfied" (R3).** The guard must exist before the thing it guards; right now
   the invariants are vacuously green and the most dangerous commit (first AI) is unguarded.

---

*Red-team · robustness & determinism · 2026-06-04. Refutation attempt: partially successful — the
thesis is sound in design but SHAKY in claim, with one live contradiction (R1) inside the repo.
Repairable without abandoning the architecture.*
