# LinkedIn Studio — Full Operational Harness
**AUTHORED EXPERIENCE OPERATIONAL CARD v2**
**Core Philosophy: The Felt Transformation IS the Product. The Artifact Is Only the Vehicle.**

> The transformation is: *reader's current belief → reader's target belief*, authored in public, in front of the audience the reader trusts.
> Not "a post was published." Not "engagement happened."
> The ideal reader leaves the post holding a new frame they didn't have before — one that makes working with you feel obvious.
> If qualified DMs don't come, the studio failed — regardless of impressions.

---

## What This Studio Produces

**Entry state:** Ideal reader holds a belief that keeps them from seeing your value clearly. ("Vendors like this are all the same." "This problem is hard but manageable." "I'm not ready yet.")
**Exit state:** Ideal reader holds a new frame. Not persuaded by argument — convinced by a sequence of evidence that shifted something real.

The post (or 20-day arc of posts) is the vehicle. The belief-shift is the product. LinkedIn is the medium — a medium that rewards resonance, punishes safe opinions, and amplifies the posts that make people feel *seen*.

The studio authors the shift first, then writes the post around it.

---

## The 6-Stage Archon Harness

```yaml
# LINKEDIN STUDIO — ARCHON HARNESS v2
# Stage flow:
#   ESC-LI → SPECTRA-LI → PLANFORGE-LI → FLOWFRAME-LI
#   → VERIFY-LI → EVOLVE-LI
#
# Hard rule: Belief-shift must be named before a single word of copy is written.
# Hard rule: Arc must contain a valley — the rupture beat that creates earned tension.
# Hard rule: First comment must be drafted before post is considered done.
# Hard rule: VERIFY-LI agent must differ from PLANFORGE-LI and FLOWFRAME-LI agents.
# Hard rule: JEPA energy gate must pass — no post advances with a hard block.
```

---

### Stage 1: ESC-LI — Screenwriter (Intake)

**Agent role:** Belief-shift architect. Names what the post is actually trying to do before any hook line is written. The screenwriter's job: convert "I want to post about X" into a named from-belief → to-belief transformation that has a specific ideal reader.

**What the Screenwriter produces:**
- From-belief: what the ideal reader believes right now
- To-belief: what they should believe after reading — not what you want them to do, what you want them to think
- Ideal reader profile: role, context, what a day in their life looks like when the from-belief is live
- Arc structure intent: what shape does the shift need to take? (discovery arc, reversal arc, confession arc, thesis arc, evidence arc)
- Tone calibration: how does this reader receive information? (Direct challenge / Empathetic witness / Unexpected peer / Demonstrated competence)

**Output:** `intake-li.json`

```json
{
  "from_belief": "string — what the ideal reader believes right now",
  "to_belief": "string — what they should believe after reading",
  "ideal_reader": {
    "role": "string",
    "context": "string",
    "day_in_life": "string — what life looks like when from_belief is active"
  },
  "arc_structure": "discovery | reversal | confession | thesis | evidence",
  "tone": "direct_challenge | empathetic_witness | unexpected_peer | demonstrated_competence",
  "arc_position_in_20_day_plan": "standalone | day-N-of-20",
  "belief_shift_named": "boolean"
}
```

**Gate before advancing:** `belief_shift_named = YES` AND both `from_belief` and `to_belief` set — BLOCK if either missing. A post with no named belief-shift is content. Content fills feeds. It doesn't move people.

---

### Stage 2: SPECTRA-LI — Researcher

**Agent role:** Audience and competitive intelligence. Before the arc is authored, SPECTRA maps what the reader already encounters in their feed — what's being said, what's being ignored, and what specific proof sources can make the belief-shift credible.

**Research areas:**
- Competing posts: what are people in this space saying about the from-belief? What's the prevailing narrative?
- Contrarian signals: what does the data say that contradicts the comfortable narrative? (This is often where the rupture comes from.)
- Proof sources: what specific data, case study, story, or outcome can make the to-belief land with weight?
- Reader language: what words and phrases does the ideal reader use to describe this problem? (Mine this from comments, reviews, and community posts.)
- First-comment strategy: what comment, seeded by us in the first 30-60 minutes, directs the conversation toward belief-shift rather than debate?

**Output:** `research-li.json`

```json
{
  "prevailing_narrative": "string — the comfortable story most posts in this space tell",
  "contrarian_signal": "string — what's true that most posts don't say",
  "proof_sources": [
    {
      "claim": "string",
      "source": "string",
      "strength": "strong | moderate | weak",
      "specificity": "concrete | general"
    }
  ],
  "reader_language": ["string — verbatim phrases from the target audience"],
  "first_comment_draft": "string — the comment we post in the first hour",
  "first_comment_intent": "string — what this comment is designed to direct",
  "research_complete": "boolean"
}
```

**Gate before advancing:** `research_complete = YES` AND `first_comment_draft` is authored — BLOCK if first comment is missing. A post without a seeded first comment hands the conversation to whoever gets there first.

---

### Stage 3: PLANFORGE-LI — Director (Arc Architecture)

**Agent role:** Conviction arc planner. Structures the post (or 20-day arc) beat by beat before a word of copy is written. The director's job: place the valley deliberately, not accidentally.

**The 5-beat LinkedIn Arc:**

| Beat | Function | What the Reader Feels |
|---|---|---|
| **Hook** | Stop the scroll — not with clickbait, with a specific true thing the reader recognizes | "That's me / That's real" |
| **Rupture** | Introduce the tension that cracks the from-belief — a counter-example, a data point, a confession, a reversal | Discomfort, curiosity, "wait" |
| **Reframe** | Offer the new lens — not a solution yet, a new way of seeing the problem | "I hadn't thought of it that way" |
| **Proof** | Evidence that earns the to-belief — specific, sourced, accumulating | Rising confidence, "yes, and" |
| **CTA** | The natural next step — calibrated to the transformation gap, not the engagement goal | Motivated next action |

**The valley = the Rupture beat.** This is the authored confrontation. The place where the from-belief is directly challenged. It cannot be gentle. If the reader isn't mildly uncomfortable at the Rupture beat, the arc is flat.

**Flat arc vs. authored arc:**
- Flat: Hook → list of reasons → CTA. The reader agrees with everything and does nothing.
- Authored: Hook → Rupture → Reframe → Proof → CTA. The reader was challenged, then earned the resolution.

**Output:** `arc-plan-li.json`

```json
{
  "beats": [
    {
      "beat": "Hook | Rupture | Reframe | Proof | CTA",
      "job": "string — what this beat must accomplish",
      "reader_emotion": "string — what the reader feels at this beat",
      "proof_source_ref": "string | null — which proof source supports this beat",
      "line_budget": "integer — approximate line count for this beat"
    }
  ],
  "valley_beat": "string — which beat is the deliberate valley (must be Rupture)",
  "valley_authored": "boolean — true only if Rupture is intentionally uncomfortable",
  "arc_length": "short (≤8 lines) | medium (8-15 lines) | long (15+ lines)",
  "20_day_arc_position": "standalone | day-N — which arc beat this post is in the larger sequence"
}
```

**Gate before advancing:** `valley_authored = YES` — BLOCK if false. An arc with a gentle Rupture is not an authored arc — it's a list. BLOCK and demand the tension.

---

### Stage 4: FLOWFRAME-LI — Writer

**Agent role:** Copy writer. Takes the arc plan and writes 3-5 candidate posts. Each candidate follows the planned beats. Each is scored immediately on the JEPA energy gate before advancing to VERIFY.

**Writing rules:**
- Line 1 (Hook) cannot be a question or a generic observation. It must be a specific true statement that the ideal reader recognizes instantly.
- No "I'm going to share..." or "Here's what I learned..." — start in the action.
- Short lines. LinkedIn rewards white space. 1-3 words per line at beats where you want the reader to slow down.
- The CTA does NOT ask for likes or shares. It asks for the thing the belief-shift makes natural: a question, a conversation, a reply, a link click.
- First comment is written alongside the post, not after.

**JEPA Energy Gate (run per candidate post before advancing):**

```
JEPA Energy Gate Formula:

E_stage = max(
  E_credibility,   // energy required to support factual claims
  E_virality,      // energy required for resharing impulse
  E_audience_fit   // penalty for wrong-audience amplification
)

Advance iff: E_stage ≤ θ (calibrated threshold) AND no hard blocks active

Hard Blocks (E = ∞ — automatic BLOCK regardless of score):
  - Unsourced factual claims (any claim that sounds like data but has no citation)
  - Brand-reputation risk (anything that could reasonably damage Mike's standing)
  - 0σ median post (the post sounds exactly like the median LinkedIn post in this category)
  - Valley missing or fake (the Rupture beat is there in structure but creates no tension)
```

**Scoring rubric (0–100 per candidate):**

| Dimension | Weight | What earns points |
|---|---|---|
| Hook specificity | 20 | Specific true statement > vague observation |
| Valley tension | 25 | Discomfort created, not avoided |
| Proof specificity | 20 | Named sources, numbers, outcomes > general claims |
| Belief-shift visible | 25 | Reader clearly moves from A to B |
| CTA calibration | 10 | Matches transformation gap, not engagement goals |

**Output:** `posts-li.json`

```json
{
  "candidates": [
    {
      "id": "POST-1",
      "body": "string — full post text",
      "first_comment": "string",
      "jepa_score": "integer 0–100",
      "jepa_hard_blocks": ["string | none"],
      "belief_shift_delivered": "boolean",
      "valley_tension_present": "boolean"
    }
  ],
  "recommended_candidate": "POST-X — the one with highest JEPA score and no hard blocks"
}
```

**Gate before advancing:** `recommended_candidate` must have `jepa_score ≥ 70` AND `jepa_hard_blocks = []` AND `valley_tension_present = YES`. If no candidate passes, re-write — do not advance to VERIFY with a blocked candidate.

---

### Stage 5: VERIFY-LI — Verifier

**Agent role:** Independent validator. Must differ from PLANFORGE-LI and FLOWFRAME-LI agents. Runs the full Deviate check plus LinkedIn-specific quality gates.

**Deviate checks for LinkedIn:**
- Generic language ban: scroll the post for banned terms (leverage, disrupt, game-changing, thought leader, best-in-class, next-level, cutting-edge, world-class, revolutionary, synergy, crushing it). Each one found = score deduction.
- Anti-generic force: on a 0–100 scale, how much does this post sound like it could only come from Mike specifically? (The ideal: a reader who knows Mike reads this and says "that's so him.")
- Unsourced claims: any factual claim without a traceable source = hard block.
- Brand risk: any content that could be screenshot + misrepresented = flag.
- First comment: is it drafted and does it direct the conversation meaningfully?
- Belief-shift verifiable: can an external reader articulate the from_belief and to_belief after reading?

**Output:** `verify-li.json`

```json
{
  "verifier_agent_id": "string — must differ from PLANFORGE-LI and FLOWFRAME-LI",
  "deviate_score": "integer 0–100",
  "gate_pass": "boolean — true only if deviate_score ≥ 85",
  "anti_generic_force": "integer 0–100 — BLOCK if < 85",
  "generic_language_flags": ["string"],
  "unsourced_claims": ["string — must be empty"],
  "brand_risk_flags": ["string"],
  "first_comment_present": "boolean",
  "belief_shift_externally_legible": "boolean",
  "zero_hard_blocks": "boolean",
  "approved_post_id": "string | null",
  "block_reason": "string | null"
}
```

**Gate to ship:** `deviate_score ≥ 85` AND `anti_generic_force ≥ 85` AND `zero_hard_blocks = YES` AND `first_comment_present = YES` — BLOCK if any fail. Human approval required before posting to Mike's actual feed.

---

### Stage 6: EVOLVE-LI — Memory Update

**Agent role:** System learner. Updates the 20-day arc state, records belief-shift performance data, and triggers learning rule updates based on observed patterns.

**Performance learning rules (apply when signal is available):**

| Signal | Learning Rule |
|---|---|
| High saves + low comments | Arc landed but didn't create conversation — add forced-choice tension to next post |
| High reach + low qualified DMs | ICP language is too broad — sharpen targeting language in next arc |
| High comments but wrong audience | Valley was too broad — make Rupture more ICP-specific |
| DMs from ICP + "I felt seen" responses | Arc worked — extract the frame and repeat the structure |
| Low engagement across all dimensions | Hook failed to stop the right scroll — test 3 alternate Hook variants |

**Output:** `memory-li.json`

```json
{
  "arc_id": "string",
  "post_id": "string",
  "from_belief": "string",
  "to_belief": "string",
  "arc_day": "integer | null — position in 20-day sequence if applicable",
  "performance_signal": "string | null — early signal if available",
  "learning_rules_triggered": ["string"],
  "next_arc_adjustment": "string | null",
  "arc_state_updated": "boolean"
}
```

---

## Full Gate JSON

```json
{
  "belief_shift_named": "boolean — BLOCK if false",
  "arc_has_valley": "boolean — BLOCK if false — no valley = flat = dead",
  "conversation_engineered": "boolean — first comment drafted; BLOCK if false",
  "energy_score_leq_theta": "boolean — BLOCK if JEPA hard blocks present",
  "anti_generic_force_geq_85": "boolean — BLOCK if false",
  "zero_hard_blocks": "boolean — BLOCK if false",
  "deviate_score": "integer — BLOCK if < 85",
  "proofpacket_signed": "boolean",
  "human_approved": "boolean — required before posting to live feed"
}
```

---

## DoneContract

The session is done when ALL of the following are true — not when a post draft exists:

- [ ] Belief-shift is named — from_belief AND to_belief, specific enough to be falsifiable
- [ ] Valley is authored — the Rupture beat creates genuine tension, not surface discomfort
- [ ] First comment is drafted and its conversational intent is named
- [ ] JEPA hard blocks are cleared — zero unsourced claims, no brand risk, not a median post
- [ ] Anti-generic force ≥ 85 — the post sounds like it could only come from Mike
- [ ] Deviate score ≥ 85
- [ ] ProofPacket signed
- [ ] Human approved before posting to live feed
- [ ] Memory updated with arc state, belief frame, calibration intent

A post that gets likes from the wrong audience failed. The studio's job is to move the right reader's belief — not to maximize engagement from anyone who happens to scroll past.

---

## Invocation

```bash
# Invoke via /linkedin-run
# Required: --from-belief "what the ideal reader believes now"
# Required: --to-belief "what they should believe after reading"
# Optional: --reader "describe the ideal reader" (default: uses ICP from project memory)
# Optional: --arc-structure discovery|reversal|confession|thesis|evidence (default: auto)
# Optional: --arc-position standalone|day-N (default: standalone)
#
# Example:
# /linkedin-run \
#   --from-belief "AI tools are a nice-to-have for our ops team" \
#   --to-belief "Not having AI ops tooling is a competitive disadvantage that compounds monthly" \
#   --reader "COO at 100-500 person company, running ops on tribal knowledge + spreadsheets" \
#   --arc-structure reversal \
#   --arc-position day-3-of-20
#
# JEPA energy gate runs automatically per candidate.
# Human approval fires before any post reaches Mike's live feed.
```
