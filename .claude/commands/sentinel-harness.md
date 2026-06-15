---
description: Sentinel Goal Harness — lock a Goal Card, then run /sentinel in a converge-until-proven control loop. Won't call "done" until the done-test passes with a proof artifact. Pass the goal as text; add a PR#/path target and flags.
argument-hint: "<goal>" [pr-number | path | blank] [--max-iters N] [--workflow] [--fix] [--watch]
---

# /sentinel-harness — Goal-Locked Proof Loop around /sentinel

> `/sentinel` is the **engine** — it runs one QA pass and reports. This harness is the **goal lock + convergence loop** around it: it writes a Goal Card, runs Sentinel, checks the result against the **done-test**, and *keeps going until the goal is provably met* — or it hits a cap / STOP-gate and tells you the truth. Nothing is called "done" on a count; only on a verified proof artifact.
>
> Built on the house doctrine: **North-Star-Lock** (Goal Card first, verified-not-counted), **Anchor** (one active project, honest reporting), **RIG OP** (proof + Gate-D), **Execution Doctrine** (one deliverable, ship the thing).

**Input:** `$ARGUMENTS`  — first quoted span is THE GOAL; an optional PR#/path is the target; flags tune the loop.

Read the engine doctrine first: [`~/.claude/commands/sentinel.md`](~/.claude/commands/sentinel.md). This harness does **not** re-implement the six Sentinel phases — it *drives* them.

---

## Step 0 · LOCK the Goal Card (no build without it)

Parse `$ARGUMENTS`. Write `.sentinel/goal-card.json` in the target repo and **echo it back to the user before running anything**:

```json
{
  "goal":       "<one sentence, the OUTCOME — in the user's words, not an artifact>",
  "done_test":  "<the exact observable proof — 'flow X passes with video + zero assertion-guard violations', readable in 10s>",
  "target":     "<pr:1234 | path:./app | running-app>",
  "out_of_scope": ["<named adjacent things we are NOT proving this run>"],
  "caps":       { "max_iters": 3, "token_budget": null },
  "gate_d":     "<merge|deploy|none>  // outward action that needs typed APPROVE, if any"
}
```

**Rules (North-Star-Lock §1, §6, §7):**
- If the goal is vague (`"make QA good"`, `"test it"`), **draft the card and ask for confirmation** before running. Don't guess a done-test.
- The `done_test` must be **buyer/outcome terms**, traceable to the goal in one step. Banned working-metrics: "N tests green", "looks done", "the suite ran", token/iteration counts. A count is not a done-test.
- `done_test` is the ONLY thing that closes the goal. A deadline may shrink scope, never lower the bar.

---

## Step 1 · The Converge Loop

```
LOCK ─▶ ┌─ DRIFT-CHECK ─▶ RUN /sentinel ─▶ EVAL vs done_test ─▶ BRANCH ─┐
        └──────────────────◀── feed structured patch ◀── (not met) ─────┘
                                                              │
                                  (met │ cap │ STOP-gate) ─▶ SEAL
```

Run this loop. `iter` starts at 1.

### 1a · DRIFT-CHECK (every iteration — North-Star L1, one line, out loud)
```
NORTH STAR: <goal> | DOING: iter <n> — <current flow set> | WORKING-METRIC == done_test? yes/no
```
If the thing you're optimizing this iteration ≠ the `done_test` → **STOP**, name the gap, ask if the goal changed. Do not silently re-aim.

### 1b · RUN
Invoke the engine on the locked target, with `--fix` so failures feed back:
- **Inline (default):** run `/sentinel <target> --fix` — drive the six phases (Intake → Planner → Executor → Oracle → Reporter) sequentially via the engine doctrine.
- **`--workflow`:** hand the converge run to the deterministic engine `~/.claude/workflows/sentinel-harness.js` (parallel flow fan-out + budget caps). See [Workflow mode](#workflow-mode) below.

Each RUN produces `.sentinel/runs/<ts>/REPORT.md` + a verdict + proof artifacts (video, visual diff, repro, assertion-guard log).

### 1c · EVAL (verified, not counted)
Check the run's **proof artifact** against the `done_test`. This is the gate — answer literally:
- Does an artifact exist that **demonstrates** the done-test (not just asserts it)?
- Confirmed-bug count for in-scope flows == 0?
- Assertion-guard violations == 0? (A heal that touched an assertion is an automatic FAIL — that's a real bug, not a pass.)
- Coverage of the impacted flows complete, or the gap explicitly stated?

Record per-iteration to `.sentinel/iterations.jsonl`: `{iter, verdict, bugs, healed, guard_violations, met, proof_path}`.

### 1d · BRANCH
| Condition | Action |
|---|---|
| `done_test` met + proof present | → **GREEN.** Go to SEAL. |
| Not met · `iter < max_iters` · budget ok · no STOP-gate | Apply the structured patch from the Oracle, `iter++`, **loop to 1a**. |
| `iter == max_iters` (cap hit) | → **STOP.** Report best state + remaining bugs honestly. No fake green. |
| **STOP-gate fires** (below) | → **STOP** and hand the user the fork. |

### STOP-gates (hard — these fire even under "keep going")
1. **Real-bug-needs-a-decision** — a confirmed defect whose fix changes intended behavior (the assertion guard caught it). Don't auto-patch product intent; surface it.
2. **Foundational question** — a fix would change the architecture/data model/auth. Resolve before building past it (Execution Doctrine R6).
3. **Infra two-strikes** — engine/MCP down or throttling after 2 retries / >15 min. Report the blocker; do not hammer or self-schedule retries (L6 / R-tooling).
4. **Gate-D** — `gate_d != none` and the loop wants to merge/deploy. **Never** auto-merge; require typed `APPROVE <goal>`.

---

## Step 2 · SEAL (close against the card)

Write `.sentinel/GOAL-RESULT.md` and report it:

```
GOAL:        <goal>
DONE-TEST:   <done_test>
RESULT:      MET ✅ / NOT MET ❌ / BLOCKED ⏸  — with the proof artifact path
ITERATIONS:  <n> of <max>   |  bugs fixed: <k>  |  flakes healed: <h>  |  guard violations: 0
PROOF:       .sentinel/runs/<ts>/REPORT.md  (+ video / visual-diff / repro)
GATE-D:      <armed & awaiting APPROVE | n/a | approved>
PARKED:      <out-of-scope + anything deferred>
NEXT ACTION: <the single highest-leverage next move>
```

Then seal the ProofPacket per RIG OP (`rig-ops proof seal` if available). Commit the spec + report + memory (never secrets/PII/recorded auth). If `gate_d` is armed, stop and wait for the typed approval — do not push or merge.

---

## Workflow mode (`--workflow`) — the deterministic engine

For autonomous or large suites, the converge loop runs as a deterministic Workflow (parallel flow fan-out, loop-until-proven, honors `budget`):

- Engine script: `~/.claude/workflows/sentinel-harness.js` (named workflow `sentinel-harness`).
- Launch: `Workflow({ name: "sentinel-harness", args: <the goal-card.json object> })`.
- It runs: **LOCK** (normalize goal → card) → **converge loop** [`pipeline` over impacted flows: exercise → observe → classify → heal/verify; then an EVAL agent checks the done-test] → repeats until `met`, `max_iters`, or `budget.remaining()` is low → **SEAL** (synthesis agent writes `GOAL-RESULT.md`).
- ⚠️ Workflow is **billed multi-agent orchestration** — only launch it when the user opts in (they pass `--workflow`, say "use a workflow", or ultracode is on). Otherwise run the loop inline.

---

## Honesty contract (non-negotiable)

- **No fake green.** "Done" requires a proof artifact that demonstrates the done-test. N green tests, "the run finished", or iteration count are NOT done.
- **No masked defects.** The assertion guard is sovereign — a heal that weakens an assertion is a FAIL, surfaced, never converged away.
- **No drift.** Every iteration restates the North Star; if the working metric diverges from the done-test, STOP.
- **No unattended hammering.** Two failed engine retries → stop and report, don't self-schedule.
- **No silent scope.** Parked/uncovered flows are listed in the result, not dropped.

---

**Provenance:** goal-harness wrapper over [`/sentinel`](~/.claude/commands/sentinel.md). Encodes North-Star-Lock (Goal Card + verified-not-counted), the Anchor Block, and RIG OP proof/Gate-D into a converge-until-proven control loop. Built for the RIG / Jake operating stack.
