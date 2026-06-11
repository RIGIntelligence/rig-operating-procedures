# Market/GTM Studio — Full Operational Harness
**AUTHORED EXPERIENCE OPERATIONAL CARD v2**
**Core Philosophy: The Felt Transformation IS the Product. The Artifact Is Only the Vehicle.**

> The transformation is: *buyer's current belief → buyer's target belief*, authored through a conviction arc.
> Not "a campaign was launched." Not "content was written."
> The buyer moves from where they were to where they need to be to take action — because the story earned it.
> If qualified conversations don't result, the studio failed — regardless of output volume or reach metrics.

---

## What This Studio Produces

**Entry state:** Buyer holds an old belief that keeps them from acting. ("We're fine with what we have." "The problem isn't real enough yet." "I don't trust vendors who say this.")
**Exit state:** Buyer holds a new belief that makes action feel obvious. Not convinced by pressure — convinced by evidence that earned it.

The artifact (landing page, email sequence, outreach, post, deck) is the vehicle. The conviction arc is the product. The GTM studio authors conviction arcs and then finds the right vehicle to carry them.

---

## The 7-Stage Archon Harness

```yaml
# MARKET/GTM STUDIO — ARCHON HARNESS v2
# Stage flow:
#   ESC-GTM → SPECTRA-GTM → PLANFORGE-GTM → FORGE-GTM
#   → FORECAST-GTM → VERIFY-GTM → EVOLVE-GTM
#
# Hard rule: Problem must be named before offer. BLOCK if offer appears first.
# Hard rule: Proof must rise — accumulate across the arc, not front-loaded then flat.
# Hard rule: VERIFY-GTM agent must differ from PLANFORGE-GTM and FORGE-GTM agents.
# Hard rule: All factual claims sourced before VERIFY-GTM stage.
```

---

### Stage 1: ESC-GTM — Strategist (Intake)

**Agent role:** Intake and framing. The strategist's job is to name the buyer before naming the offer. No campaign starts until the person it's for is specific enough to be real.

**What the Strategist produces:**
- Buyer profile: who they are, what they currently believe, what a day in their life looks like when the problem is live
- ICP parameters: role, company context, buying trigger, what "urgency" looks like for them
- Current belief statement: what they believe NOW that the GTM must change
- Target belief statement: what they should believe AFTER encountering the arc — the conviction that makes action obvious
- The transformation gap: the distance between current and target belief (small gap = low-effort arc; large gap = multi-touch arc)

**Output:** `intake-gtm.json`

```json
{
  "buyer_name": "string — specific enough to be a real person, not a persona label",
  "buyer_role": "string",
  "buying_trigger": "string — what event or condition makes this buyer active",
  "current_belief": "string — what they believe now",
  "target_belief": "string — what they should believe after the arc",
  "transformation_gap": "small | medium | large",
  "urgency_signals": ["string — what tells you this buyer is actually in market"],
  "channel_fit": ["string — where this buyer pays attention"],
  "buyer_named": "boolean"
}
```

**Gate before advancing — each line true/false by a fresh agent:**
- `buyer_named = true` only if `buyer_name` contains a role AND an org context AND a live situation — one person-shaped buyer. A bare title ("VP of Marketing") → BLOCK.
- `current_belief` is a sentence of ≥ 15 words the buyer could say aloud, containing (a) one named past attempt and (b) the stated reason they haven't acted. Either element missing → BLOCK.
- `target_belief` names the action it makes obvious (a verb the buyer performs). No action named → BLOCK.
- Entry-State Specificity rubric scored and ≥ 7 (anchors in `sc-gtm-doctrine.md` — Numeric Rubrics). Unscored or < 7 → BLOCK.

---

### Stage 2: SPECTRA-GTM — Researcher

**Agent role:** Market intelligence and proof inventory. Before a single word of copy is written, SPECTRA maps what's already in the world — what competitors are saying, what proof sources exist, and what the market already believes.

**Research areas:**
- Competitor positioning: what are they promising, what are they ignoring, where are they vulnerable?
- Existing proof: what data, case studies, testimonials, and third-party signals are available that support the target belief?
- Market conversation: what language is the buyer using to describe the problem? (Not what we wish they'd say — what they actually say.)
- Belief landscape: are there dominant narratives we must work with, work around, or directly displace?
- First-comment strategy: if this is a social/content arc, what comment would we seed to direct conversation?

**Output:** `research-gtm.json`

```json
{
  "competitor_gaps": ["string — what competitors are missing that we can own"],
  "proof_sources": [
    {
      "claim": "string",
      "source": "string — URL or citation",
      "strength": "strong | moderate | weak"
    }
  ],
  "buyer_language": ["string — verbatim phrases the buyer uses to describe the problem"],
  "dominant_narratives": ["string — existing beliefs the arc must engage with"],
  "first_comment_draft": "string | null — if content arc",
  "research_complete": "boolean"
}
```

**Gate before advancing — each line true/false:**
- `research_complete = true` only if every field of `research-gtm.json` is filled (or explicitly `null` where the schema allows it).
- `buyer_language` holds ≥ 5 verbatim phrases, each with a stated origin (call note, review, forum thread, reply). Fewer than 5, or any phrase with no origin → BLOCK.
- ≥ 1 `proof_source` qualifies as `strong`, where strong is checkable: the `source` is a citation a third party could open or request, AND the `claim` contains at least one number AND a timeframe. None qualify → BLOCK.
- No claim enters PLANFORGE-GTM without a `proof_sources` entry. Scan downstream drafts for claims absent from this list: any hit → BLOCK.

---

### Stage 3: PLANFORGE-GTM — Director (Arc Architecture)

**Agent role:** Conviction arc architect. Takes the buyer from `current_belief` to `target_belief` in a structured arc. The arc is not a funnel — it's a story with an inciting incident, a confrontation with the problem, and a resolution that makes the offer obvious.

**The Conviction Arc structure:**

```
SETUP (Awareness stage):
  Name the buyer's world as it currently is.
  Surface the problem — not our problem, their problem.
  The inciting incident: the moment the current belief becomes untenable.

CONFRONTATION (Consideration stage):
  This is the valley — the authored tension where the old belief fights back.
  The buyer meets their resistance directly. No glossing over.
  Evidence enters here, but it challenges first. It doesn't just support.

RESOLUTION (Decision stage):
  The new belief earns its place.
  The offer is the natural resolution of the arc — it's what you'd obviously do given everything above.
  The offer is not introduced. It's revealed.
```

**Mapping arc beats to stage:**

| Arc Beat | Funnel Stage | Content Function |
|---|---|---|
| Setup / Problem | Awareness | Name the problem in the buyer's language |
| Inciting Incident | Awareness → Consideration | Make the status quo untenable |
| Valley / Confrontation | Consideration | Surface and honor the buyer's resistance |
| Evidence Rising | Consideration → Decision | Proof accumulates; confidence earns |
| Resolution / Offer | Decision | Offer appears as the obvious next step |

**Output:** `arc-plan-gtm.json`

```json
{
  "arc_beats": [
    {
      "beat": "Setup | Inciting Incident | Confrontation | Proof | Resolution",
      "funnel_stage": "Awareness | Consideration | Decision",
      "content_job": "string — what this beat must accomplish",
      "buyer_emotion_at_beat": "string — what the buyer feels here",
      "vehicle_options": ["string — what content format could carry this beat"]
    }
  ],
  "valley_placed": "boolean — true only if confrontation beat is authored, not skipped",
  "offer_is_resolution": "boolean — true only if offer emerges from arc, not inserted",
  "arc_authored": "boolean"
}
```

**Gate before advancing:** `valley_placed = YES` AND `offer_is_resolution = YES` — BLOCK if either is false. An arc with no valley is flat. A flat arc doesn't transform — it informs. Informing doesn't close.

---

### Stage 4: FORGE-GTM — Offer Architect

**Agent role:** Offer constructor. Takes the conviction arc and forges the actual offer — the product/service positioned as the resolution the arc earned. The offer is not written to be attractive. It's written to be inevitable.

**Four elements of a forged offer:**

1. **Problem named** — stated in the buyer's language, not ours. The buyer reads this and thinks "yes, that's exactly it."
2. **Mechanism explained** — how the offer solves the problem. Not features. The mechanism: what it does to the world.
3. **Proof assembled** — evidence that rises through the narrative. Not a proof block at the end. Proof that earns its place beat by beat.
4. **Resolution delivered** — the offer as the natural answer to the confrontation. The buyer doesn't feel sold. They feel found.

**Output:** `offer-gtm.json`

```json
{
  "problem_named": "string — in buyer language",
  "mechanism": "string — what the offer does to the world, not a feature list",
  "proof": [
    {
      "claim": "string",
      "source": "string",
      "arc_position": "string — which beat this proof belongs to"
    }
  ],
  "resolution_statement": "string — the offer as natural conclusion of the arc",
  "cta": "string — what the buyer does next",
  "cta_friction_level": "low | medium | high — calibrate to transformation gap",
  "offer_forged": "boolean"
}
```

**Gate before advancing:** `problem_named = YES` AND `proof` has at least one sourced claim per arc beat AND `offer_forged = YES`. Unsourced claims BLOCK at VERIFY-GTM regardless — surface them here first.

---

### Stage 5: FORECAST-GTM — Forecaster

**Agent role:** Outcome forecaster. The forecaster's job is to predict what the arc will produce — in terms that matter (qualified conversations, conviction moved, pipeline created), not vanity metrics (reach, impressions, likes).

**What to forecast:**
- Qualified conversations initiated (not total reach)
- Conviction moved: what % of exposed buyers are likely to shift from current_belief toward target_belief?
- Disqualification rate: what % of responses will be clearly not-ICP? (A high disqualification rate with low-friction CTAs is expected and healthy — it means the ICP filter is working.)
- Time-to-signal: how long before we know if the arc is working?

**Output:** `forecast-gtm.json`

```json
{
  "qualified_conversations_target": "integer — per week or per campaign run",
  "conviction_moved_estimate": "float 0–1 — % of exposed buyers likely to shift belief",
  "disqualification_rate_expected": "float 0–1 — healthy if ICP language is sharp",
  "time_to_signal": "string — how long before we can evaluate",
  "leading_indicators": ["string — what we watch before the lagging metric arrives"],
  "forecast_authored": "boolean"
}
```

**Gate before advancing:** `forecast_authored = YES` AND at least one `leading_indicator` set. No vanity metrics in the forecast. If reach appears as a primary KPI, WARN and ask for the conviction metric.

---

### Stage 6: VERIFY-GTM — Verifier

**Agent role:** Independent validator. Must differ from PLANFORGE-GTM and FORGE-GTM agents. Runs the Deviate quality check: claims validation, proof-rises verification, generic language scan, brand risk check.

**Deviate checks for GTM:**
- Sourced claims: every factual claim must have a source. Zero tolerance.
- Proof rises: does evidence accumulate across the arc or front-load and flatten?
- Generic language: ban list scan (leverage, disrupt, game-changing, best-in-class, synergy, cutting-edge, revolutionary, next-level, world-class).
- Offer-as-resolution: does the offer feel inevitable given the arc, or inserted?
- Brand risk: does anything in the content create reputational, legal, or relationship risk?
- ICP sharpness: is the buyer language specific enough to disqualify the wrong readers?

**Output:** `verify-gtm.json`

```json
{
  "verifier_agent_id": "string — must differ from PLANFORGE-GTM and FORGE-GTM agents",
  "deviate_score": "integer 0–100",
  "gate_pass": "boolean — true only if deviate_score ≥ 85",
  "unsourced_claims": ["string — list any found; must be empty to pass"],
  "proof_rises": "boolean",
  "generic_language_flags": ["string"],
  "offer_as_resolution": "boolean",
  "brand_risk_flags": ["string"],
  "icp_sharpness": "sharp | moderate | broad",
  "block_reason": "string | null"
}
```

**Gate before advancing:** `deviate_score ≥ 85` — HARD BLOCK. `unsourced_claims` must be empty — HARD BLOCK if any present. `proof_rises = YES` — BLOCK if false.

---

### Stage 7: EVOLVE-GTM — Memory Update

**Agent role:** System learner. Updates GTM memory with what the buyer believed before and after, what arc structure was used, and what early signals indicate about arc performance.

**Output:** `memory-gtm.json`

```json
{
  "arc_id": "string — unique ID",
  "buyer_profile_ref": "string",
  "current_belief_at_launch": "string",
  "target_belief": "string",
  "arc_structure_used": "string",
  "early_signal": "string | null — any signal received before calibration date",
  "calibration_date": "date",
  "learning_rules_triggered": ["string — any patterns that should update future arc planning"],
  "memory_updated": "boolean"
}
```

---

## Full Gate JSON

```json
{
  "buyer_named": "boolean — BLOCK if false",
  "transformation_named": "boolean — BLOCK if false",
  "problem_named_before_offer": "boolean — BLOCK if false — inciting incident must precede resolution",
  "proof_rises": "boolean — BLOCK if false — flat proof is dead arc",
  "offer_is_resolution": "boolean — BLOCK if false",
  "all_claims_sourced": "boolean — BLOCK if false — Deviate Engine blocks unsourced claims",
  "deviate_score": "integer — BLOCK if < 85",
  "proofpacket_signed": "boolean",
  "human_approved": "boolean — required before outbound send or paid amplification"
}
```

---

## DoneContract

The session is done when ALL of the following are true — not when assets are produced:

- [ ] Buyer is named — specific enough to be a real person with a real belief
- [ ] Transformation is named — current_belief → target_belief, not vague awareness
- [ ] Problem named before offer appears anywhere in the arc
- [ ] Valley is authored — the confrontation beat exists and creates real tension
- [ ] Proof rises across the arc — not front-loaded or appended
- [ ] All claims are sourced — zero unsourced factual claims
- [ ] Deviate score ≥ 85
- [ ] Offer feels inevitable given the arc, not inserted
- [ ] ProofPacket signed
- [ ] Human approved before outbound send or paid amplification
- [ ] Memory updated with buyer beliefs, arc structure, calibration date

Reach without conviction moved is noise. The studio's job is to move beliefs, not fill inboxes.

---

## Invocation

```bash
# Invoke via /gtm-run
# Required: --buyer "describe the specific buyer"
# Required: --current-belief "what they believe now"
# Required: --target-belief "what they should believe after"
# Optional: --channel email|linkedin|paid|deck|landing-page (default: auto-select by buyer)
# Optional: --stakes high|medium|low (default: medium)
#
# Example:
# /gtm-run \
#   --buyer "VP Ops at 50-200 person SaaS, currently relying on spreadsheets for capacity planning" \
#   --current-belief "Our spreadsheet process is annoying but it works well enough" \
#   --target-belief "The spreadsheet is costing us real money and there's a better way" \
#   --channel email \
#   --stakes medium
#
# The harness blocks at any failed gate and surfaces the exact reason.
# Human approval fires before any outbound send or paid amplification.
```
