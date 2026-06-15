# Sentinel Build Card
**AUTHORED EXPERIENCE BUILD CARD**
**The Proof IS the Merge Gate**

> The transformation is: *an untrusted change → behavioral proof → merge-gated certainty.*
> Not "the tests ran." Not "CI is green."
> Sentinel takes a diff whose blast radius nobody fully sees, finds the user-facing flows it actually touches, exercises them in isolation, and earns the right to merge by producing a proof artifact a human can watch. What can't be proven doesn't merge.
> If the system reports a green checkmark without behavior behind it, it is not QA — it is a confidence-theater factory.

---

## What This System Produces

**Entry state:** A change arrives — a PR, or local edits. It "works on my machine." Its real impact on user flows is unknown. Some failures are real bugs; some are flaky tests; some are environment drift. The system doesn't know yet, and a plain pass/fail can't tell them apart.

**Exit state:** Every impacted flow has been exercised and classified. Real defects are reported with video + visual diff + exact-line repro. Fragility was healed **without ever weakening an assertion**. A sealed ProofPacket is attached, and the merge gate is GREEN only because behavior was demonstrated — not because a count hit a number. What couldn't be proven is stated plainly, not buried.

The QA result is not a checkmark. It is an argument from evidence — one that can say, with a watchable artifact, "this flow does what it should," or "this is broken, here's the proof."

---

## The Two Halves It Fuses

Sentinel = **Ito's** pre-merge behavioral certainty (intercept the PR, run impacted flows in isolation, post video proof + failing lines to the timeline) × **TestSprite's** intent-aware self-healing loop (normalize the PRD into testable intent, classify failures bug|flake|drift, heal brittle tests without masking defects, feed structured fixes back to the coding agent — the 42%→93% mechanism).

The litmus test: *if a competitor's suite would let the same regression through, the QA is commodity. Sentinel catches what the suite can't see.*

---

## The Loop (every change re-enters it)

```
INTENT → PLAN → SPAWN → EXERCISE → OBSERVE
  → CLASSIFY (bug | flake | drift) → HEAL or REPORT → FEED FIX to agent
  → re-run → MERGE-GATE → MONITOR → INTENT
```

Six subsystems, each backed by real tools: Intake (GitHub PR + TestSprite intent normalizer), Planner (`codegraph_impact` → impacted flows), Executor (Playwright / chrome-devtools / TestSprite on isolated sessions), Oracle (bug|flake|drift classifier + self-healer), Reporter (proof artifact + PR timeline + merge gate), Sentinel-Watch (scheduled drift watch).

---

## The Sovereign Invariant — Heal, but Never Hide

Healing MAY repair selectors, waits, test data, and environment. Healing MAY NEVER weaken, relax, delete, or rewrite an assertion to force a pass.

> If making a test pass would require changing what it asserts, that is a real defect — STOP healing and REPORT it.

A heal that touches an assertion is the one thing Sentinel forbids. This is the line that keeps self-healing from masking regressions, and it is enforced as a hard gate: `guard_violations > 0` means a run can never be marked `met`.

---

## The 4-Layer Memory (it compounds across runs)

Persisted in Supabase (`migrations/0008_sentinel_memory.sql`), chaining into the append-only proof spine (`0003_proof_tables.sql`):

| Layer | Table | Holds |
|---|---|---|
| **L1 Working** | `sentinel_run_state` | the in-flight run: phase, in-flight flow ids |
| **L2 Episodic** | `sentinel_run_history` | one append-only row per run, chained to a sealed `proof_packets` row |
| **L3 Semantic** | `sentinel_intent` | the Goal Card — intent, invariants, must-never, acceptance criteria |
| **L4 Failure** | `sentinel_failures` | known bugs, flakes, drift, root causes, quarantine, learned recipes |

Because L2–L4 persist, each run inherits the spec, the known failures, and the learned recipes from every prior run — it never starts cold.

---

## Done Is Verified, Not Counted

A run is `MET` only when a real proof artifact demonstrates the locked done-test, confirmed in-scope bugs == 0, and assertion-guard violations == 0 — sealed as a ProofPacket and (for outward actions) gated behind a typed `APPROVE`. "N tests green," "the run finished," and iteration counts are telemetry, never the close.

---

## How To Run It

- **Engine (one pass):** `/sentinel [pr-number | path | blank] [--watch] [--fix]`
- **Goal harness (converge until proven):** `/sentinel-harness "<goal>" [target] [--max-iters N] [--workflow]`
- **Deterministic engine:** `.claude/workflows/sentinel-harness.js` (named workflow `sentinel-harness`).

RIG OP discipline: proof-not-assertion · adversarial verification (the assertion guard is plant-failure verified) · Gate-D on merge/deploy/webhook · honest SKIP/UNAVAILABLE is never a fake PASS.
