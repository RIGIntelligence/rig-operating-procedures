# GTM Studio — Doctrine Card
## The Buyer's Conviction Arc

**We refuse to ship dead GTM.**
A buyer who is not moved from their current state to a new one is not a buyer — they are an audience.

---

## PRIME DIRECTIVE

Every GTM artifact moves a specific buyer through a specific arc. The arc has a beginning (buyer's current state), a valley (the moment of honest friction), and an earned peak (the committed decision to act). GTM that skips the valley produces engagement but not conversion. GTM that skips the entry state talks to no one.

**Render formula:** The Buyer's Conviction IS the GTM. Not the funnel, not the messaging framework, not the campaign — the felt journey of a specific person becoming certain enough to act.

---

## THE BUYER'S CONVICTION ARC

### ACT 1: ENTRY STATE — Who Is This Person Right Now?

Before any message is written, name the buyer's current state:
- What do they believe right now about their problem?
- What have they already tried?
- What language do they use when they describe the pain?
- What has made them not act yet?

**The entry state is not a demographic.** "VP of Marketing at a mid-market SaaS company" is not an entry state. "Believes she's doing ABM but suspects it's mostly just sending LinkedIn DMs to people who'll never see them" is an entry state.

**The Entry State Gate:** No copy is written until the entry state is named in the buyer's language, not the seller's.

---

### ACT 2: THE FRICTION — The Honest Middle

The most-avoided moment in GTM is the honest acknowledgment that something is hard, broken, or embarrassing about the buyer's current situation. Marketers skip it because it feels negative. This is the mistake.

**The friction (valley) does 3 things:**
1. Signals that you actually understand the problem (not just the category)
2. Creates the felt contrast that makes the solution land
3. Separates buyers who feel seen from audiences who feel marketed-at

**The friction is not your competitor's weakness.** It's the buyer's real experience of their own situation.

**Examples of dead friction:** "Most solutions in this space are complex and expensive."
**Examples of alive friction:** "You've probably sat through a kickoff where everyone agreed the problem was real, nothing changed, and six months later you're in the same meeting."

The alive version names something the buyer has experienced. The dead version names a category.

---

### ACT 3: THE COMMITTED DECISION — The Act That Ends the Arc

The buyer makes a decision. Not clicks, not downloads, not engagement — a decision. The peak is the moment they commit to a new belief or a new action.

**Peak artifacts:**
- A demo booked (they believe this is worth their time)
- A trial started (they believe it might work for them)
- A conversation started (they believe you understand their situation)
- A belief shifted (they now see their problem differently)

**Dead peak:** "Learn more" or "Download the guide." These are neutral actions with no commitment required.

**Alive peak:** "See what we found when we analyzed your account" (customized, specific, demanding commitment to look)

---

## THE BUYER PERSONA CONTRACT

Every GTM campaign delivers:

| Artifact | What It Contains |
|----------|-----------------|
| Entry State Profile | Specific buyer's current beliefs, language, failed attempts |
| Awareness Level | Where are they on the problem-solution awareness spectrum? |
| Friction Points | The 2-3 honest things that make them not act |
| Arc Design | The specific journey from entry state to committed decision |
| Message Architecture | What you say at each stage of the arc |
| Proof Points | Evidence specific to their entry state (not generic testimonials) |
| Peak CTA | The specific action that ends the arc |

---

## THE JEPA ENERGY GATE

Before any GTM artifact ships:

```
E_stage = max(E_credibility, E_virality, E_audience_fit)
Advance iff: E_stage <= theta AND no hard blocks

Theta (max acceptable energy cost):
  Enterprise B2B:   theta = 0.4  (low risk tolerance)
  SMB/prosumer:     theta = 0.6
  Consumer:         theta = 0.75
```

**Scoring the energies (deterministic — no vibes):**

```
E_credibility  = 0.25 base
               + 0.15 per unsourced factual claim in the artifact
               + 0.10 if the strongest proof has no number or no timeframe

E_virality     = 0.20 base (1:1 outreach)
               + 0.20 if the artifact is public (post, page, ad)
               + 0.15 if a client is named without written approval
               + 0.15 if it makes a direct competitor comparison

E_audience_fit = 0.10 base
               + 0.10 if Entry-State Specificity rubric < 8
               + 0.10 if fewer than 2 verbatim buyer phrases appear in the artifact
               + 0.10 if Peak Commitment rubric < 8
```

**Hard blocks — each evaluable true/false by a fresh agent:**

| Block | Checkable condition |
|-------|---------------------|
| Entry state not named | The Entry State Profile contains a belief sentence of ≥ 15 words, written as something the buyer could say aloud, naming (a) a past attempt and (b) the reason they haven't acted. Either element missing → BLOCK. |
| Friction is competitor-focused | Search the friction copy for competitor and vendor names: any hit → BLOCK. The friction must contain ≥ 1 scene element from the buyer's own operation (a meeting, a number, a named artifact); zero scene elements → BLOCK. |
| CTA requires no commitment | Peak Commitment rubric ≥ 7 AND the CTA verb is none of: learn, download, subscribe, follow, explore. Either condition false → BLOCK. |
| Message uses seller language exclusively | Count phrases in the artifact that appear (verbatim or near-verbatim) in the `buyer_language` research list. Count < 2 → BLOCK. |

---

## NUMERIC RUBRICS

Every qualitative judgment in this card resolves to one of these four scales. Score before the JEPA gate; the scores feed `E_audience_fit` directly.

### Entry-State Specificity (BLOCK below 7)
| Score | Anchor |
|-------|--------|
| 2 | A title and a firmographic. "VP of Marketing at a mid-market SaaS company." No belief, no history. |
| 5 | Role plus a pain category in seller words. "Struggles with low engagement in their innovation program." |
| 8 | A belief statement the buyer could have said aloud, including what they tried and why they stopped. "Launched a portal in 2023, 1,400 ideas, six shipped, now hides the dashboard from the COO." |
| 10 | Score-8 quality plus at least one phrase pulled from real buyer speech (call note, review, forum post). |

### Friction Aliveness (BLOCK below 7)
| Score | Anchor |
|-------|--------|
| 2 | Category complaint. "Most tools in this space are complex and expensive." |
| 5 | Real pain, seller framing. "Idea programs often lose momentum after launch." |
| 8 | Names a scene the buyer has lived, with stakes. "You defended 1,400 ideas and six implementations to a steering committee." |
| 10 | The scene plus the unsaid fear. "...and the portal you championed becomes Exhibit A in the next engagement survey." |

### Peak Commitment (BLOCK below 7)
| Score | Anchor |
|-------|--------|
| 2 | "Learn more" / "Download the guide." Zero commitment. |
| 5 | Generic book-a-demo. Commits time, but to the seller's pitch, not the buyer's own situation. |
| 8 | A customized ask requiring the buyer to engage with their own data or situation. "Reply 'show me' to see the instance we built from your initiatives." |
| 10 | The ask carries a decision inside it: pilot terms, pre-work, a named second stakeholder. |

### Proof Specificity (BLOCK below 6)
| Score | Anchor |
|-------|--------|
| 2 | "10,000 companies trust us." |
| 5 | Case study with an outcome but no numbers and no timeframe. |
| 8 | Named-type client, numeric before/after, timeframe, citable source. |
| 10 | Score-8 quality AND matched to this buyer's entry state — same industry, same failure mode. |

---

## CINEMATIC LANGUAGE

The GTM arc borrows from film:

- **The Opening Image** = the buyer in their current state (before)
- **The Inciting Incident** = the moment their current approach fails visibly
- **The First Act Turn** = they encounter the new possibility
- **The Midpoint** = the friction — the honest acknowledgment of what's hard
- **The Dark Night of the Soul** = why change is hard even when the solution is clear
- **The Climax** = the committed decision
- **The Closing Image** = the buyer in their new state (after)

GTM that only shows the Opening Image and the Closing Image (before/after) without the friction arc feels like a testimonial — it's inspiring but not convincing.

---

## ANTI-PATTERNS

**The Category Pitch:** "The fastest/easiest/most-advanced solution for X." Talks to the category, not the buyer. No entry state. No friction. No arc.

**The Feature Parade:** List of capabilities. Dead unless the buyer can map each feature to a friction they feel.

**The Social Proof Stack:** "10,000 companies trust us." Trust signals are evidence, not arcs. Evidence without a journey is noise.

**The Urgency Fake:** "Limited time offer." Urgency without a solved friction is pressure without conviction. It produces trials, not buyers.

---

## WORKED EXAMPLE — IdeaWake 40-Prospect Persona Demo Campaign

The campaign: IdeaWake (enterprise innovation management) wants more enterprise customers. We build 40 personalized demo instances — each pre-loaded with that prospect company's own publicly stated initiatives (annual reports, press releases, careers pages) — and run a 3-touch email arc per prospect ending in a committed CTA to view their own instance. Below is the full persona contract for one of the 40.

### Buyer Persona Contract — filled

| Artifact | Content |
|----------|---------|
| Entry State Profile | Dana Whitfield, VP of Continuous Improvement at a 28,000-employee, 11-hospital Midwest health system. In her words: "We launched the idea portal in 2023. 1,400 submissions the first quarter. We implemented six. Now it's maybe ten a month and half are about parking. I don't show the COO the dashboard anymore." Tried: portal relaunch, gift-card incentives, exec video kickoff. Hasn't acted because she believes the failure is follow-through, not tooling. |
| Awareness Level | Problem-aware, solution-skeptical. Knows the program is dead; believes the category can't fix it. |
| Friction Points | (1) Showing the real numbers to the COO risks the budget. (2) She championed the portal — its failure is personally attributed. (3) The FY27 engagement survey planning cycle starts in Q3 and her program's numbers will be on the slide. |
| Arc Design | Touch 1: name the dead-portal scene and the idea-decay principle. Touch 2: the hospital-network case (97→21 days, 3.1x submissions). Touch 3: reveal her own pre-built instance + committed CTA. |
| Message Architecture | Awareness = the steering-committee scene. Consideration = mechanism (every idea routed to a decision-owner with a 30-day disposition clock) + rising proof. Decision = her instance as the resolution. |
| Proof Points | (soft) IdeaWake benchmark across 40+ deployments: participation tracks median time-to-decision, not portal features. (medium) 370-bed hospital network: median time-to-disposition 97→21 days, submissions 3.1x in two quarters — published, client-approved case study. (strong) Her own instance, built from her system's five published FY26 initiatives, screenshot attached. |
| Peak CTA | "Reply 'show me' and I'll send the 6-minute walkthrough of your instance — your initiatives, your branding, your routing flow. If it holds up, 20 minutes live with you and whoever owns the engagement-survey number." |

### The friction beat (alive, verbatim from Touch 1)

> "You've stood in front of a steering committee defending 1,400 ideas and six implementations, knowing the next engagement survey will say 'leadership doesn't listen' — and the portal you championed will be Exhibit A."

Scores: Entry-State Specificity 9, Friction Aliveness 9, Peak Commitment 8, Proof Specificity 9.

### Filled JEPA gate (Enterprise B2B, theta = 0.4)

**Draft 1 — BLOCKED:**
```
E_credibility  = 0.25 + 0.30 (two unsourced claims: invented "85% of idea
                 programs are abandoned within 3 years"; the 3.1x case claim
                 with no citation attached)               = 0.55
E_virality     = 0.20 (1:1 email, no public surface)      = 0.20
E_audience_fit = 0.10 + 0.10 (Peak Commitment scored 5 —
                 CTA still read "book a demo")            = 0.20
E_stage = max(0.55, 0.20, 0.20) = 0.55 > 0.40  →  BLOCK
Hard blocks also fired: CTA verb gate (Peak Commitment 5 < 7).
```

**Draft 2 — ADVANCE:**
```
Fixes: cut the invented 85% stat; attached the published case-study citation;
rewrote CTA to the "reply 'show me'" instance walkthrough.

E_credibility  = 0.25   E_virality = 0.20   E_audience_fit = 0.10
E_stage = max(0.25, 0.20, 0.10) = 0.25 ≤ 0.40  →  ADVANCE
Hard blocks: entry state named (yes) · friction buyer-focused, zero vendor
names, scene present (yes) · Peak Commitment 8 ≥ 7, verb = "reply" (yes) ·
3 verbatim buyer phrases used ≥ 2 (yes). All clear.
```

**Outcome basis for the campaign:** 40 prospects, 3 touches each, every persona contract individually filled — Dana's contract above is the pattern; the other 39 vary entry state, friction scene, and instance contents, never the arc structure.

---

## HOW THIS GETS FAKED

1. **The persona-label entry state.** A demographic gets written into the Entry State Profile and declared done. *Tell:* the entry state contains no belief verb and no past attempt — it could describe a thousand people unchanged.
2. **The cosplay friction.** Friction written from the seller's imagination in seller vocabulary. *Tell:* no element of the friction appears in the `buyer_language` research output, and the paragraph could be pasted into a competitor's campaign without edits.
3. **The retrofit arc.** Copy gets written first; the arc paperwork is filled in afterward to match. *Tell:* the arc design describes the copy instead of constraining it — no beat ever forced a rewrite, and no draft was ever blocked.
4. **The commitment-laundered CTA.** A generic book-a-demo dressed in custom words but requiring nothing buyer-specific. *Tell:* the CTA works unchanged for any of the other 39 prospects.
5. **Sigma-fudged JEPA.** Energies scored to land just under theta with no scoring notes. *Tell:* all three E values land below theta on the first pass, every run, with no arithmetic shown. A gate that has never blocked anything is not a gate.

---

## EDGE RULES

**Do NOT run this doctrine for:**
- Warm pipeline already past the arc (procurement, scheduling, contract logistics) — the conviction work is done; arcing it again reads as manipulation.
- Retention and renewal comms to convinced customers.
- Internal announcements — there is no buyer.
- Commodity transactional offers where transformation gap ≈ 0.

**The degenerate case:** when `current_belief` ≈ `target_belief`, the arc collapses. Running it anyway manufactures fake drama around a decision the buyer already made — they feel handled, not seen. Make the plain offer.

**Minimum viable version** (single low-stakes post or one-off email; full doctrine NOT optional for campaigns):
1. One entry-state sentence in the buyer's words.
2. One alive friction line (a scene, not a category).
3. One committed CTA (Peak Commitment ≥ 7).
4. Zero unsourced claims (scan and confirm).
5. Ship. Skip the persona contract and the full JEPA arithmetic.

---

## LEARNING RULES

After every GTM campaign, record:
- Entry state hypothesis vs. actual buyer language observed (was the entry state right?)
- Friction that resonated (which pain got the most response?)
- Peak that converted (which CTA produced committed decisions vs. clicks?)
- Arc revision for the next cycle

---

## RECORD AFTER EVERY RUN

Log these six fields. Two destinations: the campaign's `memory-gtm.json` (project memory) and one appended line in `docs/authored-experience/intelligence/gtm-learning-log.md` (studio learning log).

| Field | What goes in it |
|-------|-----------------|
| `arc_id` | Unique ID for this arc/campaign run |
| `rubric_scores` | The four ints: entry-state, friction, peak, proof |
| `jepa_trace` | E values per draft, with which draft blocked and why |
| `peak_cta_text` | The exact CTA that shipped |
| `committed_actions_14d` | Count of buyers who took the peak action within 14 days of final touch |
| `buyer_language_delta` | New verbatim phrases observed in replies — these seed the next campaign's entry states |

A run with no telemetry logged is an unfinished run. The procedure improves only through this loop.
