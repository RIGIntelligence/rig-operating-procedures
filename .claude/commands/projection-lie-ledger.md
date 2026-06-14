# /projection-lie-ledger — The Projection-Lie Ledger

**An arc is a Mercator: render = preserve(one true axis) × distort(the rest), declared.**
Force every Vehicle Card / page / narrative to name the axis it knowingly warps — and FAIL it when the preserved axis is not the buyer's actual decision-axis.

---

## INVOKE

```
/projection-lie-ledger $ARGUMENTS
```

Pass: `--card "the arc/page being shipped"` and `--buyer "who decides and on what axis"`.
Optional: `--axis time|effort|cost|risk` (the axis you CLAIM to preserve) and `--surface card|page|deck|email`.
$ARGUMENTS carries the raw arc text or a path to it.

---

## THE PROJECTION → CONFESSION CURVE

Cartography never lies by accident — Mercator *declares* it inflates area to preserve angle. An arc lies the same way but usually hides it: it calls itself "the true story." The four candidate axes a valley/peak arc can preserve are **time, effort, cost, risk** — and you cannot keep all four flat at once. Compressing the timeline (Mercator-on-time) inflates the felt-distance of effort. Flattening cost (equal-area-on-money) bends the risk curve. The card is honest only when it (1) names the one axis it kept true, (2) registers the 2–3 it warped and by how much, and (3) is graded against whether the warp is one *this buyer can afford to be lied to about*. A savvy buyer who decides on the warped axis catches the lie at the table — that is a lost deal, not a stylistic miss.

---

## ORCHESTRATION (run in sequence — each stage gates the next)

### STAGE 1 · PROJECTION HEADER (HDR-PLL)
Every card declares its projection before any narrative is read.

```
SURFACE:          $ARGUMENTS (--surface)
PRESERVED AXIS:   [the ONE axis kept literally true — time | effort | cost | risk]
PROJECTION FAMILY:[Mercator-on-<axis> = preserves <axis>, inflates the rest |
                   Equal-area-on-<axis> = preserves magnitude of <axis>, bends shape]
TRUE CLAIM:       [the single sentence on the preserved axis that is literally, checkably true]
```

**Gate (BLOCK):** PRESERVED AXIS is blank, names two axes, or TRUE CLAIM contains no checkable fact (a number, date, or named event). A map with no declared projection is propaganda.

---

### STAGE 2 · DISTORTION REGISTER (REG-PLL)
List the 2–3 axes you warped, the direction, and the magnitude. No magnitude = no register.

For each warped axis:
- **Axis**: time | effort | cost | risk (≠ preserved axis)
- **Direction**: compressed | inflated | flattened | hidden
- **Magnitude**: how far from literal truth (e.g. "shows 3 steps; real path = 11 steps" / "implies 2 weeks; median = 9 weeks")
- **Why warped**: the rhetorical reason this axis was bent (one sentence)

**Gate (BLOCK):** fewer than 2 warped axes registered, OR any axis missing a Magnitude. An arc that warps nothing is a spreadsheet; an arc that warps "a little" is hiding the number.

---

### STAGE 3 · BUYER-PROJECTION MATCH (MATCH-PLL) — THE HARD GATE
Name the buyer's real decision-axis, then compare it to PRESERVED AXIS.

```
BUYER:            $ARGUMENTS (--buyer)
DECISION-AXIS:    [the axis THIS buyer actually decides on — proven, not assumed]
EVIDENCE:         [why that's their axis — a quote, a stated constraint, a known KPI]
PRESERVED AXIS:   [copied from STAGE 1]
MATCH:            EQUAL → continue | NOT-EQUAL → FAIL THE CARD
```

**Gate (BLOCK):** `DECISION-AXIS ≠ PRESERVED AXIS`. You preserved the wrong truth. The card is mathematically off-genre for this buyer — rebuild the projection, do not ship a re-skin. Also BLOCK if EVIDENCE is an assumption ("they probably care about…") with no quote/constraint/KPI.

---

### STAGE 4 · INSET-MAP RULE (INSET-PLL)
For any load-bearing distortion a savvy buyer will catch, force a visible callout — the inset map that shows the true scale.

For each warped axis a sophisticated buyer would interrogate:
- **Distortion**: which register line
- **Will-catch test**: would this specific buyer notice? (yes/no + why)
- **Inset callout**: the one honest line placed on the surface that pre-empts the catch (e.g. footnote, "typical timeline" caption, risk disclosure)

**Gate (WARN):** any `Will-catch test = yes` without a paired Inset callout. A lie you know the reader will catch, left uncalled-out, is the one that loses the deal.

---

### STAGE 5 · HASH-BIND (SEAL-PLL)
Bind the header + register into the ProofPacket so the declared projection is non-repudiable.

```
ARTIFACT HASH:    [sha256 of the shipped card]
LEDGER HASH:      [sha256 of STAGE 1 header + STAGE 2 register]
PROOFPACKET LINE: projection_declared=<axis> | warped=<axes> | buyer_match=PASS | ledger=<hash[:12]>
```

**Gate (BLOCK):** PROOFPACKET LINE absent on any high-stakes surface (deck, email-to-prospect, signed proposal). An undeclared projection that ships is repudiable — and repudiable is how "we never claimed that" becomes a lie you can't walk back.

---

## FULL LOOP (state machine)

```
INIT ─▶ STAGE 1 (header) ─▶ STAGE 2 (register) ─▶ STAGE 3 (buyer-match)
  │                                                     │
  │                                          NOT-EQUAL ─┤
  │                                                     ▼
  │                                            REVISE PROJECTION
  │                                       (change preserved axis, re-render)
  │                                                     │
  └──────────────◀──────────────────────────────◀──────┘
        ▼ (EQUAL)
  STAGE 4 (inset) ─▶ STAGE 5 (seal) ─▶ EXIT-TEST
        ▲                                   │
        │  WARN unresolved ────────────────┤
        └───────────────◀──────────────────┘
        EXIT-TEST: all BLOCK gates PASS AND zero unresolved WARN ─▶ DONE (SHIP)
```

**Exit-test:** every STAGE 1–5 BLOCK gate PASS and no STAGE 4 WARN left open.
**Iteration cap:** 3 projection rebuilds. If STAGE 3 still NOT-EQUAL after 3, **escalate to human** — the arc and the buyer disagree on what matters; that is a positioning decision, not a copy fix.

---

## WORKED EXAMPLE (zero placeholders)

**Invoked as:**
```
/projection-lie-ledger --card "Alex Recruiting Vehicle Card: Jacob's journey from unranked sophomore to D1 OL/DL offer" --buyer "Power-4 OL recruiting coordinator" --axis effort --surface card
```

**STAGE 1 · PROJECTION HEADER**
```
SURFACE:           Alex Recruiting Vehicle Card — Jacob Rodgers, OL/DL
PRESERVED AXIS:    effort
PROJECTION FAMILY: Mercator-on-effort — preserves the literal work volume, inflates felt-time-compression
TRUE CLAIM:        Jacob logged 412 verified training sessions across 19 months (HUDL + facility scans), reps countable, not "worked hard."
```

**STAGE 2 · DISTORTION REGISTER**
```
- Axis: time      | Direction: compressed | Magnitude: card shows 4 milestone beats; real arc = 19 months, 412 sessions | Why: a 4-beat arc reads in 30s; a coordinator won't watch a 19-month chronology.
- Axis: risk      | Direction: hidden     | Magnitude: card omits the Grade-2 ankle sprain (8 weeks lost in mo. 11) | Why: a clean rise reads stronger than a setback-and-recovery on first glance.
- Axis: cost      | Direction: flattened  | Magnitude: $14K in camps/travel shown as "invested in development," no figure | Why: dollars aren't the coach's concern; flattening keeps focus on the player.
```

**STAGE 3 · BUYER-PROJECTION MATCH** — THE HARD GATE
```
BUYER:         Power-4 OL recruiting coordinator
DECISION-AXIS: effort — coordinators bet on trajectory-of-work (coachable, relentless rep volume), not raw timeline
EVIDENCE:      Coordinator's own line on the eval call: "I don't care how fast — I care if he'll out-work the kid next to him in January." (call note, 2026-05-30)
PRESERVED AXIS:effort
MATCH:         EQUAL → continue
```
*(Counter-case caught: an earlier draft preserved TIME — "fastest-rising 2027 lineman in OK." That is Mercator-on-time. The coordinator decides on effort. NOT-EQUAL → the card would have failed; rebuilt to preserve effort, the rep-volume claim.)*

**STAGE 4 · INSET-MAP RULE**
```
- Distortion: risk hidden (ankle sprain)
  Will-catch test: YES — coordinators pull full HUDL game logs; the 8-week gap is visible in the data.
  Inset callout: caption under the trajectory line — "Mo. 11: 8 wks rehab (Grade-2 ankle) — returned at higher bench + faster 10-yd split. Setback logged, not hidden."
- Distortion: time compressed (4 beats vs 19 mo)
  Will-catch test: NO — a 4-beat summary is genre-expected on a recruiting card; no buyer reads it as the literal timeline.
  Inset callout: not required.
```

**STAGE 5 · HASH-BIND**
```
ARTIFACT HASH:    sha256(card)  = 9f2a…e71c
LEDGER HASH:      sha256(hdr+reg)= 4b8d…02af
PROOFPACKET LINE: projection_declared=effort | warped=time,risk,cost | buyer_match=PASS | ledger=4b8d02af1c9e
```

**GATES** — G1 PASS (preserved axis named, single, true claim is a count) · G2 PASS (3 warped axes, each with magnitude) · G3 PASS (decision-axis EQUAL preserved-axis, evidence = dated quote) · G4 PASS (the one will-catch distortion has an inset callout) · G5 PASS (ProofPacket line present, surface is buyer-facing).
**VERDICT:** `SHIP`

---

## NUMERIC RUBRICS (1-10, anchored)

**R1 · Truth of the preserved claim** — is the PRESERVED-AXIS claim literally checkable?
- 2 = "worked incredibly hard" (no fact). 5 = "lots of reps over a year" (vague count). 8 = "412 verified sessions, 19 months, HUDL-logged."
- **BLOCK < 6.**

**R2 · Distortion honesty** — does the register name magnitude, not just direction?
- 2 = "we simplified the timeline." 5 = "compressed time, no number." 8 = "4 beats shown; real = 19 months / 412 sessions."
- **BLOCK < 6.**

**R3 · Buyer-axis evidence** — is DECISION-AXIS proven, not assumed?
- 2 = "they probably care about speed." 5 = "industry norm is X." 8 = a dated quote / written constraint / named KPI from THIS buyer.
- **BLOCK < 7** (this is the gate the whole procedure exists for).

**R4 · Inset coverage** — are will-catch distortions called out on-surface?
- 2 = known catchable lie, no callout. 5 = callout buried where the buyer won't see it. 8 = callout placed exactly where the buyer interrogates.
- **WARN < 6, BLOCK < 4.**

---

## HOW THIS GETS FAKED (and the tell)

1. **Declares the easy axis, not the warped one.** Card "preserves cost" because cost is the axis it didn't touch, dodging the real distortion.
   *Tell:* PRESERVED AXIS = the axis with the least narrative weight; the dramatic beats all live on an axis absent from the register. A real header preserves the axis the story leans on.
2. **Buyer-axis reverse-engineered to match.** Agent picks DECISION-AXIS to equal whatever the card already preserved, so STAGE 3 always PASSes.
   *Tell:* EVIDENCE is generic ("coordinators value effort") with no quote, date, or constraint. R3 < 7 voids it. A genuine match cites the buyer's own words.
3. **Magnitude as adjective.** Register reads "slightly compressed," "minor simplification" — direction with no number.
   *Tell:* no integer or ratio in any Magnitude field. Grep STAGE 2 for a digit; "slightly" is the hiding word.
4. **Inset theater.** A callout exists but is placed where the buyer never looks (footer fine-print), so the lie still lands.
   *Tell:* Will-catch test = YES but the Inset callout location is non-load-bearing. The confession has to sit where the catch happens, not in a footnote.

---

## RECORD AFTER EVERY RUN (telemetry → project memory / learning log)

Append one line per run to the project learning log:
- `preserved_axis` — time | effort | cost | risk
- `warped_axes` — the registered set + magnitudes
- `buyer_match` — PASS | FAIL (and the buyer's proven decision-axis)
- `rebuilds` — count of projection rebuilds before EXIT (0–3; 3 = escalated)
- `insets_forced` — number of will-catch distortions that required a callout
- `ledger_hash` — first 12 chars, for ProofPacket cross-reference

---

## EDGE RULES

**When NOT to use it:** internal-only diagnostics, raw data tables, or any artifact with no narrative arc and no buyer — there is no projection to declare when nothing is being persuaded. Also skip for a fully literal artifact (a verbatim transcript): a map with no distortion needs no register.

**Minimum-viable variant (one-surface, no ProofPacket):**
1. Name the ONE axis you kept true (time/effort/cost/risk).
2. Name the buyer's decision-axis in their words. If they differ — STOP, the card is off-genre.
3. List the 2–3 axes you warped, each with a number.
4. For the worst warp the buyer will catch, write one honest callout line on the surface.

---

## DEAD VERSION (reject this before it ships)

> "Jacob's inspiring journey: from overlooked sophomore to coveted D1 prospect. A story of grit, growth, and relentless drive."

Named the **"true story."** Declared no projection. Preserved no checkable axis. Warped time, risk, and cost silently — and a coordinator pulling the HUDL log catches the hidden 8-week gap with no callout, reading the whole card as spin.
The dead version is a Mercator that swears it's the globe. The alive version hands the buyer the legend before they find the lie themselves.
