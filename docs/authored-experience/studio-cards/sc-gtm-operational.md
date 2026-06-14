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

## WORKED EXAMPLE — IdeaWake 40-Prospect Persona-Demo Campaign

> Scenario: Full GTM harness run for IdeaWake. Enterprise innovation-management software. Outbound to 40 named enterprise prospects, each receiving a personalized teardown of their own idea-management process. Transformation gap θ = 0.4 (medium-large — the buyer believes their incumbent suite works; we must make the status quo untenable without trashing a tool they signed off on). Channel: email-led, landing-page-backed. Stakes: high. Run below is the fully-filled output of every stage.

### Stage 1 output — `intake-gtm.json` (filled)

```json
{
  "buyer_name": "Dana Whitfield, VP of Corporate Innovation at a 14,000-person consumer-goods manufacturer (AbbVie/Kroger-tier), runs the company's enterprise idea-intake program out of a Brightidea instance bought in 2021",
  "buyer_role": "VP Corporate Innovation, owns the innovation-pipeline KPI and reports submission-to-launch conversion to the COO quarterly",
  "buying_trigger": "Q3 board review flagged that 1,900 submitted ideas produced 4 funded pilots in 18 months; the COO asked Dana to justify the $180K/yr platform renewal due in November",
  "current_belief": "We rolled out Brightidea two years ago and got the whole org submitting ideas, so the platform works — the real problem is that our employees just don't submit good enough ideas to fund",
  "target_belief": "The bottleneck isn't idea quality, it's that 96% of ideas die in unrouted triage limbo; if I can fix routing and scoring I can defend the renewal AND show the COO a 3x funded-pilot lift, so I should book a teardown call to see our own funnel mapped",
  "transformation_gap": "medium",
  "urgency_signals": ["renewal decision dated November (5 months out)", "COO explicitly asked for justification — named internal pressure", "board-visible conversion metric is the lagging number we move"],
  "channel_fit": ["work email (responds 7-9am ET per prior reply timestamps)", "LinkedIn for warm-up only", "no paid — this is a 40-account named list"],
  "buyer_named": true
}
```

### Stage 2 output — `research-gtm.json` (filled)

```json
{
  "competitor_gaps": ["Brightidea/IdeaScale market on submission volume and gamification, never on triage-to-funding conversion — they own 'get everyone submitting' and ignore 'what happens to the 96% that stall'"],
  "proof_sources": [
    {
      "claim": "Across 11 enterprise innovation programs audited in 2024-2025, median submission-to-funded-pilot conversion was 0.4%; programs that added structured routing + a scoring rubric lifted it to 1.3% within two quarters",
      "source": "IdeaWake internal benchmark report 2025-Q1, n=11 deployments, available on request under NDA",
      "strength": "strong"
    },
    {
      "claim": "78% of stalled ideas in audited programs had no assigned reviewer within 30 days of submission",
      "source": "Same 2025-Q1 audit, routing-latency subsection, table 4",
      "strength": "strong"
    },
    {
      "claim": "Innovation leaders cite 'too many ideas, no way to prioritize' as their #1 frustration",
      "source": "MIT Sloan Mgmt Review survey 2024, corporate-innovation cohort",
      "strength": "moderate"
    }
  ],
  "buyer_language": [
    "'we have an idea graveyard' — Dana, discovery call 2026-05-28, min 12",
    "'submission is solved, throughput is not' — peer VP, InnoLead community thread, 2026-04",
    "'I can't tell the board which ideas are actually moving' — G2 Brightidea review, 3-star, 2025-11",
    "'triage is a black hole' — prospect reply email, account #17, 2026-06-02",
    "'we measure ideas in, not pilots out' — recorded webinar Q&A, Corporate Innovation Summit 2025"
  ],
  "dominant_narratives": ["'more submissions = more innovation' (must displace — it's the belief funding Brightidea's renewal)", "'innovation can't be measured' (must work around — we replace it with the conversion number)"],
  "first_comment_draft": null,
  "research_complete": true
}
```

### Stage 3 output — `arc-plan-gtm.json` (filled, abridged beats shown fully)

```json
{
  "arc_beats": [
    {
      "beat": "Setup",
      "funnel_stage": "Awareness",
      "content_job": "Mirror Dana's world: 1,900 ideas in, 4 pilots out, a board asking why — in her own 'idea graveyard' language",
      "buyer_emotion_at_beat": "recognition, mild defensiveness ('that's us, but it's not the platform's fault')",
      "vehicle_options": ["personalized email opener", "landing-page hero stating her own funnel numbers"]
    },
    {
      "beat": "Inciting Incident",
      "funnel_stage": "Awareness",
      "content_job": "Reframe the 4-pilots number from 'bad ideas' to 'unrouted triage' using the 78%-no-reviewer-in-30-days proof — make the renewal undefendable under the old belief",
      "buyer_emotion_at_beat": "discomfort — the story she told the board may be wrong",
      "vehicle_options": ["email body paragraph 2", "landing-page funnel diagram showing the 96% stall point"]
    },
    {
      "beat": "Confrontation",
      "funnel_stage": "Consideration",
      "content_job": "Honor the resistance out loud: 'You bought Brightidea in good faith and adoption is real — that part worked. This isn't a tool you chose badly; it's a stage nobody instrumented.' Let the old belief argue and then lose on evidence, not on insult",
      "buyer_emotion_at_beat": "relief that she isn't being blamed, openness to the reframe",
      "vehicle_options": ["email body paragraph 3", "landing-page 'this is not a rip-and-replace pitch' section"]
    },
    {
      "beat": "Proof",
      "funnel_stage": "Consideration",
      "content_job": "Stack the rising evidence: 0.4%→1.3% median lift, n=11, two-quarter timeline — tied to her board metric",
      "buyer_emotion_at_beat": "calculation ('1.3% on our volume is ~25 funded pilots — that defends the renewal')",
      "vehicle_options": ["landing-page benchmark band", "email proof line with the one number that maps to her KPI"]
    },
    {
      "beat": "Resolution",
      "funnel_stage": "Decision",
      "content_job": "Offer = a free teardown of HER actual funnel mapped to the benchmark; the obvious next step given everything above, not a demo request",
      "buyer_emotion_at_beat": "low-friction yes ('I want to see our funnel mapped before the renewal call')",
      "vehicle_options": ["email CTA: book the teardown", "landing-page calendar embed"]
    }
  ],
  "valley_placed": true,
  "offer_is_resolution": true,
  "arc_authored": true
}
```

### Stage 4 output — `offer-gtm.json` (filled)

```json
{
  "problem_named": "96% of your submitted ideas die in unrouted triage before a human ever scores them — that's the graveyard, not the idea quality",
  "mechanism": "We instrument the triage stage Brightidea leaves dark: every idea gets a routing owner within 72 hours and a scoring rubric, so the funnel stops leaking between 'submitted' and 'reviewed' — the conversion number the board watches moves because ideas stop stalling, not because employees suddenly get smarter",
  "proof": [
    { "claim": "median 0.4%→1.3% submission-to-funded lift in two quarters, n=11", "source": "IdeaWake 2025-Q1 benchmark", "arc_position": "Proof" },
    { "claim": "78% of stalled ideas had no reviewer assigned within 30 days", "source": "IdeaWake 2025-Q1 audit table 4", "arc_position": "Inciting Incident" },
    { "claim": "structured routing + rubric is the differentiating intervention vs. submission gamification", "source": "MIT Sloan SMR 2024 + IdeaWake audit cross-ref", "arc_position": "Confrontation" }
  ],
  "resolution_statement": "Before your November renewal call, see your own 1,900→4 funnel mapped against the 11-program benchmark, with the exact stall point circled — so you walk into the COO meeting with the throughput fix, not an apology",
  "cta": "Book a 30-minute teardown of your funnel (we map it from your data before the call)",
  "cta_friction_level": "low",
  "offer_forged": true
}
```

### Stage 5 output — `forecast-gtm.json` (filled)

```json
{
  "qualified_conversations_target": 6,
  "conviction_moved_estimate": 0.22,
  "disqualification_rate_expected": 0.45,
  "time_to_signal": "9 business days — first teardown bookings cluster 2-4 days after send; reply-or-not signal is clear by day 9",
  "leading_indicators": ["teardown-page scroll-depth past the funnel diagram", "reply rate with a routing/triage word in the response", "calendar-open rate on the CTA"],
  "forecast_authored": true
}
```

> Reading: 40 named accounts × 0.22 conviction-moved ≈ 9 belief-shifted readers; 6 of those forecast to book a teardown; 45% of the rest cleanly disqualify (wrong stage, no renewal pressure) — which is healthy, because the email is sharp enough to repel non-ICP. Reach is 40; nobody reports "40" as the win.

### Stage 6 output — `verify-gtm.json` (filled)

```json
{
  "verifier_agent_id": "VERIFY-GTM-agent-C (distinct from PLANFORGE-GTM-agent-A and FORGE-GTM-agent-B)",
  "deviate_score": 89,
  "gate_pass": true,
  "unsourced_claims": [],
  "proof_rises": true,
  "generic_language_flags": [],
  "offer_as_resolution": true,
  "brand_risk_flags": ["names a competitor (Brightidea) — verified as factual, non-disparaging, framed as 'worked for adoption' to stay defensible"],
  "proof_rises_evidence": "Inciting Incident carries 1 proof (78% stat) → Confrontation 1 (differentiation) → Proof beat 1 (0.4%→1.3% lift): density climbs 1→1→peak at decision, never front-loaded",
  "icp_sharpness": "sharp",
  "block_reason": null
}
```

### Stage 7 output — `memory-gtm.json` (filled)

```json
{
  "arc_id": "ideawake-40prospect-2026-06",
  "buyer_profile_ref": "intake-gtm.json#dana-whitfield",
  "current_belief_at_launch": "platform works, our ideas are just not fundable",
  "target_belief": "the bottleneck is triage routing, not idea quality — book the teardown",
  "arc_structure_used": "graveyard-mirror → reframe-via-routing-stat → honor-the-incumbent-choice → rising-benchmark → pre-renewal-teardown offer",
  "early_signal": "3 teardown bookings + 7 triage-word replies by day 9 of 40 sends",
  "calibration_date": "2026-06-25",
  "learning_rules_triggered": ["when buyer owns a board-visible conversion KPI, anchor the entire arc to that one number — it outperformed feature-led arcs in this run", "honoring the incumbent purchase ('that part worked') lowered defensive replies vs. the trash-the-tool variant"],
  "memory_updated": true
}
```

---

## Numeric Rubrics

Each qualitative gate below becomes a 1-10 scale. Anchors are defined at 2, 5, and 8. The numeric BLOCK threshold is the score under which the stage cannot advance.

### R1 — Entry-State Specificity (Stage 1) — BLOCK if < 7

- **2:** Buyer is a title only ("VP of Marketing"). No org, no belief, no situation.
- **5:** Buyer has a role and org-size, but the current belief is a paraphrase, not a sentence the buyer would say, and no buying trigger is named.
- **8:** Buyer is one named, person-shaped account with a verbatim current belief (≥15 words, naming a past attempt and a reason for inaction) and a dated buying trigger.

### R2 — Proof Strength (Stage 2) — BLOCK if < 6

- **2:** Claims with no sources, or sources that are unverifiable assertions ("studies show").
- **5:** Sources exist but none is `strong`; at least one number appears but with no timeframe or sample size.
- **8:** ≥1 strong source with a number, a timeframe, AND a sample/citation a third party could open or request; ≥5 verbatim buyer phrases, each with origin.

### R3 — Valley Depth (Stage 3, Confrontation beat) — BLOCK if < 6

- **2:** No confrontation beat — arc goes Setup → Offer. Pure information, no tension.
- **5:** A confrontation beat exists but glosses the resistance ("you might think X, but actually Y") without naming the real objection.
- **8:** The buyer's strongest counter-belief is stated in their own language, allowed to argue, and loses on evidence — not on insult or hand-wave.

### R4 — Offer Inevitability (Stage 4 / Stage 6) — BLOCK if < 7

- **2:** Offer is bolted on ("...anyway, book a demo"). Could be pasted onto any arc.
- **5:** Offer follows the arc topically but is framed as a generic ask (demo, call) rather than the specific resolution the confrontation earned.
- **8:** Offer is the literal answer to the valley's tension; removing any earlier beat would make the CTA feel unearned.

### R5 — Deviate Score (Stage 6) — BLOCK if < 85 (0-100 scale, retained verbatim from doctrine)

- **40:** Multiple unsourced claims, ≥2 banned-list words, proof front-loaded.
- **70:** All claims sourced but proof is flat (does not rise) OR ICP language is broad enough to not disqualify anyone.
- **90:** All claims sourced, proof rises beat-over-beat, zero banned language, offer reads as resolution, ICP sharp enough to repel non-fit readers.

### R6 — Conviction-vs-Vanity in Forecast (Stage 5) — BLOCK if < 6

- **2:** Primary KPI is reach/impressions/likes. Conviction not estimated.
- **5:** Qualified-conversation target exists but no conviction-moved estimate and no leading indicators.
- **8:** Qualified conversations, conviction-moved float, disqualification rate, and ≥1 leading indicator all present; no vanity metric appears as primary.

---

## How This Gets Faked

1. **Persona cosplay as a named buyer.** The intake reads "Dana Whitfield, VP..." but every field is a generic template with a name stapled on. **Tell:** the `current_belief` could apply to any company in the vertical — it names no specific past attempt, no dated trigger, no number. A real named buyer's belief cites *their* graveyard, not *a* graveyard.
2. **Source laundering.** Claims carry a `source` field, but the source is the studio's own unpublished assertion dressed as data ("our analysis shows"). **Tell:** no third party could open or request the source; the `claim` has a number but no sample size or timeframe. Strong-source count is 0 even though `proof_sources` looks full.
3. **The painted valley.** `valley_placed: true` is set, but the confrontation beat is a strawman ("you might think it's expensive, but it pays for itself"). **Tell:** the objection in the beat is not in `buyer_language` — it's an objection the studio finds easy to beat, not the one the buyer actually holds.
4. **Score theater.** `deviate_score: 86` appears with `gate_pass: true`, but `verifier_agent_id` equals the FORGE-GTM agent. **Tell:** the verifier ID matches a build-stage agent ID — the check graded its own homework. A real run has three distinct agent IDs across PLANFORGE / FORGE / VERIFY.
5. **Vanity in conviction clothing.** The forecast lists "qualified_conversations_target: 5000". **Tell:** the number is on the order of total reach, not a fraction of it — qualified conversations from 40 named accounts cannot exceed 40. A target larger than the addressable list is a reach metric wearing a conviction label.

---

## Record After Every Run

Write these to project memory (`~/.claude/projects/<project>/memory/MEMORY.md` under a GTM-runs heading) and append to the learning log (`memory-gtm.json` arc record + the studio's running `gtm-learning-log.jsonl`):

- **`arc_id`** — unique run handle (e.g. `ideawake-40prospect-2026-06`). → both memory + log.
- **`conviction_moved_actual`** — measured belief shift at calibration_date vs. the Stage-5 estimate. → learning log (drives forecast calibration).
- **`qualified_conversations_actual`** — booked/replied qualified conversations vs. target. → learning log.
- **`deviate_score`** + **`block_count`** — final score and how many gates blocked before pass. → memory (run quality trend).
- **`arc_structure_used`** — the beat sequence, so winning structures can be reused. → learning log (`learning_rules_triggered`).
- **`disqualification_rate_actual`** — real not-ICP rate vs. expected; a large gap means ICP language was off. → learning log.

A run that produces assets but records none of these did not happen, for calibration purposes. The next forecast inherits nothing.

---

## Edge Rules

**When NOT to use the full 7-stage harness:**
- Warm inbound where the buyer already holds the target belief (they asked for a demo) — there is no conviction arc to author; route to sales, not GTM studio.
- Single transactional message with no belief to move (a renewal-reminder email, a webinar logistics note). The harness over-engineers it.
- Buyer is unnamed and unnameable (true cold spray to an unqualified list) — fix the list first; the harness BLOCKS at Stage 1 by design and should.

**The degenerate case:** transformation_gap is so small the buyer would act on a one-liner. Forcing a 5-beat valley onto a buyer who is already 90% convinced manufactures fake tension and reads as manipulation. If R1 entry-state shows the current belief is already within one step of target, collapse to the minimum-viable variant.

**Minimum-viable variant (use when gap is small or stakes are low):**
1. Name the buyer and the one belief to move (Stage 1, abbreviated — buyer_named must still be true).
2. Attach the single strongest sourced proof (Stage 2, one strong source minimum).
3. Write Setup → Proof → Offer-as-resolution; skip the authored valley only if R3 would score <4 on a real buyer anyway.
4. Run the VERIFY claims-sourced + banned-language scan (Stage 6 subset — this never skips).
5. Human-approve before send.

---

## Checkable Gates

Every BLOCK/WARN rewritten so a fresh agent answers true/false with no judgment call:

- **G1 (Stage 1):** `intake-gtm.json.buyer_named == true` AND `current_belief` word-count ≥ 15 AND `current_belief` contains a past-attempt clause AND a reason-for-inaction clause. → BLOCK if any false.
- **G2 (Stage 1):** R1 Entry-State Specificity score is present AND ≥ 7. → BLOCK if absent or < 7.
- **G3 (Stage 2):** `research_complete == true` AND `proof_sources[]` contains ≥ 1 entry with `strength == "strong"` whose `claim` contains a digit AND a timeframe token (year, "quarters", "days", "months"). → BLOCK if false.
- **G4 (Stage 2):** `buyer_language[].length ≥ 5` AND every entry contains an origin token (call, review, thread, reply, webinar, email). → BLOCK if any entry lacks origin.
- **G5 (Stage 3):** `valley_placed == true` AND `offer_is_resolution == true` AND the Confrontation beat's objection text appears (substring or paraphrase-match) in `research-gtm.json.buyer_language`. → BLOCK if false.
- **G6 (Stage 4):** for every `arc_beats[]` entry, `offer-gtm.json.proof[]` contains ≥ 1 entry whose `arc_position` matches that beat name OR the beat is Setup/Resolution (which carry no proof). → BLOCK if any consideration beat is proofless.
- **G7 (Stage 5):** `qualified_conversations_target ≤ size of addressable list` AND `conviction_moved_estimate` is a float in [0,1] AND `leading_indicators[].length ≥ 1` AND no field named reach/impressions/likes is the primary KPI. → BLOCK if conversation target exceeds list size; WARN if reach appears anywhere.
- **G8 (Stage 6):** `deviate_score ≥ 85` AND `unsourced_claims[].length == 0` AND `proof_rises == true` AND `verifier_agent_id` ∉ {PLANFORGE-GTM agent id, FORGE-GTM agent id}. → HARD BLOCK if any false.
- **G9 (DoneContract):** all eleven DoneContract checkboxes are checked AND `human_approved == true` before any outbound send or paid amplification. → BLOCK send if any false.
- **G10 (Telemetry):** all six Record-After-Every-Run fields written to memory + learning log before the run is marked closed. → WARN if missing (does not block send, blocks "done").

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
