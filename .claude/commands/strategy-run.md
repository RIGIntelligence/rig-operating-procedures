# /strategy-run — Strategy Studio Full Harness

**The Conviction-to-Commitment Arc IS the Strategy Studio.**
Move the decision-maker from uncertainty → authored arc through doubt → committed, calibrated conviction.

---

## INVOKE

```
/strategy-run $ARGUMENTS
```

Pass: `--decision "what we are deciding"` and optionally `--stakes high|medium|low`

---

## ORCHESTRATION (run in sequence — each stage gates the next)

### STAGE 1 · INTAKE (ESC-STR)
Frame the decision completely before any option generation.

```
DECISION:         $ARGUMENTS
ENTRY STATE:      [what does uncertainty look like right now? name it]
EXIT STATE:       [what does committed conviction look like? name it]
STAKES:           [high = irreversible/costly | medium | low = reversible]
DEADLINE:         [when must this be decided?]
WHO DECIDES:      [name the decision-maker and their authority]
```

Block if entry state or exit state cannot be named. A decision without a named transformation is not a decision — it is a worry.

---

### STAGE 2 · OPTIONS (OPTIONS-STR)
Generate minimum 3 options. Include the "don't act" option. 

For each option:
- **Mechanism**: how does this option work? (one sentence, causal)
- **Expected outcome**: what changes if this succeeds?
- **Key assumptions**: what must be true for this to work?
- **Failure mode**: how does this fail?

**Gate:** < 3 options = BLOCK. Two options is a dilemma pretending to be a decision.

---

### STAGE 3 · FORECAST (FORECAST-STR)
Score each option probabilistically before anyone picks a favorite.

For each option:
- Probability of success: X%
- Confidence in that estimate: X%
- Key uncertainties (top 3)
- Falsification criteria: "I would change my mind if ___"
- Brier score target: record baseline to calibrate later

**Gate:** Forecast missing for any option = BLOCK. Opinion without probability is not a forecast.

---

### STAGE 4 · RED-TEAM — THE MANDATORY VALLEY (REDTEAM-STR)
**This stage cannot be skipped. An unearned peak is off-genre. Conviction without doubt is dead.**

Assign a different agent than the forecaster. Task: produce the strongest possible counter-case against the current preferred option.

```
PREFERRED OPTION:       [which option is currently favored]
STRONGEST COUNTER:      [most damaging argument against it]
DISCONFIRMING EVIDENCE: [what data exists against this option]
STEELMAN ALTERNATIVE:   [best version of the second-choice option]
```

**Gate:** Red-team not authored = BLOCK. This is not optional. The valley is what makes the peak earned.

---

### STAGE 5 · ETHICS (ETHICS-STR)
Flag before commitment, not after.

```
STAKEHOLDER HARM:    [who could be hurt? how? severity?]
REGULATORY RISK:     [any compliance, legal, or regulatory exposure?]
REVERSIBILITY:       [if this is wrong, can we undo it?]
SECOND-ORDER:        [what does success cause downstream?]
```

---

### STAGE 6 · SYNTHESIZE (SYNTH-STR)
Only now, after the valley, commit.

```
COMMITTED BET:          [the option we are choosing and why]
KEY ASSUMPTIONS:        [top 3 things that must be true]
FALSIFICATION CRITERIA: [what would change this decision]
CALIBRATION DATE:       [when do we review and score the forecast?]
SEQUEL HOOK:            [what does this decision make possible next?]
```

---

### STAGE 7 · VERIFY (VERIFY-STR)
Different agent from all prior stages.

Gate JSON — all must pass before output ships:
```json
{
  "options_count": "≥3 | BLOCK if < 3",
  "forecast_per_option": "yes | BLOCK if any missing",
  "redteam_authored": "yes | BLOCK if no — unearned peak",
  "falsification_criteria": "yes | BLOCK if no — no sequel hook",
  "ethics_flagged": "yes | BLOCK if skipped",
  "deviate_score": "≥85 | BLOCK if < 85",
  "anti_generic_force": "≥75 | WARN if below",
  "human_approval_required": "yes if stakes=high or irreversible",
  "proofpacket_signed": "required if high-stakes"
}
```

---

### STAGE 8 · MEMORY UPDATE (EVOLVE-STR)
```
- Decision made + date
- Confidence level + reasoning
- Falsification criteria (search term for future review)
- Calibration review date scheduled
- Brier-score tracking started
```

---

## DONE CONTRACT

Output ships only when ALL of the following are true:
- [ ] Decision-maker and transformation named
- [ ] Entry state and exit state explicit
- [ ] ≥3 options with mechanisms + failure modes
- [ ] Forecast per option with falsification criteria
- [ ] Red-team valley authored (strongest counter-case)
- [ ] Ethics flagged
- [ ] Committed bet with falsification criteria
- [ ] Calibration date set
- [ ] Deviate ≥ 85
- [ ] Human approved if high-stakes or irreversible

---

## CHECKABLE GATES (a fresh agent evaluates each true/false)

Each gate is an observable check with an expected value. A reviewer who never saw the run reads the output and marks PASS/FAIL — no judgment call.

| # | Observable | Expected value | FAIL if |
|---|-----------|----------------|---------|
| G1 | Count of distinct options under STAGE 2 | `≥ 3` | fewer than 3, or "do nothing" option absent |
| G2 | Each option has all four fields (Mechanism, Expected outcome, Key assumptions, Failure mode) | `4/4 per option` | any field blank or "TBD" |
| G3 | Each option has a numeric `Probability of success: N%` | `N is an integer 0–100, present for every option` | any option missing a % |
| G4 | Each forecast has `Falsification criteria` containing a measurable trigger | `1+ per option, with a number or named event` | reads "if it doesn't work" (no measurable trigger) |
| G5 | Red-team author ≠ forecast author | `two distinct agent labels` | same agent name on STAGE 3 and STAGE 4 |
| G6 | STAGE 4 STRONGEST COUNTER targets the *preferred* option | `names the favored option explicitly` | attacks a non-preferred option (straw red-team) |
| G7 | SYNTH has a `CALIBRATION DATE` that is a real future date | `YYYY-MM-DD, after today` | "later", "Q3", or a past date |
| G8 | VERIFY agent ≠ every prior stage agent | `distinct label` | reuses any earlier agent |
| G9 | `deviate_score` present and numeric | `≥ 85` | missing or `< 85` |
| G10 | If `--stakes high`, `human_approval_required: yes` AND ProofPacket line present | `both present` | high-stakes run ships without either |

**Rule:** any FAIL = output does not ship. Report the gate table filled in, not a summary claim of "all gates passed."

---

## HOW THIS GETS FAKED (and the tell)

1. **Padded option count.** Agent lists 3 options but #3 is a near-clone of #1 to clear G1.
   *Tell:* two options share the same Mechanism sentence or the same Failure mode verbatim. A real third option has an independent causal mechanism.
2. **Cosmetic red-team.** STAGE 4 "counters" the preferred option with a weak objection the synthesis then trivially dismisses.
   *Tell:* the STRONGEST COUNTER never reappears in SYNTH's KEY ASSUMPTIONS or FALSIFICATION CRITERIA. A real valley leaves a scar — the committed bet names the risk it's accepting.
3. **Unfalsifiable forecast.** Probabilities look precise (e.g. 67%) but falsification reads "if results are bad."
   *Tell:* no number, threshold, or dated event in the falsification line. Grep STAGE 3 for a digit or a named metric inside each "I would change my mind if ___".
4. **Single-author theater.** Same model writes forecast, red-team, and verify, relabeled as different "agents."
   *Tell:* identical phrasing, hedges, or sentence rhythm across STAGE 3 / 4 / 7. G5 and G8 exist to force genuinely separate passes — collapsed authorship voids them.

---

## OUTPUT CONTRACT (what a run MUST return)

A `/strategy-run` invocation returns exactly these, in order, or it has not completed:

1. **All 8 stage blocks**, filled — no stage header without content beneath it.
2. **The CHECKABLE GATES table** (G1–G10) with each row marked PASS/FAIL and the observed value inline.
3. **The STAGE 7 gate JSON**, fully populated (no `"..."` placeholders).
4. **One committed bet** with a numeric calibration date and falsification criteria that survive G4.
5. **A one-line verdict:** `SHIP` (all gates PASS) or `BLOCK: <first failing gate>`.

If any of 1–5 is absent, the correct output is `BLOCK: output contract incomplete` — never a partial run dressed as done.

---

## WORKED EXAMPLE (sample invocation — zero placeholders)

**Invoked as:**
```
/strategy-run --decision "IdeaWake: build a healthcare vertical vs deepen the horizontal innovation-management platform" --stakes high
```

**STAGE 1 · INTAKE**
```
DECISION:      Build a healthcare-specific vertical of IdeaWake vs deepen the horizontal platform
ENTRY STATE:   Two enterprise health-system pilots are asking for HIPAA + clinical-workflow
               features we don't have; sales keeps promising a roadmap we haven't committed to.
EXIT STATE:    One funded 2-quarter bet, a named owner, and a dated review — sales stops freelancing.
STAKES:        high — a vertical pulls 3 of 6 engineers off horizontal for ~6 months (hard to unwind)
DEADLINE:      2026-06-25 (board roadmap review)
WHO DECIDES:   Coby (CEO) — final call; Mike advises
```

**STAGE 2 · OPTIONS**
- **A — Build healthcare vertical.** *Mechanism:* HIPAA + clinical-workflow templates convert health-system pilots into paid contracts. *Expected outcome:* 2 pilots → paid, ~$180K ARR in 2 quarters. *Assumptions:* both pilots sign; no second vertical demanded mid-build. *Failure mode:* 6 months sunk, pilots stall in procurement, horizontal roadmap rots.
- **B — Deepen horizontal.** *Mechanism:* better analytics + integrations raise win-rate across all verticals. *Expected outcome:* +8pts win-rate, broader but slower revenue. *Assumptions:* current ICP still buying horizontal; no vertical competitor lands the health accounts first. *Failure mode:* health pilots churn to a vertical-native competitor; we win nothing concentrated.
- **C — Do nothing / thin shim.** *Mechanism:* ship a config-only "healthcare mode," keep building horizontal. *Expected outcome:* hold pilots ~1 quarter, buy time. *Assumptions:* pilots accept a shim. *Failure mode:* shim seen as bait-and-switch, both pilots walk.

**STAGE 3 · FORECAST** *(forecaster: agent-ledger)*
- A: success 55% · confidence 60% · top uncertainties: procurement length, second-vertical pull, clinical-SME hiring. Falsification: "change my mind if either pilot's procurement exceeds 90 days by 2026-08-15." Brier baseline logged.
- B: success 45% · confidence 65% · uncertainties: vertical competitor timing, horizontal ICP saturation, integration scope creep. Falsification: "change my mind if a vertical-native competitor closes either health pilot before 2026-09-01."
- C: success 30% · confidence 70% · uncertainties: pilot tolerance for a shim, sales credibility. Falsification: "change my mind if either pilot rejects the shim in writing within 30 days."

**STAGE 4 · RED-TEAM** *(red-teamer: agent-sentinel — distinct from agent-ledger)*
```
PREFERRED OPTION:       A — healthcare vertical
STRONGEST COUNTER:      55% success rests on BOTH pilots signing; if procurement on either
                        slips past 90 days, 3 engineers are stranded and horizontal win-rate
                        decays — a single-account-concentration bet disguised as a vertical.
DISCONFIRMING EVIDENCE: Neither pilot has signed an LOI; health-system procurement historically
                        runs 120–180 days; we have zero clinical SMEs on staff today.
STEELMAN ALTERNATIVE:   B done narrow — ship the two integrations both pilots already named,
                        capturing most vertical value without the org-wide engineering pivot.
```

**STAGE 5 · ETHICS**
```
STAKEHOLDER HARM:  Health customers if a half-built HIPAA story implies compliance we lack — high severity.
REGULATORY RISK:   HIPAA/BAA exposure if PHI features ship before a compliance review.
REVERSIBILITY:     Low — 6-month team repoint is costly to unwind mid-flight.
SECOND-ORDER:      Success pulls us toward a vertical company; horizontal brand dilutes.
```

**STAGE 6 · SYNTHESIZE**
```
COMMITTED BET:          Steelman of B — ship the two named integrations + a compliance-reviewed
                        "healthcare-ready" config (not a full vertical). Earns the pilots without
                        stranding 3 engineers. (Red-team's concentration risk is the reason A loses.)
KEY ASSUMPTIONS:        (1) both pilots accept integrations-first; (2) compliance review clears the
                        config in ≤30 days; (3) no third vertical demand before 2026-09-01.
FALSIFICATION CRITERIA: Revisit to full vertical (A) if BOTH pilots sign paid contracts AND a third
                        health lead enters pipeline before 2026-09-01.
CALIBRATION DATE:       2026-09-08 — score forecasts, compute Brier, decide A vs continue.
SEQUEL HOOK:            A clean integrations layer makes a later full vertical a 2-month add, not 6.
```

**STAGE 7 · VERIFY** *(verifier: agent-forge — distinct from ledger, sentinel)* → all gates filled below.

**STAGE 8 · MEMORY UPDATE**
```
- Decision: integrations-first "healthcare-ready" config (not full vertical) · 2026-06-11
- Confidence: 65% · reasoning: captures vertical value, avoids concentration + reversibility risk
- Falsification search term: "ideawake healthcare vertical revisit"
- Calibration review: 2026-09-08 · Brier tracking: started (A/B/C baselines logged)
```

**GATES** — G1 PASS (3 options, "do nothing" = C) · G2 PASS (4/4 each) · G3 PASS (55/45/30%) · G4 PASS (each falsification has a date/threshold) · G5 PASS (ledger ≠ sentinel) · G6 PASS (counter targets A, the preferred) · G7 PASS (2026-09-08, future) · G8 PASS (forge ≠ all prior) · G9 PASS (deviate 88) · G10 PASS (stakes=high → human_approval_required: yes, ProofPacket signed).
**VERDICT:** `SHIP`

---

## DEAD VERSION (reject this before it ships)

> "Here are 3 options with pros and cons. We recommend Option 2 because it aligns with our strategic direction."

No forecast. No red-team. No falsification criteria. Conviction was never earned — it was asserted.
The dead version feels like a deck. The alive version feels like a decision.
