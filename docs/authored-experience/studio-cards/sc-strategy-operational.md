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

---

## WORKED EXAMPLE — Full 8-Stage Run

**Scenario:** IdeaWake's CEO Coby is deciding whether to build a dedicated healthcare-innovation vertical (purpose-built modules, HIPAA posture, hospital-system GTM) or deepen the existing horizontal enterprise product (one platform, any industry, broaden the AbbVie/Kroger/US Bank install base). Invoked: `/strategy-run --decision "Build a healthcare-innovation vertical or deepen horizontal enterprise" --stakes high --decision-class partial`.

This is one complete run, every field filled. It is the reference for what a passing session looks like.

### Stage 1 output — `decision-intake.json`

```json
{
  "decision_statement": "Coby decides by 2026-09-30 whether IdeaWake builds a healthcare-innovation vertical or reinvests the same two-quarter engineering budget into the horizontal enterprise platform.",
  "entry_state": "Coby believes healthcare is the highest-LTV logo class IdeaWake already wins, and suspects a vertical would compound that — but has not priced the focus cost to the 40-account horizontal pipeline.",
  "exit_state": "Coby reallocates the Q3-Q4 roadmap budget to one named path and signs the revised roadmap, accepting the named falsification test and review date.",
  "decision_class": "partial",
  "stakes": "high",
  "stakeholders": ["IdeaWake engineering (12 FTE)", "horizontal enterprise customers (AbbVie, Kroger, US Bank)", "healthcare prospects in pipeline (6 hospital systems)", "RIG (retained advisor)", "IdeaWake board"],
  "constraints": ["No net-new headcount before 2027", "Cannot churn any of the three anchor logos", "HIPAA BAA capability is a hard gate for any hospital-system close"]
}
```

Frame Sharpness scored **8** (named actor, dated, single decision, observable exit action). Gate checks 1-4 all true → ADVANCE.

### Stage 2 output — `options.json`

```json
{
  "options": [
    {
      "id": "OPT-1",
      "label": "Build the healthcare-innovation vertical",
      "mechanism": "Spin a dedicated module set (HIPAA-aligned intake, clinical-stakeholder routing, IRB-aware challenge templates) plus a BAA-ready data posture, and stand up a hospital-system GTM motion separate from the horizontal sales team.",
      "expected_outcome": "Two to three hospital-system closes in 12 months at ~2.1x the horizontal ACV, and a defensible category position before a competitor verticalizes.",
      "key_assumptions": ["Hospital systems will pay a vertical premium over a horizontal tool", "BAA + HIPAA posture is buildable inside two quarters with current staff", "The 6 pipeline hospital systems are stalled on compliance, not on value"],
      "reversibility": "medium"
    },
    {
      "id": "OPT-2",
      "label": "Deepen the horizontal enterprise platform",
      "mechanism": "Invest the same budget in cross-industry depth — analytics, admin controls, integration breadth — that raises seat expansion and win-rate across the existing 40-account pipeline regardless of industry.",
      "expected_outcome": "Net-revenue-retention rises from ~108% to ~120% across the installed base, and horizontal win-rate climbs on the strength of platform depth rather than industry fit.",
      "key_assumptions": ["Expansion revenue beats new-logo revenue per engineering dollar at IdeaWake's stage", "No single vertical is large enough to justify dedicated focus yet", "Anchor logos want depth more than industry tailoring"],
      "reversibility": "high"
    },
    {
      "id": "OPT-3",
      "label": "Status quo — ship the committed roadmap, decide vertical later",
      "mechanism": "Make no strategic reallocation; run the already-planned Q3-Q4 roadmap, and revisit verticalization once the 6 hospital prospects either close or stall on a nameable cause.",
      "expected_outcome": "No focus cost incurred, but no category position gained; the verticalization question reappears in 6 months with better data and possibly a competitor ahead.",
      "key_assumptions": ["The decision genuinely improves with two more quarters of pipeline data", "No competitor verticalizes healthcare innovation in that window"],
      "reversibility": "high"
    },
    {
      "id": "OPT-4",
      "label": "Thin-slice vertical — HIPAA posture only, no separate GTM",
      "mechanism": "Build only the BAA/HIPAA data posture (the hard compliance gate) as a horizontal feature, defer the dedicated modules and separate sales motion, and let healthcare close on the existing platform once the compliance blocker is removed.",
      "expected_outcome": "Unblocks the 6 stalled hospital prospects at a fraction of the full-vertical cost; converts the bet from 'build a vertical' to 'remove one named blocker'.",
      "key_assumptions": ["Compliance is the dominant blocker, not module fit", "A horizontal HIPAA posture is enough to close at least 2 of the 6 prospects"],
      "reversibility": "high"
    }
  ],
  "options_count": 4
}
```

Gate: count = 4 (≥3 ✓), OPT-3 is the status-quo option ✓, every option has mechanism + expected_outcome + ≥1 assumption ✓, advocacy scan returns zero hits ✓ → ADVANCE.

### Stage 3 output — `forecast.json`

```json
{
  "forecasts": [
    {
      "option_id": "OPT-1",
      "success_probability": 0.45,
      "confidence_pct": 55,
      "key_uncertainties": ["Whether hospital systems pay a real vertical premium or just want compliance", "Whether HIPAA posture truly fits in two quarters at 12 FTE", "Whether the separate GTM motion can hit quota without net-new hires"],
      "falsification_criteria": "Fewer than 2 hospital-system signed contracts at ≥1.8x horizontal ACV recorded in the CRM",
      "falsification_by": "2027-03-31",
      "brier_reference": "Prior vertical-bet forecasts at IdeaWake scale: 2 of 3 underdelivered on timeline; forecaster down-weights two-quarter build claims"
    },
    {
      "option_id": "OPT-2",
      "success_probability": 0.60,
      "confidence_pct": 65,
      "key_uncertainties": ["Whether NRR can move 12 points in 12 months on platform depth alone", "Whether expansion beats new-logo per engineering dollar at this stage"],
      "falsification_criteria": "Net-revenue-retention below 114% on the Q4 board metrics report",
      "falsification_by": "2027-01-31",
      "brier_reference": "IdeaWake's last two depth investments each moved NRR 6-9 points; 12 is above the realized band, so probability held at 0.60 not higher"
    },
    {
      "option_id": "OPT-3",
      "success_probability": 0.40,
      "confidence_pct": 50,
      "key_uncertainties": ["Whether two more quarters actually produce decision-relevant data", "Whether a competitor verticalizes in the wait window"],
      "falsification_criteria": "A named competitor announces a healthcare-innovation vertical before the 2026-12-31 board review",
      "falsification_by": "2026-12-31",
      "brier_reference": "Wait-and-see forecasts historically over-credit 'better data later'; forecaster discounts this option's upside"
    },
    {
      "option_id": "OPT-4",
      "success_probability": 0.58,
      "confidence_pct": 60,
      "key_uncertainties": ["Whether compliance is genuinely the dominant blocker vs module fit", "Whether horizontal HIPAA posture satisfies hospital procurement"],
      "falsification_criteria": "Fewer than 2 of the 6 stalled hospital prospects advance to contract within two quarters of HIPAA posture shipping, per CRM stage data",
      "falsification_by": "2027-02-28",
      "brier_reference": "Single-blocker-removal bets at IdeaWake have a better realized hit-rate than full-build bets; forecaster credits OPT-4 above OPT-1"
    }
  ],
  "forecast_complete": true
}
```

Gate: option_id set matches options.json (OPT-1..4) ✓, all probabilities in [0,1] and confidence_pct integers in 0-100 ✓, every falsification string carries a date + observable noun (signed contracts, NRR %, competitor announcement, CRM stage) ✓, Forecast Honesty scored **7** ✓ → ADVANCE.

### Stage 4 output — `redteam.json`

```json
{
  "target_option_id": "OPT-1",
  "strongest_counter_case": "The vertical bet is a focus-cost trap disguised as a growth bet. IdeaWake at 12 FTE cannot run two GTM motions; the moment the hospital pipeline gets a dedicated team, the 40-account horizontal pipeline loses its best engineers' attention and NRR slides on the very logos (AbbVie, Kroger, US Bank) that fund the company. The 'vertical premium' assumption is unpriced — hospital procurement is slow, compliance-gated, and notoriously discount-driven; the realized premium could be near zero while the build is a real two-quarter sink. Worse, OPT-1 conflates two separable things: removing the HIPAA blocker (cheap, OPT-4) and building a category (expensive). Choosing OPT-1 pays for both when only the first is proven to matter.",
  "assumption_failures": ["'BAA + HIPAA posture buildable in two quarters' contradicts the forecaster's own Brier note that 2 of 3 prior vertical builds slipped — the timeline assumption is the weakest link and it gates everything", "'Hospital systems pay a vertical premium' has no evidence in the 6 pipeline deals; they may be stalled on compliance (an OPT-4 problem), not on module fit"],
  "overlooked_stakeholders": ["IdeaWake engineering — a separate vertical motion forces context-switching that the headcount constraint makes structurally impossible; they'd ship both paths worse", "The board — a high-stakes reallocation that risks anchor-logo NRR without a hedge is the kind of bet they may veto post-hoc, making OPT-1 partially irreversible in practice"],
  "tail_risks": ["A single anchor-logo churn (AbbVie-scale) during the vertical build would erase the entire 12-month vertical upside and then some", "A funded competitor verticalizes healthcare innovation faster, turning IdeaWake's two-quarter build into a fast-follow that lands second"],
  "redteam_agent_id": "agent-redteam-04",
  "valley_authored": true
}
```

Gate: `redteam_authored = YES` — a genuine steel-manned case against OPT-1 was written, surfacing the focus-cost trap and the OPT-1/OPT-4 conflation, not a list of minor concerns → ADVANCE. (redteam_agent_id ≠ forecaster agent ✓.)

### Stage 5 output — `ethics.json`

```json
{
  "stakeholder_harm_by_option": [
    {"option_id": "OPT-1", "harm_summary": "Diverting engineering from anchor accounts could degrade service to AbbVie/Kroger/US Bank without their consent or awareness.", "severity": "medium"},
    {"option_id": "OPT-2", "harm_summary": "No new third-party harm; depth investment serves existing customers directly.", "severity": "none"},
    {"option_id": "OPT-3", "harm_summary": "Stalled hospital prospects remain blocked with no resolution communicated.", "severity": "low"},
    {"option_id": "OPT-4", "harm_summary": "Shipping a HIPAA posture creates a duty to actually meet the BAA obligations; under-building it would expose patient-adjacent data — must be a real posture, not a checkbox.", "severity": "medium"}
  ],
  "regulatory_flags": ["OPT-1 and OPT-4 both create HIPAA/BAA obligations that are legally binding once signed; a partial implementation is a compliance liability, not a feature gap"],
  "data_privacy_flags": ["Any healthcare path requires PHI handling disclosure to customers and a documented data-processing posture before first hospital go-live"],
  "irreversibility_acknowledged": true,
  "ethics_pass": true
}
```

Gate: no unacknowledged high-severity harm (both medium harms are named and the HIPAA duty is flagged explicitly) → `ethics_pass = YES` → ADVANCE.

### Stage 6 output — `synthesis.json`

```json
{
  "recommended_option_id": "OPT-4",
  "committed_rationale": "The red-team's decisive move was separating the HIPAA blocker from the category bet — and it holds. OPT-4 buys the proven-valuable half (unblock 6 stalled hospital deals) at a fraction of OPT-1's cost, keeps reversibility high, and protects anchor-logo NRR by avoiding a second GTM motion the headcount constraint cannot support. It converts a 0.45 high-stakes vertical gamble into a 0.58 single-blocker bet that doubles as a real test of whether healthcare is compliance-stalled or value-stalled. If OPT-4 closes 2+ hospital deals, the vertical (OPT-1) earns its evidence and gets revisited with data instead of hope; if it doesn't, IdeaWake saved two quarters it would have burned.",
  "what_redteam_changed": "It moved the recommendation off OPT-1 entirely. Pre-red-team the lean was 'build the vertical'; the red-team's OPT-1/OPT-4 conflation argument exposed that IdeaWake was about to pay for a category before proving the blocker, so synthesis chose the staged bet.",
  "falsification_criteria": "Fewer than 2 of the 6 stalled hospital prospects advance to signed contract within two quarters of the HIPAA posture shipping, measured on the CRM pipeline-stage report.",
  "falsification_by": "2027-02-28",
  "calibration_review_date": "2026-12-15",
  "decision_maker_name": "Coby (IdeaWake CEO)",
  "synthesis_authored": true
}
```

Gate: `falsification_criteria` set ✓, `decision_maker_name` present ✓, single `recommended_option_id` (OPT-4) ✓ → ADVANCE.

### Stage 7 output — `verify.json`

```json
{
  "verifier_agent_id": "agent-verify-07",
  "deviate_score": 89,
  "gate_pass": true,
  "generic_language_flags": [],
  "proof_rises": true,
  "falsification_complete": true,
  "redteam_engagement_verified": true,
  "anti_generic_force": 82,
  "block_reason": null
}
```

Gate: `deviate_score 89 ≥ 85` ✓, `anti_generic_force 82 ≥ 75` ✓. `stakes = high` → **human approval required** — Coby reviews and types approval before the bet is committed. Verifier agent ≠ all prior agents ✓.

### Stage 8 output — `memory-update.json`

```json
{
  "decision_id": "STR-2026-0611-ideawake-healthcare",
  "decision_statement": "IdeaWake ships a horizontal HIPAA/BAA posture (OPT-4) to unblock stalled hospital deals rather than building a full healthcare vertical or deepening horizontal generically.",
  "committed_option": "OPT-4",
  "confidence_at_commitment": 60,
  "falsification_criteria": "Fewer than 2 of 6 stalled hospital prospects reach signed contract within two quarters of HIPAA posture shipping (CRM stage report).",
  "calibration_review_date": "2026-12-15",
  "session_date": "2026-06-11",
  "memory_updated": true
}
```

**Gist:** Red-team split the HIPAA blocker from the category bet; IdeaWake commits to the staged OPT-4 ("remove the compliance blocker first, prove healthcare is value-stalled not compliance-stalled, then earn the vertical with data") at 60% confidence, falsified by <2 of 6 hospital closes by 2027-02-28, reviewed 2026-12-15.

---

## Numeric Rubrics

Each qualitative gate below becomes a 1-10 scale. Anchors are written at 2, 5, and 8. The BLOCK threshold is the score at or below which the stage cannot advance.

### Frame Sharpness (Stage 1 — gate check 4)
- **2:** Decision statement is a topic, not a decision ("our healthcare strategy"). No actor, no date, no alternative implied.
- **5:** A decision is named with an actor and a verb, but no date/milestone and the alternatives are vague.
- **8:** One actor, one verb, a date or milestone, and the competing paths are implicit in the wording. The worked example's statement (Coby / decides by 2026-09-30 / vertical vs reinvest) scores here.
- **BLOCK ≤ 5.** Gate requires ≥ 6.

### Forecast Honesty (Stage 3 — gate check 4)
- **2:** Confidence and probability are the same number or both 90%+; uncertainties are cosmetic ("market risk"); no Brier reference.
- **5:** Probabilities vary by option and uncertainties are named, but confidence_pct doesn't reflect them (high confidence on a thin basis) and no prior calibration is cited.
- **8:** Probabilities are spread, confidence_pct is visibly down-weighted where the basis is thin, uncertainties are specific and option-bound, and a Brier/prior reference justifies at least one number. The worked example (0.45 at 55% with a slip-history Brier note) scores here.
- **BLOCK ≤ 4.** Gate requires ≥ 5.

### Red-Team Valley Depth (Stage 4 — `valley_authored`)
- **2:** Lists generic risks, concludes the preferred option is fine. A rubber stamp.
- **5:** Names real weaknesses in the preferred option but pulls the punch — no stakeholder reframe, no structural argument, no tail risk that would actually change the call.
- **8:** A steel-manned case strong enough to move the recommendation, attacking the weakest load-bearing assumption and reframing at least one overlooked stakeholder. The worked example (focus-cost trap + OPT-1/OPT-4 conflation that flipped the synthesis) scores here.
- **BLOCK ≤ 4.** `valley_authored` may only be `true` at ≥ 5.

### Synthesis Ownership (Stage 6 — `synthesis_authored`)
- **2:** "It depends" / "multiple options remain viable." No commitment.
- **5:** Picks an option but the rationale doesn't cite the red-team and reads like a summary of the forecast.
- **8:** Names one option, cites what the red-team changed (or why it didn't), and the rationale is owned in the decision-maker's voice. The worked example (OPT-4, explicitly moved off OPT-1 by the red-team) scores here.
- **BLOCK ≤ 4.** `synthesis_authored` may only be `true` at ≥ 5.

### Anti-Generic Force (Stage 7 — already numeric, anchors added)
- **2:** Recommendation could be pasted into any company's deck. Vague verbs, no named metric, no owner.
- **5:** Specific to the company but the falsification test is soft or the metric isn't tied to an existing report.
- **8:** Names the option, the owner, the observable metric, the source report, and the date — nothing portable to another company. The worked example scores **82**.
- **WARN < 75. BLOCK is governed by deviate_score < 85, not this rubric.**

---

## How This Gets Faked

1. **The four-option theater.** Generator pads to 3+ options with two real ones and a throwaway, satisfying `options_count` while the decision space is really binary. **Tell:** two of the options share the same mechanism with cosmetic relabeling, or one option has a one-line mechanism and zero distinct assumptions.
2. **Confident-narrative forecasting.** Forecaster writes prose that *sounds* calibrated but every probability clusters at 0.7-0.8 with confidence to match and no Brier reference. **Tell:** probabilities don't spread across options, or `confidence_pct` is ≥ probability for every option (real meta-confidence varies and is often lower where the basis is thin).
3. **The rubber-stamp red-team.** Red-team lists tail risks, then the synthesis ignores all of them and recommends the original lean unchanged. **Tell:** `what_redteam_changed` says "nothing material" while the red-team raised a load-bearing assumption failure — engagement was performed, not real.
4. **Falsification that can't fail.** Criteria are written so vaguely they're never triggered ("if the market shifts," "if results disappoint"). **Tell:** the `falsification_criteria` string has no number, no named report, or no date — it would never flip a CRM/board metric red.
5. **Stamp-without-valley deviate score.** Verifier returns ≥ 85 but the red-team scored ≤ 4 on valley depth. **Tell:** `redteam_engagement_verified = true` while `redteam.strongest_counter_case` is under ~3 sentences or never names a specific assumption — the gate passed on length, not substance.

---

## Record After Every Run

Log these named fields so future sessions can interrogate past decisions and the agents stay calibrated:

| Field | Value type | Where it goes |
|-------|-----------|---------------|
| `decision_id` | string | strategy memory (`memory-update.json`) + project memory under the client (`~/.claude/projects/.../memory/`) |
| `confidence_at_commitment` | integer % | strategy memory; paired with outcome at calibration review to compute the forecaster's Brier score |
| `valley_depth_score` | 1-10 (Red-Team Valley Depth rubric) | learning log — tracks whether valleys are getting flatter over time |
| `deviate_score` + `anti_generic_force` | integers | learning log — session quality trend |
| `falsification_outcome` | true/false/pending, filled at `calibration_review_date` | strategy memory — the actual calibration signal; this is the field that makes the loop real |
| `redteam_changed_synthesis` | boolean (did the valley move the call?) | learning log — if this is rarely true across runs, the red-team is decorative |

The two non-negotiable telemetry fields are `confidence_at_commitment` (without it there is no calibration) and `falsification_outcome` (without it, recorded at the review date, the studio never learns whether its convictions were right).

---

## Edge Rules

**When NOT to use the full harness:**
- The decision is fully reversible, low-stakes, and cheap to undo (a one-week experiment, a copy change). The 8-stage harness costs more than the decision is worth — just run it and watch the result.
- The decision is already forced by a hard constraint (a contract clause, a regulatory deadline). There is no real option space; the harness would manufacture false choices. Name the constraint and execute.
- The decision-maker is not in the room. The transformation is `uncertainty → earned conviction` for a specific owner — running the harness for an absent owner produces an artifact, not a transformation, which the Prime Directive forbids.

**The degenerate case:** Only two genuine options exist and one is clearly dominated. Forcing a third option produces the four-option theater above. In this case run the minimum-viable variant and note in memory that the option space was genuinely binary — do not pad it.

**Minimum-viable variant (3-5 lines, for medium-stakes reversible decisions):**
1. Name the decision in one dated sentence (Frame Sharpness ≥ 6) and list the real options including don't-act.
2. Assign each a rough probability and one falsification test with a date and an observable metric.
3. Write the single strongest argument against your lean (the valley, in one paragraph).
4. Commit to one option, cite what the argument changed, set a calibration date.
5. Record `decision_id`, `confidence_at_commitment`, and `falsification_outcome` (pending) to memory.

If at any point this variant surfaces high stakes or irreversibility, stop and escalate to the full harness.

---

## Checkable Gates

Every gate restated so a fresh agent evaluates it true or false with no judgment call. Run these against the stage JSON; any false is a BLOCK (or WARN where noted).

**Stage 1 — ESC-STR**
- G1.1 `decision_statement` contains exactly one `.` and matches an actor + verb + (date OR milestone). [true/false]
- G1.2 `exit_state` contains an action verb from {reallocate, sign, announce, commit, reassign, cut, fund} — not only a feeling word. [true/false]
- G1.3 `stakes` ∈ {low, medium, high} AND `decision_class` ∈ {reversible, partial, irreversible}. [true/false]
- G1.4 Frame Sharpness score ≥ 6. [true/false — BLOCK if false]

**Stage 2 — OPTIONS-STR**
- G2.1 `options_count` ≥ 3 AND equals the length of `options[]`. [true/false]
- G2.2 Exactly one option's label denotes status-quo / don't-act. [true/false]
- G2.3 Every option has non-empty `mechanism`, non-empty `expected_outcome`, and `key_assumptions.length` ≥ 1. [true/false]
- G2.4 Concatenated option text contains zero of {clearly, obviously, ideal, simply, "the right choice"}. [true/false]

**Stage 3 — FORECAST-STR**
- G3.1 Set of `option_id` in forecasts equals set of `id` in options (no missing, no extra). [true/false]
- G3.2 Every `success_probability` ∈ [0,1] AND every `confidence_pct` is an integer ∈ [0,100]. [true/false]
- G3.3 Every `falsification_criteria` contains a date/milestone AND an observable noun (count, %, signature, named report). [true/false]
- G3.4 Forecast Honesty score ≥ 5. [true/false — BLOCK if false]

**Stage 4 — REDTEAM-STR**
- G4.1 `redteam_agent_id` ≠ the FORECAST-STR agent id. [true/false]
- G4.2 `strongest_counter_case` is ≥ 3 sentences AND names at least one specific assumption from forecast.json. [true/false]
- G4.3 `assumption_failures.length` ≥ 1 AND Red-Team Valley Depth score ≥ 5. [true/false]
- G4.4 `valley_authored` = true. [true/false — BLOCK if false]

**Stage 5 — ETHICS-STR**
- G5.1 Every option_id in options.json appears in `stakeholder_harm_by_option`. [true/false]
- G5.2 No entry has `severity` = high without a corresponding acknowledgement (flag, irreversibility note, or rationale). [true/false]
- G5.3 `ethics_pass` = true. [true/false — BLOCK if false]

**Stage 6 — SYNTH-STR**
- G6.1 `recommended_option_id` is a single id that exists in options.json. [true/false]
- G6.2 `falsification_criteria` non-empty AND contains a date and an observable metric. [true/false]
- G6.3 `what_redteam_changed` is non-empty AND references the red-team's content (not "n/a"). [true/false]
- G6.4 `decision_maker_name` non-empty AND `calibration_review_date` is a real future date. [true/false]
- G6.5 Synthesis Ownership score ≥ 5. [true/false — BLOCK if false]

**Stage 7 — VERIFY-STR**
- G7.1 `verifier_agent_id` ≠ every prior stage agent id. [true/false]
- G7.2 `deviate_score` ≥ 85. [true/false — HARD BLOCK if false]
- G7.3 `anti_generic_force` ≥ 75. [true/false — WARN if false, not a block]
- G7.4 If `stakes` = high OR `decision_class` = irreversible, a typed human approval is recorded before commit. [true/false — BLOCK if false]

**Stage 8 — EVOLVE-STR**
- G8.1 `memory_updated` = true AND `decision_id` is unique against existing memory. [true/false]
- G8.2 `confidence_at_commitment` and `falsification_criteria` and `calibration_review_date` are all present. [true/false]
- G8.3 `falsification_outcome` field exists, set to pending if the review date has not arrived. [true/false]
