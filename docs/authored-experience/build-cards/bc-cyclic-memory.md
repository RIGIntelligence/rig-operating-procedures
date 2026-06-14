# BC-CYCLIC-MEMORY — Cycle/Rebuild Memory Card
## The Persisted Checkpoint IS the Continuity

**The model is stateless. Every bit of continuity past the window comes from what the runtime
wrote down. A 200-step session is not a long context — it is a chain of rebuilt short ones.**

Adapted from Xiaomi **MiMo Code**'s long-horizon memory design (the architecture that drove a
>65% win-rate past 200 steps in a 576-developer double-blind A/B, vs ~50/50 below 200), mapped onto
RIG's write-gated **GBrain L1–L4** lattice. Source: mimo.xiaomi.com/blog/mimo-code-long-horizon +
VentureBeat, 2026-06-10.

---

## PRIME DIRECTIVE

Do not compress harder. **Write and retrieve.** Continuity is an explicit storage-and-retrieval
mechanism that decides what to persist and when to recall it — not a better summarizer. The main
agent never keeps its own notes; an independent single-writer subagent does, on a schedule, into a
layered store, gated by ProofPacket on the way up.

**Render formula:** The Persisted Checkpoint IS the Memory. Not the context window, not the summary —
the structured state file an independent writer laid down while the main agent kept working.

---

## THE TWO FAILURES THIS PREVENTS

1. **The window fills.** Summarize-and-discard reinforces nearby info and erodes distant info (the
   Mamba dilemma: state without look-back). You lose the decision you made 80 turns ago.
2. **Instruction-following decays with length.** Even inside a huge window, constraints get diluted by
   tool-output volume ("lost in the middle").

---

## THE CYCLE — the unit of an unbounded session

```
turns ───▶ [chk 20%] ───▶ [chk 45%] ───▶ [chk 70%] ───▶ REBUILD ─┐  = one CYCLE
  (main agent works continuously; writer subagent fires at each checkpoint)        │
                                                                                   ▼
                                                       new window, seeded from the persisted files
```

- **Checkpoint:** the runtime dispatches an independent **writer subagent** that reads the
  conversation so far and writes a structured state file. The main agent keeps working **concurrently**.
- **Rebuild:** near the true window limit, cut the window, open a new one, reconstruct context from
  the persisted files. From the model's view the conversation never broke.
- **Cycle:** a checkpointed run of turns ending in a rebuild. **No upper bound on cycles** — the
  logical session is a chain of cycles. This is the mechanism that makes 200+ step runs work.

---

## EXTRACT EARLY — 20 / 45 / 70%, never at the ceiling

Intuition says delay extraction until nearly full. It is exactly backwards:

- **Capability degrades under high utilization** — "lost in the middle" means structured-extraction
  reliability drops as the window fills. Never run your most critical compression when compression is
  worst.
- **Extraction needs room to think** — the writer must read history, hold its interpretation, and
  emit structured output in the same window. At 95% there is no room; at 30% there is ample room.

Checkpoints fire at ~**20%, 45%, 70%** of the configured budget. Each is an **incremental update** to
the prior checkpoint, never a one-shot summary. The final rebuild is not a rushed compression — it
just turns the records already accumulated into the new working context.

---

## THE SINGLE-WRITER INVARIANT

- **The main agent does NOT maintain its own memory.** A model debugging a hard issue *and*
  maintaining a structured log does both worse.
- Extraction is moved out of the main loop, triggered by the runtime, performed by an **independent
  writer subagent** that does not share the main agent's attention or token budget.
- **Exactly one actor writes each structured file.** Single-writer is the simplest invariant against
  inconsistent state from concurrent writes.

### The fixed 11-field checkpoint schema
`1 current intent · 2 next action · 3 working constraints · 4 task tree · 5 current work ·
6 involved files · 7 cross-task discoveries · 8 errors and fixes · 9 runtime state ·
10 design decisions · 11 miscellaneous notes`

The schema is fixed so the rebuild knows exactly where to look. A free-form note is not a checkpoint.

---

## THE FOUR LAYERS → RIG GBrain L1–L4 (write-gated)

The writer distills **upward**; History is the fallback **below**. Upper layers: refined, persistent,
small. Lower layers: complete, large, slow.

| MiMo layer | GBrain | Store | Lifecycle | Write-gate |
|------------|--------|-------|-----------|------------|
| `checkpoint.md` (session) | **L1 working** | redis (TTL = run + 24h) | this logical session | none (scratch) |
| `MEMORY.md` (project) | **L2 episodic / L3 semantic** | postgres+qdrant / graph+pgvector | persistent | **ProofPacket / evidence-chain** |
| Global memory | **L4 procedural** | gitea + registry | across all projects | **crystallization + approval** |
| History (SQLite FTS5) | L2 raw trace + `history` tool | postgres | full raw trace | provenance + scope + gate-hash stamped |

**What RIG adds over MiMo:**
- **Write-gates** — no L2/L3/L4 write without ProofPacket / evidence-chain / crystallization. (MiMo's
  layers are ungated; RIG's are not. See [bc-phronema](bc-phronema.md) for the trust arc.)
- **GraphRAG over flat layers:** `RetrievalScore = α·semantic + β·recency + γ·graph_proximity +
  δ·procedural_match` — recall traverses entity relationships, not similarity guesses.
- Adopt MiMo **wholesale**: the single-writer invariant, the 20/45/70 early-extraction schedule, and
  upward-distillation + history-fallback. RIG only adds the gates and the graph.

### Promotion rule
When an observation **stabilizes across multiple session checkpoints**, the writer promotes it
session → project (L1 → L2/L3) — *through the write-gate*. When a detail is missing from structured
memory, use the `history` tool to trace the original record. This is the same ladder as
[bc-rig-os-memory](bc-rig-os-memory.md); this card supplies its *cadence and writer discipline*.

---

## WORKED EXAMPLE — a 210-step RIG build session (Alex Recruiting full-stack)

Mike kicks off `app-arc` to build the Alex Recruiting CRM, then iterates for hours (210 model turns).

- **Cycle 1.** Window budget 200K. **Chk @20% (40K):** writer logs intent ("scaffold app-arc a4 +
  wire offers pipeline"), task tree (auth → models → routers → pipeline UI), involved files
  (`server/app/models/offer.py`, `src/pages/PipelinePage.tsx`), runtime state (a4 build emitted,
  npm installed). **Chk @45%:** errors-and-fixes captures "alembic head mismatch → regenerated
  0002"; design-decisions captures "offers modeled as a funnel, not a flat list" (the C-recruiting
  blend). **Chk @70%:** cross-task discovery "coach email needs a verified-measurables gate before
  send." **Rebuild @ ~90%:** new window seeded from `checkpoint.md` — the model never sees a break.
- **Cycle 2.** The "offers = funnel" decision has now appeared in 3 checkpoints → **promoted L1→L2**
  through the ProofPacket gate (evidence: the 3 checkpoint hashes + the commit that implemented it).
- **Turn 188:** Mike asks "why did we drop the flat offer list again?" — not in L1/L2 structured
  memory verbatim, so the agent hits the `history` tool (FTS5) → returns the turn-52 exchange. No
  re-derivation, no hallucinated reason.

Result: 210 turns, 2 cycles, 1 promotion, 0 lost decisions. The contractor never lost the blueprint.

---

## NUMERIC RUBRICS (score 1–10; anchors at 2/5/8)

### R1 — Checkpoint completeness — BLOCK below 7
- **2:** free-form "notes so far" blob; missing >4 of the 11 fields.
- **5:** all 11 fields present but several are stale or restate the window instead of distilling.
- **8:** all 11 fields current, each is a distilled delta from the prior checkpoint, and a fresh agent
  could resume the session from this file alone.

### R2 — Extraction timing discipline — BLOCK below 6
- **2:** single extraction attempted near the ceiling (>90%).
- **5:** extracts late (one pass ~70–85%), one-shot rather than incremental.
- **8:** incremental checkpoints at ~20/45/70%, each an update to the last; rebuild is assembly, not
  compression.

### R3 — Promotion soundness — BLOCK below 7
- **2:** anything interesting written straight to project/global memory, ungated.
- **5:** promotes on a single sighting; gate invoked but not evidenced.
- **8:** promotes only after stabilizing across ≥2 checkpoints, through the ProofPacket/evidence gate,
  with the supporting checkpoint hashes recorded.

---

## HOW THIS GETS FAKED

- **The main agent keeps its own notes.** Tell: the checkpoint file's author == the main loop. The
  single-writer invariant is violated; quality of both the work and the log drops. Move extraction out.
- **One giant summary at the end.** Tell: a single `checkpoint.md` write near the ceiling, no 20/45/70
  trail. That is summarize-and-discard wearing a checkpoint's name — distant info is already eroded.
- **Free-form checkpoints.** Tell: the 11 fields aren't all present. The rebuild can't find what it
  needs deterministically.
- **Ungated promotion.** Tell: `MEMORY.md`/global grew but no ProofPacket/evidence hash backs the new
  line. That's a silent write — exactly what [bc-phronema](bc-phronema.md) forbids.
- **History as a dumping ground that's never read.** Tell: FTS5 trace exists but the `history` tool is
  never called on a missing detail; the agent re-derives (and drifts) instead of retrieving.

---

## RECORD AFTER EVERY RUN (telemetry → project memory / learning log)

- `cycles` — how many rebuilds the session took.
- `checkpoints_per_cycle` — should trend to ~3 (the 20/45/70 cadence).
- `promotions` — L1→L2 promotions this run + the gate verdict for each.
- `history_tool_hits` — times structured memory missed and FTS5 fallback was used (high = checkpoints
  too lossy; tune the schema).
- `rebuild_continuity_ok` — did the post-rebuild agent resume without re-asking a settled question?
- `lost_decisions` — settled decisions the agent later contradicted (target: 0).

---

## EDGE RULES

- **When NOT to use it:** sessions under ~10 turns — history *is* the working memory; checkpointing is
  pure overhead. Don't checkpoint a one-shot.
- **Degenerate case:** if `history_tool_hits` is high every run, your checkpoints are too lossy — widen
  the 11-field capture before adding more layers.
- **Minimum viable version (no subagent runtime):** at ~40% window, the main agent writes a single
  11-field `checkpoint.md` to disk and, on the next session, reads it first. You lose concurrency and
  the single-writer purity, but you keep the schema + the early-extraction discipline. Better than
  summarize-and-discard.

---

## CHECKABLE GATES (fresh agent evaluates each true/false)

```json
{
  "single_writer": "BLOCK if the checkpoint file's author is the main loop (must be an independent subagent)",
  "schema_11_fields": "BLOCK if any of the 11 fields is absent from a checkpoint",
  "early_schedule": "BLOCK if no checkpoint exists below 75% window utilization",
  "incremental": "WARN if a checkpoint replaces rather than updates the prior one",
  "promotion_gated": "BLOCK if any L2/L3/L4 write lacks a ProofPacket/evidence hash",
  "history_fallback": "WARN if a missing detail was re-derived instead of retrieved via the history tool"
}
```

---

## DEAD VERSION (reject this)

> "Context is getting long — let me summarize what we've done so far and continue."

One actor, one late one-shot summary, no schema, no layers, no gate, no history fallback. Distant
decisions already eroded; the next contradiction is coming. The alive version wrote the blueprint at
20%, updated it at 45% and 70%, and rebuilt from it — the contractor never lost the mansion.

Pairs with [bc-rig-os-memory](bc-rig-os-memory.md) (the layer model) and [bc-phronema](bc-phronema.md)
(the write-gate trust arc). Runtime loop: `/checkpoint-cycle`.
