---
description: Sentinel — continuous QA proof engine (Ito pre-merge interception ⊕ TestSprite intent + self-healing). Pass a PR# / URL for gate mode, a path for local mode, blank for the running app, or --watch for drift mode.
argument-hint: [pr-number | pr-url | path | blank] [--watch] [--fix]
---

# /sentinel — Continuous QA Proof Engine

> **Thesis:** QA is not a gate you pass — it's a continuous proof engine. Sentinel fuses **Ito's** pre-merge behavioral certainty (intercept the PR, run impacted flows in isolation, post video proof + exact failing lines to the timeline) with **TestSprite's** intent-aware self-healing loop (normalize the PRD, classify failures as bug/flake/drift, heal brittle tests *without masking defects*, feed structured fixes back to the coding agent). Nothing merges without a proof artifact.
>
> **The litmus test:** *if a competitor's test suite would let the same regression through, your QA is commodity. Sentinel catches what the suite can't see.*

**Input:** `$ARGUMENTS`

This command is the **conductor**, not the orchestra. It drives the Sentinel loop across tools you already own. It does **not** spin up Firecracker microVMs — see [Roadmap](#roadmap--the-platform-this-command-is-a-thin-client-for) for the platform this is a thin client for. The substrate here is a **disposable dev-server instance + isolated browser-MCP sessions + TestSprite's cloud sandbox**.

---

## Mode selection (dual-trigger, single brain)

Read `$ARGUMENTS` and pick the entry point. Same loop, two doors:

| If `$ARGUMENTS` contains… | Mode | Substrate |
|---|---|---|
| a PR number, PR URL, or `--pr` | **GATE** — Ito-style PR interception | `github` MCP timeline + disposable checkout |
| a filesystem path | **LOCAL** — that project/app | local dev server + browser MCP |
| `--watch` | **WATCH** — Sentinel-Watch drift mode | scheduled re-run (see Phase 6) |
| blank | **LOCAL** on the current repo's running app | local dev server + browser MCP |

Flags: `--fix` = after classification, emit + apply the structured patch and re-run (closed fix loop). Default is report-only.

> ⚠️ **TestSprite MCP loads only at session start.** If `ToolSearch select:testsprite_bootstrap` returns nothing, tell the user to `/mcp` or restart Claude Code, then re-run. **Never fake a TestSprite run.** If a tool is down or credits are exhausted, say so and stop — a missing run is recorded as `UNAVAILABLE`, never as a PASS.

---

## The loop (every PR re-enters it)

```
INTENT → PLAN → SPAWN → EXERCISE → OBSERVE
  → CLASSIFY (bug | flake | drift) → HEAL or REPORT → FEED FIX to agent
  → re-run → MERGE-GATE → MONITOR → INTENT
```

The six subsystems below map 1:1 to the architecture in the spec. Each names the **real tool** that does the work.

---

## Phase 1 · INTAKE — intent, normalized

**Goal:** a structured-intent store: *what is this change supposed to do, and which behaviors does it touch?*

**GATE mode:**
- `mcp__github__pull_request_read` (method `get` + `get_files` + `get_diff`) for the PR title, body, and changed files. Treat the PR description + linked issue as the informal PRD.
- Disposable checkout of the PR head (read-only; do not push).

**LOCAL mode:**
- `git diff` (vs the merge base, or working tree) for the change surface.
- Read any `docs/SPEC.md`, `.testsprite/standard_prd.json`, PRD, or issue text as the intent source.

**Intent normalizer (both modes):**
- Fuse **code inference** with the **normalized PRD**. The real normalizer is TestSprite: `testsprite_generate_code_summary` then `testsprite_generate_standardized_prd` → structured intent. Merge any human `docs/SPEC.md` invariants and "must-never" rules into it so we test the *intended* behavior, not just the inferred one.
- Write the result to `.sentinel/intent.json`: `{ goal, changed_surfaces[], acceptance_criteria[], invariants[], must_never[], auth_model }`.

**Intent-normalization fallback (validation query #5):** if the PRD is too thin to infer testable acceptance criteria, do **not** guess silently — list the criteria you *could* infer, flag the gaps, and ask the user to confirm or fill them. Human-in-the-loop is the fallback, not invention.

---

## Phase 2 · PLANNER — diff → impacted flows → ranked test plan

**Goal:** test what the change can break, ranked by risk — not everything, not nothing.

- **Impact analyzer (the real one):** `mcp__codegraph__codegraph_impact` on each changed symbol → "what would changing this break." Chain `codegraph_callers` / `codegraph_trace` to walk from the diff out to the **user-facing flows** that exercise it. This is Sentinel's edge: it tests flows the author didn't think to touch.
- **Live flow crawl:** for surfaces codegraph can't reach (config, copy, generated routes), do a shallow live crawl of the running app via `mcp__playwright__browser_snapshot` to enumerate reachable routes/states.
- **Risk rank (validation query #3):** rank impacted flows by blast radius × diff-coverage gap. Prefer testing the high-risk, low-coverage diffs first; cap the long tail and **`log()` what you deliberately didn't cover** — silent truncation reads as "covered everything" when it didn't.
- **Plan output** → `.sentinel/plan.json`: per flow `{ id, surface, type: UI|API|E2E|visual|a11y|mobile, risk, why_impacted }`.

---

## Phase 3 · EXECUTOR — spawn, exercise, observe

**Goal:** run the impacted flows in isolation, in parallel, and capture proof.

**Substrate (honest):**
- **Isolation** = a clean dev-server instance for this run (raised heap / clean DB) + **isolated browser-MCP sessions** (one context per parallel flow). Use `Testcontainers`-style ephemeral deps only if the project already wires them; otherwise note the shared-state risk in the report (validation query #4).
- **Parallel fan-out** = the **Workflow** tool (`pipeline`/`parallel`) or concurrent `Agent` calls — one lane per flow. A 200-case suite runs in the wall-clock of the slowest lane.

**Exercisers:**
- **UI / E2E:** `mcp__playwright__*` (preferred — deterministic, trace + video + screenshot) or `mcp__chrome-devtools__*` for perf/console/network depth. The `e2e-runner` agent owns journey generation + flaky quarantine; the `Interceptor` skill is the canonical browser-validation path.
- **API / contract:** drive endpoints directly (status, shapes, validation, pagination, error envelopes). Property/contract fuzzing where an OpenAPI schema exists.
- **Full FE+BE campaign:** hand the heavy lane to TestSprite — `testsprite_bootstrap` → `generate_frontend_test_plan` / `generate_backend_test_plan` → `generate_code_and_execute` with `serverMode:"production"`, `testIds:[]`, and **every invariant from `.sentinel/intent.json` fed via `additionalInstruction`** so it tests the hard rules, not happy paths. (The `/testsprite-e2e` command is the full 7-agent version of this lane — call it for depth.)
- **Auth:** mocked authentication + recorded session replay. Never paste real secrets into a test artifact.

**Observe:** capture for every flow → video/trace, screenshot, console, network, exact line refs. Stage under `.sentinel/runs/<ts>/`.

---

## Phase 4 · ORACLE — classify, then heal-but-never-hide

**Goal:** decide *why* each red flow failed, repair fragility, and let real defects through to the report intact.

### Classifier — bug | flake | drift (validation query #1)

For each failing flow, weigh these signals (highest-weight first):

| Signal | Leans **flake** | Leans **drift** | Leans **bug** |
|---|---|---|---|
| **Retry variance** (re-run N×) | passes on retry → flake | — | fails every retry → bug |
| **Selector entropy** | selector changed but flow intact → flake/heal | — | element genuinely gone → bug |
| **Network nondeterminism** | timeout/race resolves on wait → flake | upstream/env changed → drift | deterministic 4xx/5xx → bug |
| **Env delta** vs last green | — | dep/data/config moved → drift | — | 
| **Assertion delta** | — | — | behavior ≠ expected → **bug** |

Re-run each red flow up to 3× to measure retry variance before classifying. Record the classification + evidence per flow.

### Self-healer — Stagehand-style, with a hard assertion guard

**Healing is ALLOWED** to repair fragility: selectors, waits/timing, test data, fixture/env setup, navigation paths.

**Healing is FORBIDDEN** to touch the oracle: it may **never** weaken, relax, delete, or rewrite an assertion or an expected value to make a test pass.

> 🔒 **The non-negotiable invariant (inherited from TestSprite):** *if making a test pass would require changing what it asserts, that is a real defect — STOP healing and REPORT it.* A heal that edits an assertion is the one thing Sentinel forbids. (Validation query #2: this assertion-preservation policy is what provably prevents self-healing from masking regressions.) Every heal is logged with before/after; the assertion guard is plant-failure verified per [RIG adversarial-verification doctrine](#rig-build-discipline).

**Extra oracles, every flow:**
- **Visual:** baseline screenshot diff (pixel diff). New visual delta with no intent to change it → bug.
- **A11y:** run an accessibility pass on each surface (axe-core via the browser session). Violations are findings, not noise.

---

## Phase 5 · REPORTER — proof-as-merge-gate + closed fix loop

**Goal:** behavior, not a checkmark. No green without an artifact.

- **Report** → `.sentinel/runs/<ts>/REPORT.md`: PASS/FAIL headline, per-flow table (classification + evidence), confirmed bugs with **video + visual diff + exact-line repro steps + severity**, coverage delta, and an honest **"not covered / UNAVAILABLE"** note.
- **GATE mode — post to the PR timeline:** `mcp__github__pull_request_review_write` (or `add_comment_to_pending_review` / `add_issue_comment`) with the verdict + proof links + failing lines. Reviewers see the behavior.
- **Closed fix loop (`--fix`):** for each confirmed **bug**, emit a **structured patch** (file, line, the failing assertion, the proposed change) back to the coding agent, apply it, and **re-run the loop from Phase 3** for the affected flows. Converge — this is the 42%→93% mechanism, generalized. Healed flakes/drift are committed as test/env fixes, never as masked assertions.
- **MERGE-GATE:** the gate is GREEN only when **every impacted flow has a passing run with a proof artifact attached**, every confirmed bug is fixed-and-reverified, and the assertion guard logged zero violations. Otherwise the gate is RED and says exactly why. **Never** auto-merge — `merge_pull_request` is a Gate-D action requiring explicit human approval (typed `APPROVE`).

---

## Phase 6 · SENTINEL-WATCH — scheduled drift watch (`--watch`)

**Goal:** catch environment/data drift *between* merges, not just at merge.

- Re-run the existing `.sentinel/plan.json` (or the critical-flow subset) on a schedule. Wire it via the **`/loop`** skill for in-session cadence, or **`/schedule`** for an unattended cron routine. Do **not** hand-roll a daemon and do **not** self-schedule unattended retries against a throttling API (two-strikes rule).
- Diff each run vs the last green baseline → classify deltas as **regression** (alert) vs **drift** (flag). Track flake-trend over time in `.sentinel/watch/trend.jsonl`.
- On a new regression: open/alert and (if `--fix`) re-enter the fix loop.

---

## Capability invariant (Ito ⊕ TestSprite, merged)

What makes this categorically better than either half — and the rules that are not optional:

1. **Dual-trigger, single brain** — same engine answers "I'm coding, test this" (LOCAL) and "a PR opened" (GATE).
2. **Heal-but-never-hide** — repair selectors/waits/data; the assertion guard forbids any heal that weakens a real assertion. Trust survives self-healing.
3. **Proof-as-merge-gate** — no green checkmark without video + visual diff + repro attached.
4. **Closed fix loop** — failures don't just report; they emit a patch, re-run, and converge.
5. **Drift watch** — scheduled re-runs catch env/data drift between merges.
6. **Honesty over momentum** — TestSprite down / credits out / tool error → `UNAVAILABLE`, never a fake PASS. Partial coverage is stated, not buried.

---

## Execution notes

- **When to go multi-agent:** if the user opts into orchestration, run Phases 3–4 as a **Workflow** — `pipeline` over impacted flows, each flow exercised → observed → classified, healing/verify in a `parallel` stage. Adversarially verify each confirmed bug (a skeptic agent tries to refute it) before it reaches the report. Otherwise run inline with sequential `Agent` calls (`e2e-runner`, `forge-qa`).
- **Artifacts dir:** everything Sentinel writes lives under `.sentinel/` in the target repo. Add it to `.gitignore` except `REPORT.md` and `plan.json` if the user wants them tracked. Never commit secrets, videos with PII, or recorded auth.
- **Compounding:** `.sentinel/intent.json` + the watch trend persist, so each run inherits the prior intent, known flakes, and coverage gaps — like the `/testsprite-e2e` Level-6 memory, scoped to the change.

---

## RIG build discipline

This command obeys the house doctrine: **proof, not assertion** (every PASS is backed by a real run's artifact); **adversarial verification** (the assertion guard and each confirmed bug are plant-failure verified — break it, confirm RED, restore); **Gate-D** (no merge/deploy without typed human `APPROVE`); **honest SKIP/UNAVAILABLE never a fake PASS**.

---

## Roadmap — the platform this command is a thin client for

This slash command orchestrates **existing tools**. The full **Sentinel platform** from the source card is a separate, multi-week build (do not pretend this command is it):

- **Substrate:** Firecracker microVMs + CodeSandbox SDK (<1s snapshot/restore, <2s clone) for true parallel isolation; Testcontainers for ephemeral deps.
- **Execution layer:** Playwright + Selenium + Stagehand (self-healing selectors) + browser-use + Cypress + WebdriverIO + Appium (mobile) + Schemathesis + k6 + Newman/Hoppscotch.
- **Oracles:** BackstopJS / pixelmatch / odiff (visual) + axe-core (a11y) + Istanbul/nyc (coverage→risk).
- **Orchestration & reporting:** LangGraph/CrewAI planner→executor→oracle→reporter graph + Allure Report + OpenTelemetry/Grafana/Prometheus (drift dashboards).
- **Glue:** an MCP server (TestSprite-style) exposing Sentinel to IDEs + a GitHub App (Ito-style) for the PR webhook and timeline posting.

When the user wants to *build that*, it's a phased roadmap (Executor core → Intake+Planner → Oracle → Reporter+fix loop → Sentinel-Watch → hardening), not a prompt. Log it; don't fake it.

---

**Provenance:** merges the scoped *Ito | Automated QA for High-Velocity Teams* and *CodeSandbox* cards with TestSprite's published capabilities and 20 named open-source projects. Built as a global slash command for the RIG / Jake operating stack.
