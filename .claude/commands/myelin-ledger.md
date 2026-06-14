# /myelin-ledger — The Myelin Ledger

**The Traversed Path IS the Fast Path.**
Memories that actually change mission outcomes get insulated (faster recall); untraversed siblings get
pruned — insulate-on-use AND prune-on-disuse, correctness-gated so nothing a ProofPacket relied on dies.

RIG OS Memory today has flat retrieval cost — a memory never speeds up no matter how often it earns its
keep. Biology myelinates repeated paths and prunes unused ones, but has no notion of "was this right?".
The blend: usage shapes future speed, and the shaping signal is **mission-outcome effect**, not raw hits.

---

## INVOKE

```
/myelin-ledger $ARGUMENTS
```

Pass: a memory store + a window of mission runs (with retrieval logs). Answers: **which memories has the
fleet traversed enough to deserve insulation — and which untraversed ones are dead weight to prune?**

---

## ORCHESTRATION

### STEP 1 — STAMP RETRIEVALS WITH OUTCOME EFFECT
Every retrieval is logged with `mission_id` + `outcome_effect` (did using this memory change the
mission's result? did the gate pass *because* of it?). Raw hit count is not the signal — outcome effect is.
Gate (checkable): BLOCK if retrievals carry only counts and no mission-outcome linkage.

### STEP 2 — MYELINATE (insulate on outcome-affecting use)
For memories above the outcome-effect threshold: pre-cache a distilled form and drop their retrieval cost
(promote to a faster tier / index). Record the new latency tier.
Gate: a myelinated memory must show a measured latency drop. BLOCK if "myelinated" with no cost change.

### STEP 3 — PRUNE (delete on disuse) — CORRECTNESS-GATED
Candidates: zero outcome-effect over the window. Before pruning EACH: run the **ProofPacket-dependency
safety check** — is this memory cited by any sealed ProofPacket / load-bearing decision?
Gate (HARD BLOCK): prune a ProofPacket-cited memory → forbidden. Pruning requires the safety check to
return "no dependents".

### STEP 4 — WHITE-MATTER MAP
Plot the fast paths: which memories are myelinated, which are cold, which were pruned. This is the
retrieval topology of the fleet's actual knowledge use.

### STEP 5 — PROMOTE MYELINATION AS A 6TH LADDER SIGNAL
Add myelination state to the RIG OS Memory promotion ladder (alongside the existing criteria): a
heavily-myelinated session memory is a strong promote-to-project candidate.

---

## FULL LOOP
```
INIT (load store + run window) -> STAMP -> MYELINATE (over threshold) -> PRUNE (zero-effect, safety-checked)
   -> MAP -> feed myelination into the promotion ladder -> next window
```
Exit-test: every myelinated memory shows a real latency drop AND every prune passed the
ProofPacket-dependency check. Iteration cap: if the same memory oscillates myelinate↔prune across 3
windows, STOP — the outcome-effect signal is noisy; escalate before churning the store.

---

## WORKED EXAMPLE — the persona-memory corpus (Mike's real ghostwriter twin)

Window: 40 content-generation missions over 2 weeks against `~/.rig/persona-memory`.

- **Stamp:** "The median is the enemy. Deviation is the answer." (src `03-contrarian-beliefs.md`)
  retrieved in 31/40 missions, outcome_effect=high (it shaped the post's thesis 27 times — the gate
  passed because of it). A stale "competitor X pricing 2025" note: retrieved 0 times, outcome_effect=0.
- **Myelinate:** the contrarian belief crosses the threshold → distilled + pre-cached to the fast tier;
  retrieval latency drops from a full-corpus scan to a direct hit. Latency measured: ~210ms → ~12ms.
- **Prune:** the stale competitor note is a zero-effect candidate. Safety check: is it cited by any
  ProofPacket? → no dependents → pruned. A second candidate ("01-identity: architect is load-bearing")
  is zero-effect THIS window but **cited by a sealed brand-voice ProofPacket** → HARD BLOCK, kept.
- **Map:** 6 myelinated voice-pillars (the white matter), ~50 cold, 3 pruned, 1 prune-blocked.
- **Ladder:** the contrarian belief's heavy myelination promotes it as a canonical L3 voice axiom.
- Result: `myelinated=6, pruned=3, prune_blocked=1, mean_latency_drop=94%, lost_decisions=0`.

---

## NUMERIC RUBRICS (1-10, anchors at 2/5/8)

### R1 — Outcome-signal quality — BLOCK below 7
- **2:** myelination driven by raw hit count (popular ≠ load-bearing).
- **5:** uses hits + recency but no mission-outcome linkage.
- **8:** every myelinate/prune decision traces to measured mission-outcome effect, not popularity.

### R2 — Prune safety — HARD BLOCK below 8
- **2:** prunes zero-effect memories with no dependency check.
- **5:** checks recent ProofPackets only (misses older citations).
- **8:** every prune passes a full ProofPacket-dependency check; zero ProofPacket-cited memories ever pruned.

---

## HOW THIS GETS FAKED
- **Myelinate by popularity.** Tell: the speed-ups correlate with hit count, not outcome effect → you
  insulated trivia and left load-bearing-but-rare memories cold.
- **Prune without the safety check.** Tell: store shrank but no per-prune dependency verdict logged →
  you may have severed a sealed proof's evidence. This is the catastrophic failure; gate it hard.
- **"Myelinated" with no latency change.** Tell: a memory tagged fast but retrieval cost is identical →
  a label, not insulation.
- **Never pruning.** Tell: store only grows; dead weight accumulates; the map is all cold. Disuse-pruning is half the mechanism.

## RECORD AFTER EVERY RUN (→ project memory)
- `myelinated` (+ mean latency drop) · `pruned` · `prune_blocked` (ProofPacket-protected) ·
  `outcome_linked_pct` (retrievals with outcome stamps) · `lost_decisions` (target 0).

## EDGE RULES
- **Don't** run on a young store (< ~20 missions of history) — not enough outcome signal; you'll prune
  memories that simply haven't been needed yet.
- **Minimum viable:** stamp retrievals with a boolean "affected outcome"; pre-cache the top-N by
  outcome-hits; never auto-prune (just flag zero-effect for human review). Keeps insulate-on-use, defers risky pruning.

## DEAD VERSION
> "Cache the most-retrieved memories; delete the ones we haven't touched in a while."

Popularity, not correctness; deletion with no dependency check. You speed up trivia and one day prune the
memory a sealed ProofPacket stood on. The alive version myelinates what *changes outcomes* and never cuts
load-bearing evidence.

Pairs with [bc-rig-os-memory](../../docs/authored-experience/build-cards/bc-rig-os-memory.md) (the 6th
ladder signal) and [bc-cyclic-memory](../../docs/authored-experience/build-cards/bc-cyclic-memory.md).
