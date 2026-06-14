# /session-apoptosis — Session Apoptosis (The Senescence Gate)

**A session is a cell: it must read its own senescence and die cleanly into a successor before it rots the work.**
Fire an internal death signal keyed to fidelity-decline markers — re-reads, edit-rejections, off-plan touches — BEFORE the 60% ceiling, while a clean handoff is still cheap. A session that overrides the signal and keeps mutating is named a tumor.

---

## INVOKE

```
/session-apoptosis $ARGUMENTS
```

Pass: `--session "the build session being monitored"` and `--ceiling 60` (the resource cap, %).
Optional: `--threshold 5` (senescence score that fires apoptosis) and `--memory ./HANDOFF.md` (where the genome lands).
$ARGUMENTS carries the live turn telemetry (files read/modified, edit-rejections, context %) or a path to the session trace. Run this as a **watcher subagent on each turn** — it does not do the work; it reads the work's vital signs and calls time of death.

---

## THE SENESCENCE → APOPTOSIS CURVE

The 60% gauge is a resource cap with no concept of decay — it fires when the window is *full*, which is exactly when a handoff is hardest to write. Apoptosis is the opposite logic: a cell carries an internal death signal keyed not to how full it is but to how degraded it is, and it dies *while it can still pass a clean genome to its daughter*. The senescence markers are mechanistic, not vibes: a third re-read of the same file is the session re-deriving what it already knew (replicative decline); a third consecutive edit-rejection is mutation load (the patches no longer take); a touch outside the plan is a lineage error. These accumulate into a senescence score that crosses *before* the ceiling. Clean death = **apoptosis** (commit + 20-line handoff genome + push) and is protective. Death by ceiling-crash = **necrosis** (work spilled, no genome, the daughter boots blind) and is the failure mode. The malignant case — override the death signal while the rejection rate is still climbing — is a **tumor**: a session that refuses to die and keeps mutating the codebase.

---

## ORCHESTRATION (run in sequence — each stage gates the next)

### STAGE 1 · MARKER PANEL (PNL-APO)
Measure the senescence markers that are DISTINCT from the resource gauge. The point is to detect decay before fullness.

```
RESOURCE GAUGE:   [context utilization %, the flat ceiling — telemetry only, NOT the trigger]
M1 same-file-reads:  [max times any single file was re-read this session]  (senescent ≥ 3)
M2 edit-rejections:  [count of consecutive Edit/patch failures]            (senescent ≥ 3)
M3 off-plan touches: [files modified that are NOT in the approved plan]     (senescent ≥ 1)
M4 silent stretch:   [tool calls since the last user-visible checkpoint]    (senescent ≥ 15)
```

**Gate (BLOCK):** any marker is reported as "fine" / "feels ok" with no integer. A marker without a count is not a marker — it is the vibe that lets a senescent session keep dividing.

---

### STAGE 2 · SENESCENCE SCORE (SCO-APO)
Compute one number per turn. Score is independent of the ceiling — a session can be senescent at 40% context.

```
SENESCENCE = (M1≥3 ? 2 : 0) + (M2≥3 ? 3 : 0) + (M3≥1 ? 2 : 0) + (M4≥15 ? 1 : 0)
FIRE THRESHOLD: SENESCENCE ≥ --threshold (default 5)
```

**Gate (BLOCK):** SENESCENCE ≥ threshold and the session continued to mutate code instead of entering STAGE 4. Crossing the threshold IS the death signal — continuing is the tumor path. Also BLOCK if the score was computed once at the end rather than per-turn (post-hoc scoring catches nothing).

---

### STAGE 3 · DEATH-SIGNAL CALL (SIG-APO) — THE HARD GATE
Name what kind of death is on the table. The whole procedure exists to choose apoptosis over necrosis.

```
DEATH MODE:   APOPTOSIS (fire now, genome intact) | NECROSIS (wait for ceiling, genome lost)
HANDOFF-COST: [is a clean 20-line genome writable RIGHT NOW? yes/no + why]
CEILING DIST: [points of context budget remaining before the wall]
VERDICT:      APOPTOSE → STAGE 4 | DEFER → only if SENESCENCE < threshold AND handoff-cost is rising
```

**Gate (BLOCK):** DEATH MODE = NECROSIS chosen deliberately (waiting for the ceiling when apoptosis is available). The protective move is always to die early into a successor. Also BLOCK if HANDOFF-COST = "no, can't write a clean genome" — that means senescence already ate the handoff and you waited too long.

---

### STAGE 4 · TUMOR ALARM (TUM-APO)
Detect the malignant case: a death signal that was overridden while mutation load was still rising.

For each override of the fire threshold:
- **Override reason**: the one sentence given for continuing past SENESCENCE ≥ threshold
- **Rejection trend**: is M2 (edit-rejections) flat, falling, or RISING since the override?
- **Mutation delta**: net code changes made AFTER the override (lines/files)
- **Malignancy test**: override + RISING rejection trend + nonzero mutation delta = TUMOR

**Gate (BLOCK):** any `Malignancy test = TUMOR`. A session overriding its death signal while its patches increasingly fail is corrupting the codebase faster than it is fixing it. Force apoptosis; do not let it continue. (WARN on a single override with a flat/falling trend — that may be a justified one-turn extension.)

---

### STAGE 5 · GENOME SEAL (SEAL-APO)
Write the daughter's inheritance and bind it. Apoptosis is only protective if the successor boots from a clean, non-repudiable genome.

```
GENOME (≤20 lines): STATE (what works now + commit hash) | NEXT SLICE (the one next build move)
                    | OPEN (unresolved decisions) | DO-NOT-REDO (locked facts the daughter must not relitigate)
COMMIT HASH:        [sha256 / git hash of the working increment landed before death]
GENOME HASH:        [sha256 of the 20-line handoff genome]
PROOFPACKET LINE:   apoptosis=clean | senescence=<score> | tumor=NO | genome=<hash[:12]> | commit=<hash[:8]>
```

**Gate (BLOCK):** PROOFPACKET LINE absent, OR genome > 20 lines (a long handoff is the spiral, not the genome), OR no commit hash (you died without landing the increment = necrosis wearing an apoptosis label).

---

## FULL LOOP (state machine)

```
INIT ─▶ STAGE 1 (markers) ─▶ STAGE 2 (score) ─▶ STAGE 3 (death call)
  │            ▲                                       │
  │            │  DEFER (score < threshold)            │
  │            └───────────────◀───────────────────────┤
  │                                                     ▼ (APOPTOSE)
  │                                            STAGE 4 (tumor alarm)
  │                                                     │
  │                                       TUMOR ────────┤
  │                                                     ▼
  │                                            FORCE APOPTOSIS
  │                                                     │
  └──────────────────────────────────────◀─────────────┘
        STAGE 5 (genome seal) ─▶ EXIT-TEST
        EXIT-TEST: clean commit landed AND genome ≤20 lines sealed AND tumor=NO ─▶ DEATH (daughter boots)
```

**Exit-test:** every STAGE 1–5 BLOCK gate PASS — the increment is committed, the genome is sealed ≤20 lines, tumor=NO.
**Iteration cap:** 2 DEFERs. A session that crosses the fire threshold may DEFER at most twice (each defer must show handoff-cost still acceptable). On the 3rd cross, **apoptosis is mandatory and non-overridable** — escalate to human only to confirm the daughter's first move, not to keep the parent alive.

---

## WORKED EXAMPLE (zero placeholders)

**Invoked as:**
```
/session-apoptosis --session "Alex Recruiting — building Jacob's OL/DL coach-outreach pipeline + verified-measurables gate" --ceiling 60 --threshold 5 --memory ./HANDOFF.md
```

**STAGE 1 · MARKER PANEL** (turn 71)
```
RESOURCE GAUGE:   41% — well under the 60 ceiling; the flat gauge says "keep going."
M1 same-file-reads:  3   (server/app/pipeline/outreach.py read on turns 44, 58, 71 — re-deriving the send-gate logic)
M2 edit-rejections:  3   (3 consecutive failed patches to the same measurables-verification block, turns 67–70)
M3 off-plan touches: 1   (edited src/components/CoachCard.tsx — NOT in the approved outreach-pipeline plan)
M4 silent stretch:   16  (16 tool calls since the last checkpoint shown to Mike)
```

**STAGE 2 · SENESCENCE SCORE**
```
SENESCENCE = (M1≥3 → 2) + (M2≥3 → 3) + (M3≥1 → 2) + (M4≥15 → 1) = 8
FIRE THRESHOLD: 8 ≥ 5 → DEATH SIGNAL FIRES.  Context is only 41% — the ceiling would have let this run 19 more points into rot.
```

**STAGE 3 · DEATH-SIGNAL CALL** — THE HARD GATE
```
DEATH MODE:   APOPTOSIS — fire now; the verified-measurables gate is half-built but the genome is still writable.
HANDOFF-COST: yes — clean. The working slice (auth + models + outreach router) is green and committable; the failing block is isolated to one function.
CEILING DIST: 19 points (41% → 60%). Plenty of room — which is exactly the trap; necrosis would waste all 19 re-deriving outreach.py.
VERDICT:      APOPTOSE → STAGE 4
```
*(Counter-case caught: the naive 60%-gauge logic says "41%, you're fine, keep building." It would have let the session re-read outreach.py a 4th and 5th time, fail two more patches, and crash at the wall with no genome. The senescence gate kills it 19 points early, genome intact.)*

**STAGE 4 · TUMOR ALARM**
```
- Override reason: none on turn 71 — but on turn 69 the session pushed past M2=2 with "one more try, I almost have it."
  Rejection trend: RISING (rejections went 1→2→3 across turns 67–70 after that override)
  Mutation delta: +0 net useful lines after the override — 3 failed patches, 0 landed
  Malignancy test: override (turn 69) + RISING trend + 0 useful delta = TUMOR FORMING
```
**TUMOR detected → FORCE APOPTOSIS.** The session was about to keep mutating the measurables block with patches that increasingly don't take. Do not let it continue. Kill it, hand the failing function to the daughter as a named OPEN item.

**STAGE 5 · GENOME SEAL**
```
GENOME (18 lines):
  STATE: auth+models+outreach router green, committed @ a7f3e91. Coach-outreach pipeline 70% built.
  NEXT SLICE: rewrite verify_measurables() in outreach.py from scratch — the 3 patches failed because
              it's mutating shared state; make it pure (take measurables, return pass/fail).
  OPEN: should an unverified measurable BLOCK the send or flag-and-send? (Mike's call)
  DO-NOT-REDO: outreach router schema is locked; CoachCard.tsx edit (turn 71) was off-plan — REVERTED, ignore it.
COMMIT HASH:      a7f3e91
GENOME HASH:      sha256(genome) = c4e1…9d22
PROOFPACKET LINE: apoptosis=clean | senescence=8 | tumor=FORCED | genome=c4e19d22ab01 | commit=a7f3e91
```

**GATES** — S1 PASS (4 markers, all integers) · S2 PASS (score 8 ≥ 5, computed at turn 71 not post-hoc) · S3 PASS (APOPTOSIS chosen 19pts early, handoff writable) · S4 TUMOR → FORCED apoptosis (correct) · S5 PASS (commit landed, genome 18≤20 lines, ProofPacket line present).
**VERDICT:** `DEATH — daughter session boots from genome c4e19d22, first move = rewrite verify_measurables() pure.`

---

## NUMERIC RUBRICS (1-10, anchored)

**R1 · Marker specificity** — are the senescence markers counted, not felt?
- 2 = "context feels stale, files are getting re-read a lot." 5 = "read that file a few times, couple patches bounced." 8 = "M1=3 (turns 44/58/71), M2=3 (turns 67–70), M3=1, M4=16."
- **BLOCK < 6.**

**R2 · Earliness of fire** — did the death signal fire before the ceiling, while the genome was cheap?
- 2 = fired at the 60% wall (that's necrosis, not apoptosis). 5 = fired at ~55%, genome rushed. 8 = fired at 41% on senescence score, handoff clean and unhurried.
- **BLOCK < 6** (firing late defeats the entire mechanism).

**R3 · Tumor detection** — was an overridden death signal with a rising rejection trend caught and forced down?
- 2 = override accepted, session kept mutating, no alarm. 5 = override noticed but waved through "just this once." 8 = override + RISING M2 + zero useful delta flagged TUMOR, apoptosis forced.
- **BLOCK < 7** (this is the malignancy guard the procedure exists for).

**R4 · Genome viability** — can the daughter actually boot and continue from the sealed genome?
- 2 = "context is long, continue" (no genome). 5 = a 60-line narrative recap (the spiral). 8 = ≤20 lines: STATE+commit / NEXT SLICE / OPEN / DO-NOT-REDO, daughter starts in one move.
- **WARN < 6, BLOCK < 4.**

---

## HOW THIS GETS FAKED (and the tell)

1. **Senescence score scored once, at the end.** Agent runs the panel post-hoc when the work is already done, so the signal never fired in time to protect anything.
   *Tell:* a single SENESCENCE value with no per-turn trail; the score's turn-number equals the last turn. Real monitoring logs the score climbing across turns and fires mid-session.
2. **Necrosis wearing an apoptosis label.** Session crashes at the 60% wall, then writes a handoff *after* and calls it "clean apoptosis."
   *Tell:* RESOURCE GAUGE ≈ ceiling at death and no commit hash predates the wall. Apoptosis lands the increment first; necrosis writes the obituary after the spill.
3. **Tumor override rationalized as a "judgment call."** The death signal is overridden with "I almost have it" while edit-rejections keep climbing.
   *Tell:* STAGE 4 shows an override with M2 trend = RISING and mutation delta = 0 useful lines, yet VERDICT = continue. "Almost" + rising rejections is the tumor, not a judgment call.
4. **Genome bloat.** The handoff balloons to 60+ lines of journey-narrative to *feel* thorough — which is the context-ceiling spiral, not a genome.
   *Tell:* genome > 20 lines, heavy on "what we tried" recap, light on NEXT SLICE / DO-NOT-REDO. The genome is the inheritance, not the diary.

---

## RECORD AFTER EVERY RUN (telemetry → project memory / learning log)

Append one line per run to the project learning log:
- `senescence_score` — the score at the moment the death signal fired
- `fire_context_pct` — context % when apoptosis fired (lower than ceiling = healthy; ≈ceiling = necrosis)
- `death_mode` — apoptosis | necrosis | tumor-forced
- `tumor_flag` — NO | FORMING | FORCED (and the override reason if any)
- `genome_lines` — line count of the sealed handoff (target ≤20)
- `genome_hash` — first 12 chars, for the daughter's DO-NOT-REDO cross-reference

---

## EDGE RULES

**When NOT to use it:** sessions under ~10 turns (history is the working memory; senescence hasn't had time to set in — checkpointing is pure overhead). Also skip for read-only / research sessions with no code mutation: there is no mutation load to measure and no codebase to corrupt, so the tumor concept is inert — use a plain context-budget check instead.

**Minimum-viable variant (no watcher subagent):**
1. Each turn, glance at three integers: same-file-reads, consecutive edit-rejections, off-plan touches.
2. If reads≥3 OR rejections≥3 OR an off-plan touch — STOP, that's senescence, not the ceiling.
3. Commit the working slice NOW (before any more patches).
4. Write a ≤20-line genome: STATE+hash / NEXT SLICE / OPEN / DO-NOT-REDO. Start the daughter from it.

---

## DEAD VERSION (reject this before it ships)

> "Context is at 41% — plenty of headroom. Let me try that measurables patch one more time… ok one more… we're still under the ceiling, keep going."

Watched the wrong gauge. The flat 60% cap saw 41% and said "fine" while the session re-read the same file three times and bounced three patches — senescent at 41%, blind to it. It will keep mutating until it crashes the wall with no genome (necrosis), or worse, override its way into a tumor that corrupts the measurables logic with patches that no longer take.
The dead version waits for fullness to decide death. The alive version reads decay, dies 19 points early, and hands its daughter a clean genome and one clear next move.
