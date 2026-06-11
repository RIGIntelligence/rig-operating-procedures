# Strategy Studio — Full Operational Harness
**AUTHORED EXPERIENCE OPERATIONAL CARD v2**
**Core Philosophy: The Felt Transformation IS the Product. The Artifact Is Only the Vehicle.**

> The transformation is: *uncertainty → earned conviction*.
> Not "a document was produced." Not "options were listed."
> The buyer leaves with a decision they own, a falsification test they set, and a review date they chose.
> If that doesn't happen, the studio failed — regardless of how thorough the output looks.

---

## What This Studio Produces

**Entry state:** Decision-maker holds an open question, a competing priority, or a foggy bet. They feel uncertain.
**Exit state:** Decision-maker holds a committed bet with named falsification criteria and a calibration date. They feel resolved — not because uncertainty is gone, but because they chose how to move despite it.

The artifact (synthesis doc, decision log, options analysis) is the receipt. The transformation is the product.

---

## The 8-Stage Archon Harness

```yaml
# STRATEGY STUDIO — ARCHON HARNESS v2
# Stage flow:
#   ESC-STR → OPTIONS-STR → FORECAST-STR → REDTEAM-STR
#   → ETHICS-STR → SYNTH-STR → VERIFY-STR → EVOLVE-STR
#
# Hard rule: No stage may begin until its predecessor's gate passes.
# Hard rule: REDTEAM-STR agent must differ from FORECAST-STR agent (no self-critique).
# Hard rule: VERIFY-STR agent must differ from all prior agents.
# Hard rule: Human approval required before any irreversible/high-stakes action.
```

---

### Stage 1: ESC-STR — Framer

**Agent role:** Intake specialist. The framer's job is to name what's actually being decided — not what the person thinks they're asking, but what decision, if made poorly, would cost them the most.

**What the Framer produces:**
- Decision statement (one sentence, active voice, time-bound if possible)
- Entry state: what the decision-maker currently believes or intends
- Exit state: what "committed conviction" looks like — not confidence, but willingness to act
- Decision class: reversible / partially reversible / irreversible
- Stakes level: low / medium / high
- Stakeholders affected

**Output:** `decision-intake.json`

```json
{
  "decision_statement": "string — one sentence, active voice",
  "entry_state": "string — current belief or intention",
  "exit_state": "string — what committed conviction looks like",
  "decision_class": "reversible | partial | irreversible",
  "stakes": "low | medium | high",
  "stakeholders": ["string"],
  "constraints": ["string — hard constraints that eliminate options upfront"]
}
```

**Gate before advancing — all four evaluate true or BLOCK:**
1. `decision_statement` contains exactly one terminal period and names an actor, a verb, and a date or milestone.
2. `exit_state` describes an observable action the decision-maker will take (reallocate, sign, announce) — a feeling ("be confident") fails this check.
3. `stakes` is one of `low | medium | high` AND `decision_class` is one of `reversible | partial | irreversible`.
4. Frame Sharpness rubric ≥ 6 (see Numeric Rubrics below).

"Figure out our direction" fails check 1 — reframe until it passes.

---

### Stage 2: OPTIONS-STR — Option Generator

**Agent role:** Structural thinker. Generates the decision space before evaluating any option. The generator's mandate: include options the decision-maker didn't ask for, including the option to not act.

**Rules:**
- Minimum 3 options. Hard block if fewer.
- Must include the "don't act / status quo" option — the option most often excluded and most often correct.
- No option advocacy at this stage. The generator describes; it does not prefer.
- Each option gets: mechanism (how it works), expected outcome (what it produces), key assumptions (what must be true for it to work).

**Output:** `options.json`

```json
{
  "options": [
    {
      "id": "OPT-1",
      "label": "string",
      "mechanism": "string — how this option works",
      "expected_outcome": "string — what it produces if assumptions hold",
      "key_assumptions": ["string"],
      "reversibility": "high | medium | low"
    }
  ],
  "options_count": "integer — must be ≥ 3"
}
```

**Gate before advancing — all four evaluate true or BLOCK:**
1. `options_count ≥ 3` — count the entries in the options array.
2. Exactly one option is the status-quo / don't-act option, identifiable by its label.
3. Every option — including don't-act — has a non-empty `mechanism`, a non-empty `expected_outcome`, and ≥ 1 `key_assumptions` entry.
4. Zero advocacy hits: searching all option text for "clearly", "obviously", "ideal", "simply", "the right choice" returns nothing.

---

### Stage 3: FORECAST-STR — Forecaster

**Agent role:** Probabilistic reasoner. For each option, produces a structured forecast — not a confident narrative, but a calibrated probability estimate with declared uncertainty.

**Rules:**
- Every option in `options.json` must receive a forecast. Missing forecast = BLOCK.
- Confidence % is the forecaster's confidence in their own probability estimate (meta-confidence), not the option's probability of success.
- Key uncertainties must be named — not hedged away, but named.
- Falsification criteria per option: what observable fact, by what date, would tell you this forecast was wrong?
- Brier scores tracked over time to calibrate the forecaster agent.

**Output:** `forecast.json`

```json
{
  "forecasts": [
    {
      "option_id": "OPT-1",
      "success_probability": "float 0–1",
      "confidence_pct": "integer — confidence in the estimate itself",
      "key_uncertainties": ["string"],
      "falsification_criteria": "string — what observable fact would prove this wrong",
      "falsification_by": "date or milestone",
      "brier_reference": "string — prior calibration basis if available"
    }
  ],
  "forecast_complete": "boolean — true only if every option has a forecast"
}
```

**Gate before advancing — all four evaluate true or BLOCK:**
1. The set of `option_id`s in forecast.json equals the set in options.json — no missing, no extras.
2. Every `success_probability` is a number in [0,1]; every `confidence_pct` is an integer 0–100.
3. Every `falsification_criteria` string contains a date or named milestone AND an observable noun — a count, a signature, a metric in an existing report. "We'd lose faith in it" fails this check.
4. Forecast Honesty rubric ≥ 5 (see Numeric Rubrics below).

---

### Stage 4: REDTEAM-STR — Red-Team

**Agent role:** Mandatory challenger. This is the valley — the authored confrontation that makes the eventual commitment earned, not assumed. The red-team agent must be different from the forecaster to prevent self-justification loops.

**Rules:**
- The red-team's job is to author the strongest possible case *against* the currently preferred option.
- Not a balanced critique. A steel-manned opposition.
- If there is no clear preferred option yet, the red-team attacks the highest-probability option from the forecast.
- Red-team does not offer an alternative recommendation. It surfaces what could go wrong, who benefits from failure, and what the forecaster's assumptions got wrong.
- If the red-team cannot find a strong case against the preferred option, that is data — but it must be stated explicitly, not assumed.

**Output:** `redteam.json`

```json
{
  "target_option_id": "OPT-X",
  "strongest_counter_case": "string — the steel-manned opposition argument",
  "assumption_failures": ["string — which forecast assumptions are weakest and why"],
  "overlooked_stakeholders": ["string — who wasn't considered and what they'd do"],
  "tail_risks": ["string — low-probability, high-cost failure modes"],
  "redteam_agent_id": "string — must differ from FORECAST-STR agent",
  "valley_authored": "boolean — true only if a genuine counter-case was written"
}
```

**Gate before advancing:** `redteam_authored = YES` — BLOCK if NO. A red-team that only lists minor concerns and concludes the preferred option is fine is NOT authored. It's a rubber stamp. BLOCK and force re-run.

---

### Stage 5: ETHICS-STR — Ethics Governor

**Agent role:** Harm scanner. Not a compliance checklist — an active scan for who gets hurt by each option, whether those people had a voice, and whether the decision-maker is aware of the tradeoffs they're choosing.

**Checks:**
- Stakeholder harm: who is harmed by each option, how severely, and is that harm acknowledged?
- Regulatory exposure: does any option create legal, regulatory, or contractual risk?
- Data/privacy concerns: does execution require data practices that should be disclosed?
- Reversibility reminder: for irreversible options, is the decision-maker explicitly aware?

**Output:** `ethics.json`

```json
{
  "stakeholder_harm_by_option": [
    {
      "option_id": "OPT-X",
      "harm_summary": "string",
      "severity": "none | low | medium | high"
    }
  ],
  "regulatory_flags": ["string"],
  "data_privacy_flags": ["string"],
  "irreversibility_acknowledged": "boolean",
  "ethics_pass": "boolean — true only if no unacknowledged high-severity harms"
}
```

**Gate before advancing:** `ethics_pass = YES` — BLOCK if any unacknowledged high-severity stakeholder harm exists.

---

### Stage 6: SYNTH-STR — Director (Synthesis)

**Agent role:** Committed synthesizer. Takes everything above and produces the single recommended bet — not a list of considerations, not a "it depends," but a named decision with an owned rationale.

**Rules:**
- The synthesis must name the recommended option.
- Rationale must reference: what the red-team said AND why the synthesizer chose this option anyway (or chose differently based on the red-team).
- Falsification criteria set at synthesis level: the single most important observable fact that would tell the decision-maker this commitment was wrong.
- Calibration review date: a real date, not "in a few months."
- The synthesis is the authored resolution — the point where uncertainty transforms into conviction.

**Output:** `synthesis.json`

```json
{
  "recommended_option_id": "OPT-X",
  "committed_rationale": "string — why this option, citing red-team engagement",
  "what_redteam_changed": "string — what shifted (or why it didn't) after red-team",
  "falsification_criteria": "string — the one thing that would prove this wrong",
  "falsification_by": "date",
  "calibration_review_date": "date",
  "decision_maker_name": "string — who owns this decision",
  "synthesis_authored": "boolean"
}
```

**Gate before advancing:** `falsification_criteria = YES` — BLOCK if not set. `decision_maker_name` required. `recommended_option_id` required — no "multiple options remain viable" synthesis. Pick one.

---

### Stage 7: VERIFY-STR — Verifier

**Agent role:** Independent validator. Must differ from all prior stage agents. Runs the Deviate quality check and produces a scored gate JSON. If Deviate score is below 85, the session is blocked.

**Deviate checks for strategy:**
- Generic language flag: does the synthesis use banned vague terms ("leverage," "optimize," "best-in-class," "dynamic")?
- Proof-rises check: does evidence accumulate through the session or does the synthesis add new unverified claims?
- Falsification completeness: are criteria observable and time-bound?
- Red-team engagement: did the synthesis actually engage with the red-team's counter-case?
- Anti-generic force: on a 0–100 scale, how specific and owned is the recommendation?

**Output:** `verify.json`

```json
{
  "verifier_agent_id": "string — must differ from all prior agents",
  "deviate_score": "integer 0–100",
  "gate_pass": "boolean — true only if deviate_score ≥ 85",
  "generic_language_flags": ["string"],
  "proof_rises": "boolean",
  "falsification_complete": "boolean",
  "redteam_engagement_verified": "boolean",
  "anti_generic_force": "integer 0–100",
  "block_reason": "string | null"
}
```

**Gate before advancing:** `deviate_score ≥ 85` — HARD BLOCK if below. `anti_generic_force ≥ 75` — WARN if below. Human approval required if `stakes = high` OR `decision_class = irreversible`.

---

### Stage 8: EVOLVE-STR — Memory Update

**Agent role:** System learner. Updates strategy memory with the committed decision, the confidence level at the time of commitment, the falsification criteria, and the calibration review date. This closes the loop so future sessions can interrogate past decisions.

**Output:** `memory-update.json`

```json
{
  "decision_id": "string — unique ID for this decision",
  "decision_statement": "string",
  "committed_option": "OPT-X",
  "confidence_at_commitment": "integer — forecaster confidence %",
  "falsification_criteria": "string",
  "calibration_review_date": "date",
  "session_date": "date",
  "memory_updated": "boolean"
}
```

---

## Full Gate JSON

```json
{
  "options_count": "integer — BLOCK if < 3",
  "forecast_per_option": "boolean — BLOCK if false",
  "redteam_authored": "boolean — BLOCK if false",
  "falsification_criteria": "boolean — BLOCK if false",
  "ethics_pass": "boolean — BLOCK if false",
  "deviate_score": "integer — BLOCK if < 85",
  "anti_generic_force": "integer — WARN if < 75",
  "human_approval_required": "boolean — YES for irreversible or high-stakes",
  "proofpacket_signed": "boolean"
}
```

---

## DoneContract

The session is done when ALL of the following are true — not when a document exists:

- [ ] Decision-maker is named
- [ ] Transformation (uncertainty → earned conviction) happened visibly — buyer felt it
- [ ] Problem was named before any option was offered
- [ ] Red-team valley was authored — not summarized, not rubber-stamped
- [ ] Proof rises across the session — no unsupported claims in synthesis
- [ ] Falsification criteria are observable and time-bound
- [ ] Deviate score ≥ 85
- [ ] ProofPacket signed
- [ ] Human approved (required if high-stakes or irreversible)
- [ ] Memory updated with decision, confidence, falsification criteria, calibration date

If the decision-maker does not feel the transformation, the studio failed. File a lessons entry and re-examine where the valley went flat.

---

## Invocation

```bash
# Invoke via /strategy-run
# Required: --decision "what decision are we making"
# Optional: --stakes high|medium|low (default: medium)
# Optional: --decision-class reversible|partial|irreversible (default: partial)
#
# Example:
# /strategy-run --decision "Do we hire a head of sales now or wait 6 months" --stakes high --decision-class reversible
#
# The harness will block at any failed gate and surface the exact reason.
# Human approval prompt fires automatically for high-stakes or irreversible decisions.
```
