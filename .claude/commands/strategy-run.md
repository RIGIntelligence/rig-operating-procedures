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

## DEAD VERSION (reject this before it ships)

> "Here are 3 options with pros and cons. We recommend Option 2 because it aligns with our strategic direction."

No forecast. No red-team. No falsification criteria. Conviction was never earned — it was asserted.
The dead version feels like a deck. The alive version feels like a decision.
