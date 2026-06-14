# /checkpoint-cycle — Single-Writer Cycle/Rebuild Memory Loop

**The Persisted Checkpoint IS the Continuity.**
Run an unbounded session as a chain of rebuilt short ones. Doctrine:
`docs/authored-experience/build-cards/bc-cyclic-memory.md`. Operational core:
`rig_ops/checkpoint.py` (real, tested — this command drives it, it does not re-implement it).

---

## INVOKE

```
/checkpoint-cycle $ARGUMENTS
```

Pass the session dir (default `./.rig/session`) and the project memory path (default
`./MEMORY.md`). Run this as the **writer subagent** — NOT the main agent. The main agent keeps
working; you checkpoint on schedule and rebuild at the limit.

---

## THE LOOP (state machine)

```
INIT -> [main agent works] -> due(util)? --yes--> WRITE checkpoint -> PROMOTE? -> back to work
                                   |                                                    |
                                   no                                          util near limit?
                                                                                        |
                                                                                      REBUILD
```

1. **INIT** — `read_checkpoint(session_dir)`; if it exists, seed the new window from its 11 fields.
   This is a rebuild seed, not a fresh start.
2. **WATCH** — at each turn, check `due_checkpoints(utilization, already_done)`. Fires at ~20/45/70%.
   Extract EARLY — never wait for the ceiling (compression is worst exactly when the window is full).
3. **WRITE** — when due, run the writer: read the conversation, distill the **11 fields**, call
   `write_checkpoint(session_dir, fields)`. Incremental update to the last checkpoint, not a one-shot
   summary. The main agent does NOT pause and does NOT keep its own notes.
4. **PROMOTE** — for each observation, `log.observe(key)`. When one stabilizes (≥2 checkpoints),
   `promote(obs, evidence, project_memory, log)` — L1→L2, through the write-gate. No evidence → refused.
5. **REBUILD** — near the true window limit: cut the window, open a new one, reconstruct from the
   persisted files. One Cycle complete. No upper bound on cycles.
6. **HISTORY FALLBACK** — when a detail is missing from structured memory, query the raw trace
   (FTS5 `history` tool) for the original record. Retrieve; do not re-derive.

---

## WORKED EXAMPLE

`/checkpoint-cycle --session ./.rig/session --memory ./MEMORY.md` on a 210-turn Alex Recruiting build:

- **20% (40K):** writer writes checkpoint.md — current_intent="scaffold app-arc a4 + offers pipeline",
  task_tree="auth→models→routers→pipeline UI", involved_files="server/app/models/offer.py,
  src/pages/PipelinePage.tsx", runtime_state="a4 emitted, npm installed". 11/11 fields present.
- **45%:** errors_and_fixes="alembic head mismatch→regenerated 0002"; design_decisions="offers =
  funnel, not flat list".
- **70%:** cross_task_discoveries="coach email needs verified-measurables gate before send".
- **promote:** "offers = funnel" now seen in 3 checkpoints → `promote(obs, ["chk1#a1","chk2#b2",
  "chk3#c3"], "MEMORY.md", log)` → appended to MEMORY.md with evidence hashes. Gate: PASS.
- **rebuild @ ~90%:** new window seeded from checkpoint.md; the model never sees a break.
- **turn 188:** "why did we drop the flat list?" not in structured memory → history tool returns
  turn-52. No re-derivation. `cycles=2, checkpoints_per_cycle≈3, promotions=1, lost_decisions=0`.

---

## CHECKABLE GATES (true/false)

```json
{
  "single_writer": "BLOCK if the main agent authored the checkpoint (must be the writer subagent)",
  "schema_11_fields": "BLOCK if write_checkpoint raised SchemaError (a field missing/empty)",
  "early_schedule": "BLOCK if no checkpoint exists below 75% utilization",
  "incremental": "WARN if a checkpoint replaced rather than updated the prior",
  "promotion_gated": "BLOCK if promote() was bypassed (L2 line without evidence)",
  "history_fallback": "WARN if a missing detail was re-derived instead of retrieved"
}
```

## HOW THIS GETS FAKED

- **Main agent self-notes.** Tell: checkpoint author == main loop. → move extraction to the subagent.
- **One late summary.** Tell: a single write >90% util, no 20/45/70 trail. → that's summarize-and-discard.
- **Ungated promotion.** Tell: MEMORY.md grew with no `_evidence:_` line. → silent write; revert + re-gate.

## OUTPUT CONTRACT

Return: cycles run, checkpoints written (with utilizations), promotions (+ gate verdicts),
history-tool hits, and `lost_decisions` (target 0). A run that contradicts a settled decision failed,
regardless of how much it produced.

## EDGE RULES

- **Don't** use under ~10 turns — history is the working memory; checkpointing is overhead.
- **Minimum viable** (no subagent runtime): main agent writes one 11-field checkpoint.md at ~40% and
  reads it first next session. Loses concurrency + single-writer purity; keeps the schema + early
  extraction. Still beats summarize-and-discard.

## DEAD VERSION

> "Context is long — let me summarize and continue."

One actor, one late one-shot, no schema, no gate, no history. Distant decisions already eroded. The
alive version wrote the blueprint at 20%, updated it at 45%/70%, and rebuilt from it.
