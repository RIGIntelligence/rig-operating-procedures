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

## WORKED EXAMPLE — One Complete Run

**Scenario:** Full LinkedIn harness run on the belief shift *"AI coding agents are autocomplete"* → *"ungoverned agents ship garbage; governed agent fleets ship products."* Every field below is filled with the actual content a real run produced. No placeholders.

### Stage 1 output — `intake-li.json`

```json
{
  "from_belief": "AI coding agents are fancy autocomplete — they save keystrokes but a senior engineer still has to do the real work.",
  "to_belief": "An ungoverned agent ships plausible-looking garbage at scale; a governed fleet — with gates, proof artifacts, and a human approval step — ships actual products. The variable that matters is governance, not the model.",
  "ideal_reader": {
    "role": "VP Engineering or technical co-founder at a 20-80 person product company",
    "context": "Team is piloting Copilot/Cursor, leadership is asking 'are we using AI enough,' and two recent agent-written PRs caused a production incident.",
    "day_in_life": "Spends afternoons reviewing AI-generated PRs that look right and pass the eye test, then re-reviewing them after a Friday rollback. Quietly suspects the tooling is net-negative but can't say that out loud."
  },
  "arc_structure": "reversal",
  "tone": "demonstrated_competence",
  "arc_position_in_20_day_plan": "day-7-of-20",
  "belief_shift_named": true
}
```

### Stage 2 output — `research-li.json`

```json
{
  "prevailing_narrative": "AI agents are a 10x productivity multiplier — point them at a ticket and they ship. The only debate is which model is smartest.",
  "contrarian_signal": "Across our own 100+ production agent runs, raw agent output without a governance layer had a 41% rework rate; with gated runs (compile gate + proof artifact + human approval) rework dropped to 6%. The model was identical. Governance, not intelligence, moved the number.",
  "proof_sources": [
    {
      "claim": "Ungoverned agent runs had 41% rework rate vs 6% governed, same model.",
      "source": "RIG internal run log, 112 agent missions, Jan-May 2026",
      "strength": "strong",
      "specificity": "concrete"
    },
    {
      "claim": "Two of three production incidents last quarter traced to AI-written PRs that passed visual review but failed an integration path no one ran.",
      "source": "RIG incident retros Q1 2026",
      "strength": "moderate",
      "specificity": "concrete"
    }
  ],
  "reader_language": [
    "it looks right",
    "passes the eye test",
    "we rolled it back Friday",
    "are we using AI enough",
    "net-negative"
  ],
  "first_comment_draft": "The 41% number surprised people, so the breakdown: rework = any PR that needed a second full pass after merge-readiness was claimed. Ungoverned runs: 46/112. Governed (compile gate + proof artifact + typed human approval): 7/112. Same model, same prompts. The only delta was the gate chain. Happy to share what's in the gate chain if useful.",
  "first_comment_intent": "Pre-empt the inevitable 'source?' skeptic by front-loading the methodology, and steer the thread toward 'what's in the gate chain' (a conversation that qualifies the ICP) instead of 'which model do you use' (a conversation that attracts the wrong crowd).",
  "research_complete": true
}
```

### Stage 3 output — `arc-plan-li.json`

```json
{
  "beats": [
    {
      "beat": "Hook",
      "job": "Name the reader's private suspicion out loud so they feel caught.",
      "reader_emotion": "That's me — I rolled one back Friday.",
      "proof_source_ref": null,
      "line_budget": 2
    },
    {
      "beat": "Rupture",
      "job": "Break the 'smarter model = better output' assumption with the 41%-vs-6% number, same model.",
      "reader_emotion": "Wait — governance, not the model?",
      "proof_source_ref": "RIG internal run log, 112 agent missions",
      "line_budget": 4
    },
    {
      "beat": "Reframe",
      "job": "Reposition the problem from 'pick a smarter agent' to 'build a governed fleet.'",
      "reader_emotion": "I've been optimizing the wrong variable.",
      "proof_source_ref": null,
      "line_budget": 3
    },
    {
      "beat": "Proof",
      "job": "Show the gate chain that produced the 6% — compile gate, proof artifact, typed human approval.",
      "reader_emotion": "This is concrete, not a slogan.",
      "proof_source_ref": "RIG incident retros Q1 2026",
      "line_budget": 4
    },
    {
      "beat": "CTA",
      "job": "Invite the reader to compare their own rework rate — a question, not a pitch.",
      "reader_emotion": "I want to know my number.",
      "proof_source_ref": null,
      "line_budget": 2
    }
  ],
  "valley_beat": "Rupture",
  "valley_authored": true,
  "arc_length": "medium (8-15 lines)",
  "20_day_arc_position": "day-7 — the reversal post that re-anchors the week from 'which model' to 'governance'"
}
```

### Stage 4 output — `posts-li.json` (recommended candidate, full text)

```json
{
  "candidates": [
    {
      "id": "POST-3",
      "body": "You rolled back an AI-written PR last week. It looked right. It passed the eye test. It still broke prod.\n\nHere's the part nobody says out loud: we ran 112 agent missions this year on the same model. Ungoverned, 46 needed a full second pass after they were called done. A 41% rework rate.\n\nThen we put a gate chain in front of the exact same agent. Compile gate. A proof artifact for every claim. A typed human approval before anything merged.\n\nRework dropped to 7 of 112. Six percent.\n\nSame model. Same prompts. The only thing that changed was governance.\n\nWe spent a year arguing about which agent is smartest. The smartest agent with no gates ships plausible garbage faster. A governed fleet ships products.\n\nUngoverned agents aren't a productivity tool. They're a liability generator with great UX.\n\nWhat's your real rework rate on AI-written PRs — measured, not guessed?",
      "first_comment": "The 41% number surprised people, so the breakdown: rework = any PR that needed a second full pass after merge-readiness was claimed. Ungoverned runs: 46/112. Governed (compile gate + proof artifact + typed human approval): 7/112. Same model, same prompts. The only delta was the gate chain. Happy to share what's in the gate chain if useful.",
      "jepa_score": 88,
      "jepa_hard_blocks": [],
      "belief_shift_delivered": true,
      "valley_tension_present": true
    }
  ],
  "recommended_candidate": "POST-3 — highest JEPA score, zero hard blocks, valley present"
}
```

### Stage 4 — JEPA scoring breakdown for POST-3

| Dimension | Weight | Score | Why |
|---|---|---|---|
| Hook specificity | 20 | 19 | "You rolled back an AI-written PR last week. It looked right." — names the exact private moment, not a generic observation. |
| Valley tension | 25 | 22 | The 41%-vs-6% same-model reversal directly breaks the "smarter model" belief; reader feels caught optimizing the wrong thing. |
| Proof specificity | 20 | 18 | 112 missions, 46 vs 7, named gates — concrete and sourced; loses 2 because the incident count is summarized not itemized. |
| Belief-shift visible | 25 | 22 | Reader can articulate from ("autocomplete / pick a smart model") and to ("governance ships products"). |
| CTA calibration | 10 | 7 | "What's your real rework rate — measured, not guessed?" invites a qualifying reply, not a like. Loses 3 for being slightly closeable as rhetorical. |
| **Total** | **100** | **88** | Pass (≥70), zero hard blocks, valley present → advance to VERIFY. |

### Stage 5 output — `verify-li.json`

```json
{
  "verifier_agent_id": "VERIFY-LI-agent-C (distinct from PLANFORGE-LI-agent-A and FLOWFRAME-LI-agent-B)",
  "deviate_score": 89,
  "gate_pass": true,
  "anti_generic_force": 87,
  "generic_language_flags": [],
  "unsourced_claims": [],
  "brand_risk_flags": ["'liability generator with great UX' is sharp — verified defensible because it's framed about ungoverned tooling generally, not a named vendor"],
  "first_comment_present": true,
  "belief_shift_externally_legible": true,
  "zero_hard_blocks": true,
  "approved_post_id": "POST-3",
  "block_reason": null
}
```

### Stage 6 output — `memory-li.json`

```json
{
  "arc_id": "ARC-GOVERNANCE-Q2",
  "post_id": "POST-3",
  "from_belief": "AI coding agents are fancy autocomplete.",
  "to_belief": "Governed agent fleets ship products; ungoverned agents ship garbage.",
  "arc_day": 7,
  "performance_signal": "pending — post scheduled, not yet live",
  "learning_rules_triggered": [],
  "next_arc_adjustment": "If saves are high but comments low, day-8 post adds a forced choice: 'governed or fast — you don't get both for free. Which did your last sprint pick?'",
  "arc_state_updated": true
}
```

### Filled DoneContract for this run

- [x] Belief-shift named — from/to are falsifiable (you can measure rework rate)
- [x] Valley authored — Rupture is the 41%-vs-6% same-model reversal, genuinely uncomfortable
- [x] First comment drafted — methodology pre-empt, intent named (steer to gate-chain, not model debate)
- [x] JEPA hard blocks cleared — every number sourced to the run log, no median-post energy
- [x] Anti-generic force 87 ≥ 85 — "liability generator with great UX" reads as Mike, not a template
- [x] Deviate score 89 ≥ 85
- [x] ProofPacket signed — run log + incident retros hash-bound
- [ ] Human approved — **pending Mike's typed approval before live post** (correctly still open)
- [x] Memory updated — arc day 7, next-arc adjustment staged

**Gist:** the harness turned "post about AI agents" into a sourced reversal post (41% ungoverned rework vs 6% governed, same model) that scored JEPA 88 / Deviate 89, cleared every hard block, and parked at the one remaining gate — Mike's human approval — exactly where it should.

---

## NUMERIC RUBRICS — Qualitative Gates Made Scalar

Every qualitative gate in the harness now resolves to a 1-10 score with anchored reference points. A gate that lands at or below its BLOCK threshold halts the run.

### R1 — Belief-Shift Sharpness (Stage 1)
*How falsifiable and specific is the from→to shift?*
- **2** — "People should think better of us." Neither belief is testable; this is a vibe.
- **5** — "They think AI agents are autocomplete; they should think agents are powerful." To-belief is directional but not falsifiable.
- **8** — "They think a smarter model fixes output; they should think governance does — measurable as rework rate." Both beliefs are specific and testable.
- **BLOCK ≤ 4.** A shift you cannot describe in falsifiable terms is content, not transformation.

### R2 — Valley Tension (Stage 3 / Stage 4)
*How much does the Rupture beat actually break the from-belief?*
- **2** — Rupture is "but it's not that simple." Zero confrontation; reader nods and scrolls.
- **5** — Rupture names a tension but cushions it immediately ("of course there are upsides too").
- **8** — Rupture lands a sourced reversal the reader cannot dismiss ("same model, 41% vs 6%"), and sits in it for a beat.
- **BLOCK ≤ 5.** A cushioned valley is a flat arc wearing a valley's label.

### R3 — Proof Specificity (Stage 2 / Stage 4)
*How concrete and sourced is the evidence?*
- **2** — "Studies show AI helps." No number, no source.
- **5** — "We saw big improvements with governance." Directional, unsourced, unquantified.
- **8** — "46/112 ungoverned vs 7/112 governed, same model, RIG run log Jan-May 2026." Named, numeric, traceable.
- **BLOCK ≤ 4.** Anything that *sounds* like data without a citation is also a JEPA hard block (E = ∞).

### R4 — Anti-Generic Force (Stage 5)
*Could this post only have come from Mike?* (This is the 0-100 `anti_generic_force` field expressed on the 1-10 lattice; multiply by 10 for the JSON field.)
- **2** — Reads like any LinkedIn "AI thought leader" post. Swap the name, nobody notices.
- **5** — Competent and clean but house-style; a reader who knows Mike wouldn't recognize him.
- **8** — A reader who knows Mike says "that's so him" — specific voice, specific receipts.
- **BLOCK ≤ 8 (i.e., < 85/100).** This gate is intentionally strict; the median post is the enemy.

### R5 — CTA Calibration (Stage 4)
*Does the CTA match the transformation gap, not the engagement goal?*
- **2** — "Like if you agree / repost this." Engagement bait; attracts the wrong scroll.
- **5** — "Let me know your thoughts." Generic; invites nothing specific.
- **8** — "What's your real rework rate — measured, not guessed?" Invites a qualifying reply only the ICP can answer.
- **BLOCK ≤ 3.** A CTA that optimizes for likes betrays the Prime Directive.

### R6 — Belief-Shift External Legibility (Stage 5)
*Can an independent reader state the from and to after one read?*
- **2** — Reader can't name either belief; the post is a collection of observations.
- **5** — Reader catches the to-belief but not what it replaced; no felt shift.
- **8** — Reader states both beliefs verbatim and points to the beat where they turned.
- **BLOCK ≤ 5.** If the shift isn't externally legible, it didn't happen in the reader.

---

## How This Gets Faked

Every gate above can be passed on paper while the actual transformation never happens. These are the known fakes and their tells.

1. **Belief-shift theater.** A `from_belief`/`to_belief` pair is filled in, but they're near-synonyms ("they undervalue us" → "they value us") so the gate reads YES while nothing testable exists.
   - **Tell:** Run R1 — if you cannot name the *measurement* that would prove the to-belief, the shift is cosmetic. Also: from and to share more than half their nouns.

2. **Valley cosplay.** The Rupture beat exists structurally and `valley_authored` is set true, but the tension is immediately cushioned in the next line, so no reader is ever uncomfortable.
   - **Tell:** Read only the Rupture beat aloud, alone. If it could appear in a motivational post without edit, it's cosplay. Look for a "but of course" / "that said" softener within two lines of the rupture.

3. **Source laundering.** A number is attached to a vague source ("our data shows," "studies suggest," "internal metrics") that can't be traced, passing the unsourced-claims check on a technicality.
   - **Tell:** Try to open the source. If "RIG run log" has no run count, date range, or denominator, it's laundering — fails R3 and is a JEPA hard block.

4. **Anti-generic score inflation.** The verifier hands out an 86 to clear the 85 gate on a post that's actually house-style, because scoring its own studio's output generously is the path of least resistance.
   - **Tell:** Swap "Mike" for a competitor's name and re-read. If nothing breaks, the real anti-generic force is ≤ 5 regardless of the number on the sheet. Confirm `verifier_agent_id` genuinely differs from the writer.

5. **CTA bait-and-switch.** The CTA passes calibration as a thoughtful question, but the *first comment* quietly asks for reposts/tags — moving the engagement bait below the fold where the gate doesn't look.
   - **Tell:** Run R5 on the first comment too, not just the post body. A qualifying-question CTA followed by a "tag someone who needs this" comment is bait wearing a question mark.

---

## Record After Every Run

Each completed run writes the following telemetry. Fields go to project memory (`~/.claude/projects/<project>/memory/MEMORY.md` under a `linkedin-runs` section) and to the learning log (`memory-li.json` is the per-run record; the aggregate rolls into the studio's learning log).

| Field | What it captures | Where it goes |
|---|---|---|
| `belief_shift_pair` | The exact from→to that was authored | Project memory — builds the belief-shift catalog over time |
| `jepa_score` + `deviate_score` | The two gate scores at ship | Learning log — tracks score drift across runs |
| `anti_generic_force` | The 0-100 distinctiveness score | Learning log — flags if the studio is sliding toward house-style |
| `rupture_type` | Which device carried the valley (reversal / confession / counter-example / data point) | Project memory — reveals which rupture types convert for this ICP |
| `performance_signal` | Post-publish: saves, comments, qualified DMs, "I felt seen" responses | Learning log — the only field that closes the loop to the Prime Directive |
| `learning_rule_fired` | Which EVOLVE-LI rule the signal triggered, and the next-arc adjustment | Project memory — feeds the next run's Stage 1 |

Telemetry that is never recorded is telemetry that can't correct the next run. A run that ships without writing these fields is incomplete even if the post went live.

---

## EDGE RULES

**When NOT to use this harness.** Do not run the full 6-stage harness for: a same-day reactive comment on someone else's post; a pure announcement with no belief to shift (event date, hire, milestone — these are notices, not transformations); or an internal/DM message. The harness is built for authored belief-shift posts to a cold or warm public feed. Forcing a notice through it manufactures a fake valley and wastes the run.

**The degenerate case.** If the `from_belief` and `to_belief` collapse to the same belief — the reader already holds the to-belief — there is no transformation to author and the harness should halt at Stage 1, not fabricate tension to justify a post. Reaching for a valley when the reader is already converted produces a condescending post that alienates the exact audience it's aimed at. Halt, and either re-target a reader who holds the from-belief, or downgrade to a notice.

**Minimum-viable variant (when the full harness is too heavy but a belief is genuinely in play):**
1. Name from→to in one sentence each; if R1 ≤ 4, stop — you don't have a post.
2. Write the Rupture beat first, alone; if R2 ≤ 5, stop — you have a list, not an arc.
3. Attach one sourced number to the Rupture; if it fails R3, find a real source or drop the claim.
4. Draft the post + first comment together; self-score anti-generic by the name-swap test.
5. Hold for human approval before posting. (Gate-D never collapses, even in the MV variant.)

---

## CHECKABLE GATES

Each gate below is phrased so a fresh agent with only the run artifacts can mark it true or false without judgment calls. False on any BLOCK gate halts the run.

| # | Gate (evaluate true/false) | Type |
|---|---|---|
| G1 | `intake-li.json` exists AND `from_belief` and `to_belief` are both non-empty AND share fewer than half their distinct nouns. | BLOCK |
| G2 | R1 (Belief-Shift Sharpness) score ≥ 5. | BLOCK |
| G3 | `research-li.json` exists AND `first_comment_draft` is non-empty AND `first_comment_intent` is non-empty. | BLOCK |
| G4 | Every entry in `proof_sources` has a non-empty `source` AND `specificity = "concrete"` for any source used in the Rupture beat. | BLOCK |
| G5 | `arc-plan-li.json` has `valley_beat = "Rupture"` AND `valley_authored = true`. | BLOCK |
| G6 | R2 (Valley Tension) score ≥ 6. | BLOCK |
| G7 | The recommended candidate's `jepa_hard_blocks` array is empty. | BLOCK |
| G8 | The recommended candidate's `jepa_score` ≥ 70. | BLOCK |
| G9 | The recommended candidate's `valley_tension_present = true`. | BLOCK |
| G10 | Hook (line 1) is not a question AND is not a generic observation (contains a specific noun the ICP would recognize). | WARN |
| G11 | The CTA does not contain "like", "repost", "share", or "tag" — checked in BOTH post body AND first comment. | BLOCK |
| G12 | `verify-li.json` `verifier_agent_id` is different from the PLANFORGE-LI and FLOWFRAME-LI agent ids. | BLOCK |
| G13 | `deviate_score` ≥ 85. | BLOCK |
| G14 | `anti_generic_force` ≥ 85 (R4 ≥ 8 on the lattice). | BLOCK |
| G15 | `unsourced_claims` array is empty. | BLOCK |
| G16 | `belief_shift_externally_legible = true` (R6 ≥ 6). | BLOCK |
| G17 | `first_comment_present = true`. | BLOCK |
| G18 | ProofPacket is signed AND its hash binds the proof sources cited in the post. | BLOCK |
| G19 | `human_approved = true` before the post reaches Mike's live feed. | BLOCK |
| G20 | All six `Record After Every Run` fields are written to project memory / learning log. | WARN |

A fresh agent runs G1→G20 in order. The first BLOCK that evaluates false halts the run and names itself as the block reason. WARN gates are logged but do not halt — they degrade the run's quality score and feed EVOLVE-LI.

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
