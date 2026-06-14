# /phase-retrieval — Phase Retrieval Protocol

**The Inverse Problem IS the Customer Research.**
You can measure what customers *do* (intensities — observable). You cannot directly measure the belief structure organizing those choices (phases — hidden). Recover the missing phases with constraints, or you have a diffraction pattern and no crystal.

---

## INVOKE

```
/phase-retrieval $ARGUMENTS
```

Pass: the market/segment whose belief structure you're trying to recover, plus the behavioral signal you already have, e.g.
`/phase-retrieval "IdeaWake enterprise buyers — pilots engage hard then stall in procurement; recover why"`.
Use this when behavioral data is rich but decisions still feel unpredictable — that gap is unrecovered phase information.

---

## THE DIFFRACTION → STRUCTURE CURVE

```
INTENSITIES MEASURED  → the behavior you can already observe (clicks, demos, churn, deal velocity)
PHASE PROBLEM NAMED   → what about the belief structure is NOT in that behavior, yet required to explain it
CONSTRAINTS DECLARED  → the psychological laws that make the inverse problem solvable
RETRIEVAL EXPERIMENT  → how you measure the unmeasurable indirectly (the phase-retrieval move)
STRUCTURE SOLVED      → the recovered belief model, scored by how much it explains
R-FACTOR CHECK        → does the recovered structure predict behavior it wasn't fit on? (out-of-sample)
```

The trap, invisible from inside: a structure that *fits* the behavior you already had is not solved — it's overfit. Only out-of-sample prediction proves you recovered real phases instead of inventing them.

---

## ORCHESTRATION (run in sequence — each stage gates the next)

### STAGE 1 · INTENSITY MAP (INTENSITY-PR)
Inventory only what is genuinely *measured* from behavior. No inferred motives yet.

```
SEGMENT:              $ARGUMENTS
OBSERVED BEHAVIORS:   [the measurable signals you actually have — list 3+, each with a source]
WHAT THEY DO NOT SAY: [the behaviors notable by absence — what they could do but don't]
MEASUREMENT SOURCE:   [for each behavior: analytics / CRM / call notes / pilot logs — cite it]
```

**Gate (BLOCK):** any OBSERVED BEHAVIOR has no MEASUREMENT SOURCE → BLOCK. An "intensity" you didn't measure is a phase you're smuggling in as data. Name the source or drop the row.

---

### STAGE 2 · PHASE PROBLEM (PHASE-PR)
Name the structural information that is systematically *unrecoverable* from the behavior alone.

```
THE PHASE PROBLEM:    [the belief-structure fact required to explain the behavior, absent from it]
WHY UNMEASURABLE:     [why behavior alone cannot reveal it — what destroys the phase information]
UNDERDETERMINATION:   [how many different belief structures produce the SAME observed behavior? name 2+]
RECOVERY VALUE:       [0-10 — see NUMERIC RUBRICS — how much would solving this change decisions]
```

**Gate (BLOCK):** UNDERDETERMINATION names fewer than 2 distinct belief structures fitting the same data → BLOCK. If only one explanation fits the behavior, there is no phase problem — you already have the structure. The whole protocol exists because many beliefs alias to one behavior.

---

### STAGE 3 · CONSTRAINT DECLARATION (CONSTRAINT-PR)
Crystallography solves the inverse problem with known physical laws. You solve it with known psychological laws. No constraint, no solution — the math is genuinely unsolvable without them.

```
CONSTRAINTS APPLIED:  [the belief-formation laws that narrow the candidate structures — name from the table]
WHY EACH HOLDS HERE:  [for each: argue it actually applies to THIS buyer, not in general]
RULED OUT:            [which of the STAGE 2 candidate structures does each constraint eliminate?]
```

**Constraint table (a solve requires AT LEAST TWO firing):**
| Constraint | Psychological law that narrows the candidates |
|------------|----------------------------------------------|
| C-LossWeight | Losses loom ~2x gains; a stall often encodes a feared loss, not absent desire |
| C-Identity | Buyers protect role/status; choices that threaten how they're seen get silently vetoed |
| C-SocialProof | Belief forms by reference class; "who like me already did this" gates commitment |
| C-Authority | The real decider is often not the user; the visible champion may hold no phase |
| C-Coherence | People rationalize post-hoc; stated reasons trail the actual belief structure |
| C-Effort | Perceived switching/integration cost is weighed even when never spoken aloud |

**Gate (BLOCK):** fewer than 2 constraints fired, OR a constraint is asserted without WHY EACH HOLDS HERE → BLOCK. One constraint underconstrains the solve; an unjustified constraint is a guess wearing a law's coat.

---

### STAGE 4 · RETRIEVAL EXPERIMENT (RETRIEVAL-PR)
Design the move that measures the unmeasurable *indirectly* — the actual phase-retrieval step. It must produce a signal the buyer cannot fake for politeness.

```
EXPERIMENT:           [the concrete probe — interview script / pricing test / fork / mock-deny]
WHAT IT REVEALS:      [which hidden phase the response exposes — tie to the STAGE 2 phase problem]
INDIRECTION CHECK:    [why this can't be obtained by just asking "why didn't you buy?"]
FALSIFIABLE OUTCOME:  [what result would prove the recovered structure WRONG]
```

**Gate (BLOCK):** the EXPERIMENT is "ask them directly why" with no indirection → BLOCK. Direct self-report is exactly the data that destroyed the phase information (C-Coherence). A retrieval experiment recovers what direct questioning cannot.

---

### STAGE 5 · STRUCTURE SOLUTION (STRUCTURE-PR)
State the recovered belief model and how much of the observed behavior it explains.

```
RECOVERED STRUCTURE:  [the belief model now solved — the "why" behind the intensities]
EXPLAINS:             [which STAGE 1 behaviors this structure accounts for — map them]
RESIDUAL:             [behaviors still unexplained — the part the model does NOT cover]
SOLUTION QUALITY:     [0-10 — see NUMERIC RUBRICS — fraction of behavior coherently explained]
```

**Gate (BLOCK):** RESIDUAL is "none" / blank while SOLUTION QUALITY = 10 → BLOCK. A model that claims to explain 100% of messy human behavior is overfit, not solved. Real solutions leave a named residual.

---

### STAGE 6 · R-FACTOR CHECK + LOCK (RFACTOR-PR)
Crystallographers report an R-factor: agreement between the solved structure and *held-out* data. Predict a behavior you did NOT fit on, then check it. No out-of-sample test = not solved.

```
OUT-OF-SAMPLE PREDICTION: [a specific, dated, falsifiable behavior the structure forecasts]
HELD-OUT?:                [confirm this behavior was NOT used to build the structure — yes/no]
R-FACTOR VERDICT:         [SOLVED (prediction will be checked) | TENTATIVE | UNSOLVED — refit]
WHO ACTS ON IT:           [if SOLVED + it changes GTM/product, name who owns the change]
```

**Gate (BLOCK):** R-FACTOR VERDICT=SOLVED with no OUT-OF-SAMPLE PREDICTION, or HELD-OUT?=no → BLOCK. Fitting the data you already had is curve-drawing; recovering phases means predicting data you didn't have.

---

## FULL LOOP (state machine)

```
INIT ─▶ STAGE 1 intensities ─▶ STAGE 2 phase problem ─▶ STAGE 3 constraints ─▶ STAGE 4 retrieval design
        │
        ▼
   STAGE 2 UNDERDETERMINATION ≥ 2 ? ──no──▶ EXIT: "no phase problem — structure already known"
        │yes
        ▼
   STAGE 5 solve ─▶ STAGE 6 R-factor check
        │
        ▼
   EXIT-TEST: every BLOCK gate PASS AND R-FACTOR VERDICT ∈ {SOLVED, TENTATIVE-with-next-probe}?
        ├─ yes ─▶ DONE: write telemetry, ship recovered structure + the prediction to be scored
        └─ no  ─▶ REVISE the failing stage (iteration += 1)

ITERATION CAP: 3. On the 3rd pass still UNSOLVED ─▶ ESCALATE: declare the phase problem open,
               name the single next retrieval experiment, hand to human. Do NOT ship a guessed structure as solved.
```

---

## WORKED EXAMPLE (zero placeholders)

**Invoked as:**
```
/phase-retrieval "IdeaWake enterprise buyers — health-system pilots engage hard in demos then stall in procurement; recover why"
```

**STAGE 1 · INTENSITY MAP**
```
SEGMENT:            IdeaWake enterprise buyers (health-system innovation leads — AbbVie/Kroger/US Bank tier)
OBSERVED BEHAVIORS: (1) champion runs 3+ internal demos, high engagement — source: pilot session logs.
                    (2) deal velocity collapses at procurement/security review — source: CRM stage timestamps.
                    (3) champion stops replying ~week 6 of procurement, no formal "no" — source: email thread gap.
WHAT THEY DO NOT SAY: never ask for a discount; never dispute the product value; never name a competitor.
MEASUREMENT SOURCE: pilot logs (1), Salesforce stage-age report (2), inbox/thread analysis (3).
```

**STAGE 2 · PHASE PROBLEM** *(agent-compass)*
```
THE PHASE PROBLEM:  The champion personally believes — but cannot recover the BELIEF of the people whose
                    sign-off they need (security, compliance, the VP who owns the budget line). The decisive
                    belief structure lives in people we never put in the room.
WHY UNMEASURABLE:   All our behavioral data comes from the champion. The non-champions emit no signal to us
                    at all — their veto is silent and arrives only as the champion's vanishing.
UNDERDETERMINATION: Same behavior (engage → stall → ghost) is produced by ≥2 different structures:
                    (A) champion lost internal authority/political capital to push it;
                    (B) a hidden gatekeeper fears a HIPAA/career loss if a half-proven tool touches PHI.
                    Both look identical from our side.
RECOVERY VALUE:     9 — it's the difference between "discount harder" and "give the champion an internal risk-defense kit."
```

**STAGE 3 · CONSTRAINT DECLARATION**
```
CONSTRAINTS APPLIED: C-Authority + C-LossWeight + C-Identity.
WHY EACH HOLDS HERE: C-Authority — in health systems the user/champion rarely holds budget or security sign-off,
                     so the real phase lives off-screen. C-LossWeight — for a compliance officer, a HIPAA misstep
                     is a career-ending loss; "innovation upside" is someone else's gain, so the asymmetry vetoes.
                     C-Identity — the champion will not relay "I lost the political fight," so they ghost instead.
RULED OUT:           C-Authority + C-LossWeight together favor structure (B) — a risk-averse gatekeeper veto —
                     over structure (A) pure politics; C-Identity explains the ghosting either way.
```

**STAGE 4 · RETRIEVAL EXPERIMENT** *(agent-compass)*
```
EXPERIMENT:         Mock-deny + risk-fork. Offer the champion a ready-made "security/compliance objection-handling
                    one-pager" and watch which objection they grab first; AND request a 20-min call with their
                    security reviewer "to pre-clear the BAA" — track whether they CAN produce that person.
WHAT IT REVEALS:    Which one-pager they reach for exposes the feared loss (structure B's content). Whether they can
                    surface the security reviewer at all tests structure A vs B (authority present-but-vetoing vs absent).
INDIRECTION CHECK:  Asking "why did procurement stall?" yields a polite "still working internally" (C-Coherence kills it).
                    The fork measures behavior under a real ask, not a rationalization.
FALSIFIABLE OUTCOME: If champions readily produce the security reviewer AND the reviewer's objection is trivial,
                     structure B is WRONG and we refit toward (A) political capital.
```

**STAGE 5 · STRUCTURE SOLUTION**
```
RECOVERED STRUCTURE: The deciding belief isn't the champion's enthusiasm — it's an off-screen compliance gatekeeper
                     weighing a personal, asymmetric HIPAA/career loss against an upside that accrues to someone else.
                     The champion, unable to win that fight and unwilling to admit it, ghosts.
EXPLAINS:            (1) high demo engagement (champion genuinely sold) + (2) stall AT security review +
                     (3) silent ghost rather than a "no" (C-Identity: can't admit the internal loss).
RESIDUAL:            ~20% — some stalls are pure budget-cycle timing, unrelated to the gatekeeper veto.
SOLUTION QUALITY:    8 — explains the dominant pattern; budget-timing residual is named, not papered over.
```

**STAGE 6 · R-FACTOR CHECK + LOCK** *(verifier: agent-forge — distinct from compass)*
```
OUT-OF-SAMPLE PREDICTION: Pilots where we equip the champion with a compliance objection-kit AND get the security
                          reviewer into a call by week 3 will clear procurement ≥30% more often, measured by
                          2026-09-15 on the next 8 health pilots — none of which were used to build this structure.
HELD-OUT?:                yes — structure built only on the 5 stalled pilots; the prediction is on 8 future ones.
R-FACTOR VERDICT:         SOLVED (prediction is dated + falsifiable + on held-out deals).
WHO ACTS ON IT:           Mike → reframe IdeaWake GTM from "champion enablement" to "gatekeeper-veto disarming";
                          Coby owns the procurement-acceleration play.
```

**GATES** — S1 PASS (every behavior sourced) · S2 PASS (2 candidate structures named, RecoveryValue 9) · S3 PASS (3 constraints, each justified) · S4 PASS (indirection — mock-deny/fork, not "ask why") · S5 PASS (residual ~20% named, quality 8) · S6 PASS (dated held-out prediction, R-factor SOLVED).
**VERDICT:** `SHIP — recovered structure: off-screen gatekeeper veto; prediction to be scored 2026-09-15`

---

## NUMERIC RUBRICS (1-10, anchored)

**RECOVERY VALUE** — how much would solving this phase problem change real decisions?
- **2** = mildly interesting; the recovered "why" wouldn't change the play we'd run anyway.
- **5** = would re-prioritize tactics within the current strategy.
- **8** = flips the strategy itself (e.g. "discount" → "disarm a hidden veto").
- **BLOCK threshold:** RECOVERY VALUE ≤ 2 → don't run the full protocol; the phase isn't worth retrieving (see EDGE RULES).

**SOLUTION QUALITY** — how much of the observed behavior does the recovered structure coherently explain?
- **2** = post-hoc story that fits one behavior and ignores the rest.
- **5** = explains the main pattern but several intensities stay unaccounted for.
- **8** = explains the dominant pattern AND names an honest residual; one constraint does the load-bearing work.
- **BLOCK threshold:** SOLUTION QUALITY ≥ 9 with RESIDUAL "none" → overfit, BLOCK; real solves leave residual.

---

## HOW THIS GETS FAKED (and the tell)

1. **Phase problem with one explanation.** STAGE 2 names a "hidden belief" but only one structure fits — so it was never hidden.
   *Tell:* UNDERDETERMINATION lists a single candidate (or two that are restatements of each other). No aliasing = no inverse problem = you described, didn't recover.
2. **Constraint-free solve.** A confident belief model with STAGE 3 left thin or skipped.
   *Tell:* RECOVERED STRUCTURE is asserted but no row from the constraint table is named, or constraints are listed without WHY EACH HOLDS HERE. That's intuition relabeled as crystallography.
3. **Direct-question retrieval.** STAGE 4 "experiment" is a survey/interview asking buyers to explain themselves.
   *Tell:* the EXPERIMENT contains "ask why" / "survey" with no indirection; INDIRECTION CHECK is blank or hand-waved. Self-report is the data that destroyed the phase — it cannot recover it.
4. **In-sample victory lap.** STAGE 6 "validates" the structure against the same deals it was built from.
   *Tell:* HELD-OUT?=no, or OUT-OF-SAMPLE PREDICTION restates a behavior already in STAGE 1. Fitting your training set is not an R-factor.

---

## RECORD AFTER EVERY RUN (telemetry → project memory / learning log)

Append one line to the phase-retrieval log (`.claude/docs/phase-retrieval-log.md`):
- `date` — run date (YYYY-MM-DD)
- `segment` — the market/segment probed
- `phase_problem` — the unmeasurable structure named (short)
- `recovery_value` / `solution_quality` — the two numerics
- `experiment` — the retrieval move designed
- `prediction` — the dated out-of-sample forecast + its scoring date (so a future run checks the R-factor)

---

## EDGE RULES

**Do NOT use when:** behavior already maps cleanly to one motive (no underdetermination — there's nothing hidden to recover); or when you have zero behavioral intensities at all (no diffraction pattern — that's discovery research, not phase retrieval); or RECOVERY VALUE ≤ 2 (the hidden phase wouldn't change a decision).

**Minimum-viable variant (when speed matters):**
```
1. List the observed behavior (sourced) + name 2 different beliefs that produce the SAME behavior.
2. Fire 2 constraints from the table that rule one of them out — justify each in a line.
3. Design ONE indirect probe (not "ask why") + ONE dated, held-out prediction the recovered belief makes.
```

---

## DEAD VERSION (reject this before it ships)

> "Our IdeaWake buyers love the demo but stall in procurement. They're probably just slow enterprise buyers / want a discount. We'll follow up more aggressively."

It treated the behavior as the structure. It never asked *which different belief systems all produce 'stall in procurement,'* applied no constraint to tell them apart, and ran no probe to recover the one that's hidden — the off-screen gatekeeper's asymmetric loss. The dead version feels like a reasonable read of the funnel. It is actually a diffraction pattern mistaken for a crystal: confident about intensities, blind to phases, and about to "follow up harder" on the wrong belief entirely.
