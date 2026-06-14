# /cut-detector — The Cut Detector (Topological Invariant Binding)

**The Deformation-Invariant Seal IS the Proof.**
Tell a harmless refactor from a real regression — a seal that breaks on a CUT, not on a rename.

A byte-hash breaks on everything (rename a variable → red → seal fatigue, everyone stops trusting it).
A pure knot-invariant has no evidence binding. The blend: a hash over the **typed dependency graph**
that survives deformation (rename/reformat/refactor) but breaks the instant a load-bearing edge is cut.

---

## INVOKE

```
/cut-detector $ARGUMENTS
```

Pass: a diff / two tree states (before, after) and the artifact's ProofPacket. Answers one question:
**did this change merely DEFORM the artifact, or CUT a load-bearing edge?**

---

## ORCHESTRATION

### STEP 1 — BUILD THE TYPED DEPENDENCY GRAPH (both states)
Nodes = modules/functions/models/routes; edges = typed relations (imports, calls, FK, route→handler).
Gate (checkable): the graph is built from structure, NOT raw text. BLOCK if the only signal is a byte diff.

### STEP 2 — COMPUTE THE TWO-TIER SEAL
- **byte-hash** — the current ProofPacket hash (breaks on any change).
- **knot-hash** — a canonical hash over the dependency graph's *edge topology*, invariant to node
  renames and ordering. Store BOTH tiers.
Gate: BLOCK if knot-hash is just the byte-hash under another name (it must survive a rename — prove it).

### STEP 3 — CLASSIFY THE CHANGE
- byte-hash changed + **knot-hash held** → **DEFORMATION** (rename/reformat/refactor). Auto-pass.
- **knot-hash changed** → **CUT**. A load-bearing edge was severed/added. Forces re-proof of *exactly*
  the changed edges (not the whole artifact).
Gate (checkable): every CUT names the specific severed/added edges. BLOCK a CUT verdict with no edge list.

### STEP 4 — NON-VACUITY (plant a cut)
Deliberately sever one load-bearing edge in a scratch copy; confirm the knot-hash goes RED. A seal that
won't go red on a real cut is theater.
Gate: BLOCK if the planted cut did not flip the knot-hash.

### STEP 5 — HASH-CHAIN
Append the knot-hash to the artifact's hash chain for non-repudiation (this state's identity is now
provable against future deformations).

---

## FULL LOOP
```
INIT (load both states + packet) -> BUILD graphs -> SEAL (byte+knot) -> CLASSIFY
   -> DEFORMATION? auto-pass + record    |    CUT? -> re-prove severed edges -> non-vacuity -> chain
```
Exit-test: every CUT has its severed edges re-proven AND the planted-cut check went red. Iteration cap:
if the knot-hash can't be made to distinguish a known rename from a known cut after 3 tries, STOP —
the graph abstraction is wrong; escalate.

---

## WORKED EXAMPLE — Alex Recruiting app_studio regen

Mike refactors the generated CRM. Two changes land in one diff:
1. Renamed `server/app/models/offer.py` → `deal.py` and `Offer` → `Deal` everywhere.
2. Removed the `school_id` foreign key from the offer/deal model.

- **Graphs:** before/after typed graphs built. Nodes renamed; one FK edge `deal→school` present-then-absent.
- **Seal:** byte-hash changed (both edits). knot-hash: change #1 is pure node-rename → topology
  identical → **knot-hash holds**. Change #2 removed edge `deal→school` → **knot-hash breaks**.
- **Classify:** the rename = DEFORMATION (auto-pass — no re-proof, no seal fatigue). The FK removal =
  **CUT**, severed edge = `deal.school_id → school.id`. Re-proof forced for exactly that edge: does the
  pipeline page still resolve a deal's school? (No — it now 500s.) Real regression caught.
- **Non-vacuity:** planted a scratch cut (`deal→coach`) → knot-hash went red. Seal is live.
- **Verdict:** 1 deformation auto-passed, 1 cut blocked with the exact edge + re-proof. Byte-hash alone
  would have screamed on both and taught Mike to ignore it.

---

## NUMERIC RUBRICS (1-10, anchors at 2/5/8)

### R1 — Deformation/Cut discrimination — BLOCK below 8
- **2:** byte-hash only; every change reads as a break (seal fatigue).
- **5:** distinguishes some renames but flags trivial reorderings as cuts (false positives).
- **8:** renames/reformats/pure refactors hold the seal; every severed/added load-bearing edge breaks it; zero false positives on a known-safe refactor.

### R2 — Non-vacuity strength — BLOCK below 7
- **2:** no planted cut run.
- **5:** planted a cut but on a non-load-bearing edge.
- **8:** planted cut on a load-bearing edge flips the knot-hash, restored, kept as a regression check.

---

## HOW THIS GETS FAKED
- **Knot-hash == byte-hash.** Tell: a pure rename flips it. Then you've built nothing — it's the old seal.
- **CUT with no edge list.** Tell: "something broke" verdict, no named severed edge → unactionable, likely guessed.
- **Skipped the planted cut.** Tell: non-vacuity step absent → the seal may never go red; it's decoration.
- **Graph from text, not types.** Tell: the "dependency graph" is a regex over imports → misses dynamic edges, false-passes real cuts.

## RECORD AFTER EVERY RUN (→ project memory)
- `deformations_autopassed` · `cuts_caught` (+ severed edges) · `false_positives` (safe refactors flagged — target 0) · `planted_cut_red` (true/false) · `reproof_scope` (edges re-proven / total).

## EDGE RULES
- **Don't** use on greenfield first-builds (no prior seal to deform from) — byte-hash is enough there.
- **Minimum viable:** maintain a hand-listed set of "load-bearing edges" (FKs, route→handler, public API);
  on a diff, check only whether any of those edges changed. Loses auto-rename-tolerance; keeps cut-detection.

## DEAD VERSION
> "The hash changed, so the proof is invalid — re-approve everything."

Breaks on a variable rename. Teaches everyone to rubber-stamp re-approval. The seal that cries wolf is
worse than no seal. The alive version stays silent through the rename and screams on the FK removal.

Pairs with [stare-decisis-packet](stare-decisis-packet.md) (precedent) and the ProofPacket build card.
