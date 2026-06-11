# THE STORY IS THE WEBSITE — Vehicle Card 1

> Extends `00-ROOT-DOCTRINE.md`. All root doctrine rules apply.
> This card adds website-specific primitives, grammar, gates, and anti-patterns.

---

## TRANSFORMATION

**Entry State:** Visitor arrives uncertain — aware of a problem, aware of options, not yet decided. Possibly skeptical. Possibly burned before.
**Exit State:** Visitor leaves moved — has felt the stakes, seen themselves in the story, and taken the next step because they want to, not because they were pushed.

---

## THE ARC — Three Acts Across the Visit

### Act 1 — ESTABLISH THE WORLD (hero + proof zones)
Emotional target: **Recognition** (−5 to +10)
The visitor must see themselves in the first 10 seconds. Not the product — themselves. The problem they have, the world they're in, the gap they feel. If Act 1 opens on the product instead of the visitor's reality, Act 1 is broken.

Beat sequence:
- **Inciting scene** (hero): visitor's world, visitor's problem, at the stakes that make it real
- **Stakes beat**: what happens if the problem isn't solved (valley; altitude −10 to −5)
- **Proof beat**: evidence this solution exists and has worked (altitude +10 to +15)

### Act 2 — ESCALATE AND EARN (feature/method/story zones)
Emotional target: **Confidence building with friction** (+5 to +20)
Act 2 is where most websites die. They list features. They explain capabilities. They parade competence. None of this creates an arc — it creates a brochure.

Act 2 must escalate. Each beat should raise the stakes or deepen the earned understanding.

Beat sequence:
- **Method beat**: how it works, but told as transformation-promise not feature-list
- **Social proof beat**: someone who was in the visitor's exact entry state and is now in their desired exit state (concrete, named, with stakes)
- **Objection valley**: the real reason visitors don't buy surfaced and answered honestly (altitude −5 to 0; then resolved to +20)

### Act 3 — RESOLVE AND CLOSE (CTA zone)
Emotional target: **Decision** (+20 to +25)
Act 3 is not a form. It is the moment the visitor chooses. The CTA is the decision moment, not the conversion mechanism. If the visitor hasn't been moved by Act 2, a CTA button does nothing.

Beat sequence:
- **Identity shift beat**: visitor sees who they become after the transformation (altitude +22)
- **Decision beat**: clear, specific, low-friction next step with stakes (not "learn more" — that's Act 1)
- **Permission beat**: brief reassurance that removes the last friction (guarantee, risk reversal, or social proof at the threshold)

---

## UNIVERSAL SKELETON APPLIED

### PRIMITIVE — The Scene (not the page)
A scene is a beat with:
- Emotional target (specific altitude, specific feeling)
- Shot scale (wide → medium → close-up progression through the act)
- Place in act (Act 1 / Act 2 / Act 3)
- Transition grammar (how it enters and exits)

Every page section is a scene. Every scene has an emotional target. A section without an emotional target is not a scene — it is filler.

### ARC — Emotional Altitude Curve
```
+25 |                                      * (identity shift / CTA)
+20 |                             *--*----/
+15 |              *----*----*---/
+10 |         *---/
  0 |   *----/
 -5 |  /  (stakes valley)
-10 | * (objection valley)
    +-------------------------------------------> scroll progress
    0%    15%    30%    50%    70%    90%   100%
```

Author this curve before writing a word of copy. Every scene gets a point on the curve. Any flat stretch longer than 15% scroll-depth is a pacing problem.

### GRAMMAR — Seven Essential Cuts for Web

**1. Cut-on-action**
Transition from one scene to the next while something is in motion (an animation completes, a scroll gesture carries through, a reveal begins). The visitor's momentum carries through the cut. Use for: hero → proof, proof → method.

**2. J-cut (anticipation cut)**
The next scene's signal appears before the current scene ends — a sound, a headline, a partial visual. Prevents dead air between sections. Use for any transition where there's a risk of the visitor "resetting" (losing context between sections).

**3. L-cut (linger cut)**
The current scene's signal lingers while the next begins. Use for emotional beats that need time to land — testimonial → CTA, objection valley → resolution.

**4. Smash-cut**
Hard, unexpected transition. No animation, no gradient fade — abrupt change in color, scale, or register. Maximum one per page. Use to mark a dramatic tonal shift (from stakes valley to identity-shift beat).

**5. Match-cut**
Two scenes share a visual, conceptual, or linguistic echo. The rhyme reinforces the arc. Use when linking problem (Act 1) to solution (Act 2), or the visitor's current state to their desired state.

**6. Invisible cut**
The transition is felt but not seen — continuity of color, motion direction, or typographic rhythm carries through. The visitor doesn't notice the cut, only the cumulative arc. Use everywhere else.

**7. Montage (compression)**
Multiple beats compressed into rapid sequence. Use to communicate volume/credibility in Act 2 (social proof grid, logo strip, stat parade) without asking the visitor to read each item. Duration: 3–6 seconds maximum. Longer = brochure.

### CONTRACT — Website Output Contract

```
ENTRY STATE  : [visitor's problem, emotional posture, what they believe walking in]
EXIT STATE   : [what they feel, believe, decide walking out]
ARC          : [hero valley → proof → method → objection valley → identity shift → decision]
VEHICLE      : Website
DIRECTOR     : [named]
NEEDLE METRIC: [conversion action, scroll depth to CTA, time-on-page vs. bounce, etc.]
GATE         : [see explicit gates below]
NOT SHIPPING : [what is explicitly out of scope]
```

### CREW — Website Crew

| Role | Owns | Does NOT own |
|------|------|------|
| Director | Arc integrity, output contract, final gate | Pixel-level aesthetics |
| Cinematographer | Visual grammar, altitude-per-scene, shot scale | Copy register |
| Copywriter | Language, stakes framing, CTA specificity | Visual pacing |
| Editor | Section order, dead-time removal, transition type | Content decisions |
| QA | Gate execution, Lighthouse/WCAG/WDS metrics | Arc judgment |

**Director must sign off before any section is called "done." This is non-negotiable.**

### GATES — Explicit Pass/Fail

Every gate below is checkable: a fresh agent evaluates it true/false against pasted evidence, no interpretation required. A gate without its evidence pasted is UNRUN, and an unrun gate is a FAIL.

#### Arc Gates
- [ ] **Valley gate**: The scene list contains ≥1 scene with authored altitude below 0, AND that scene's copy contains a quotable cost-of-inaction phrase (a number, a named consequence, or a dated risk). Evidence: scene name + altitude value + the quoted phrase. FAIL if no scene sits below 0, or no phrase can be quoted.
- [ ] **Midpoint win gate**: The scroll-% of the first scene reaching altitude ≥ +10 is lower than the scroll-% of the objection-valley scene. Evidence: both scroll-% numbers, side by side. FAIL if the objection valley comes first, or no scene reaches +10 before it.
- [ ] **Identity shift gate**: In the peak-altitude scene's copy, the count of "you/your" ≥ the count of "we/our/<brand>", AND at least one sentence names who the visitor becomes in their world's terms (their title, their room, their next meeting). Evidence: both counts + the quoted sentence. FAIL on either miss.
- [ ] **Exit state gate**: Every belief, feeling, and decision listed in EXIT STATE maps to a named scene that installs it. Evidence: a belief → scene table with zero empty rows. FAIL if any exit-state item has no scene.

#### Technical Gates
- [ ] **WDS 2.0 ≥ 88** — the scorer was run; its numeric output is pasted in the contract. FAIL if < 88 or output missing.
- [ ] **40-Axis Deviation Score ≥ 88** — `/rig-score` (or equivalent) was run; numeric output pasted. FAIL if < 88 or output missing.
- [ ] **60fps 3D** — Chrome DevTools performance trace recorded during a full-page scroll at 4× CPU throttle; dropped-frame % pasted. PASS = ≤ 5% dropped frames.
- [ ] **Lighthouse ≥ 95** — `lighthouse <url> --output=json` run against the preview URL; all four category scores pasted. PASS = every category ≥ 95.
- [ ] **WCAG AA** — automated scan (axe / Lighthouse a11y) output pasted with 0 critical violations, AND a keyboard-only walk from page top through CTA submission completed and noted in the contract.

#### The "Wow Gate" (catches the beautiful flat line)
Scored 1–10 by a Director-level observer who did NOT build the site, in a session separate from the build. Evidence: the reviewer's verbatim statement pasted into the contract.

| Score | Anchor |
|-------|--------|
| 2 | Reviewer says "it's beautiful / very professional / well done." No felt emotion named. Beautiful flat line. |
| 5 | Reviewer names one emotion but cannot tie it to a specific scene — the feeling is ambient, not authored. |
| 8 | Reviewer names ≥2 distinct emotions, each tied to a named scene, and states a desired action with a specific beat as the reason. |

**BLOCK below 7.** A 6 means one beat landed and the rest is decoration — rework before ship.

### RUBRICS — Scored Judgments

Three more judgments in this card are qualitative. Each is scored 1–10 with anchors; below threshold = BLOCK.

**Scene Aliveness (score every scene)**

| Score | Anchor |
|-------|--------|
| 2 | Generic claim, no specific visitor, altitude flat — the scene's entry state equals its exit state. |
| 5 | A specific visitor is addressed, but the stakes are generic and altitude moves ≤ 3 points. |
| 8 | The visitor's exact entry state is mirrored in the copy, stakes are concrete (a number, a name, a date), and altitude moves ≥ 5 points in a deliberate direction. |

**BLOCK below 6** for hero, valley, and CTA scenes. **BLOCK below 5** for all other scenes.

**Valley Depth (score the deepest valley)**

| Score | Anchor |
|-------|--------|
| 2 | The "valley" is a rhetorical question or a dark-styled section. No cost named. |
| 5 | A cost of the status quo is stated, but unquantified and not specific to this visitor. |
| 8 | The cost is the entry-state visitor's own — their number, their risk, their next review — and they would wince reading it. |

**BLOCK below 6.**

**Identity Shift (score the peak beat)**

| Score | Anchor |
|-------|--------|
| 2 | The peak beat is about the product. "We/our" only. |
| 5 | "You" appears, but it describes the visitor using the product — not who they become. |
| 8 | The beat names the visitor's post-transformation identity in their own world's terms: the room they walk into, the number they present, the mandate they hold. |

**BLOCK below 6.**

---

## WORKED EXAMPLE — IdeaWake, 6-Section Enterprise Page

A full run of this card against a real context: the IdeaWake marketing site, sold to enterprise innovation-management buyers (AbbVie / Kroger / US Bank tier). The draft-v1 audit that forced this rebuild is the reference run in `.claude/commands/website-arc.md`. Pattern-match your own run from this one.

### Output Contract (filled)

```
ENTRY STATE  : VP Innovation at a Fortune-500. Ran an ideas portal that collected 4,000+
               submissions and shipped nothing. Believes idea programs die in committee.
               Board is asking for innovation ROI by Q4. Skeptical of engagement-metric software.
EXIT STATE   : Believes execution accountability — not idea capture — is the differentiator.
               Ready to book a 45-minute working session and bring real portal data to it.
ARC          : recognition hero → committee-death valley → named proof → accountability method
               → culture-objection valley → identity shift → working-session decision
VEHICLE      : Website (6-section marketing page)
DIRECTOR     : Mike Rodgers
NEEDLE METRIC: Working-session bookings per 100 unique visitors (target ≥ 4).
               Secondary: ≥ 55% of sessions scroll past the objection valley (68% depth).
GATE         : All Arc + Technical gates above; Wow Gate ≥ 7 by a non-builder reviewer.
NOT SHIPPING : Pricing page, feature-comparison matrix, ROI calculator, blog. Out of this arc.
```

### Altitude Curve, Scene by Scene

| # | Scene | Scroll % | Altitude in → out | Shot scale | Cut out | Aliveness |
|---|-------|----------|-------------------|------------|---------|-----------|
| 1 | Hero — "Name one that shipped" | 0–15 | −5 → +8 | Wide | J-cut | 9 |
| 2 | Stakes valley — committee death, quantified | 15–28 | −6 → −10 | Wide → medium | Smash-cut | 8 |
| 3 | Proof — Meridian Bank, 23 funded pilots | 28–48 | +10 → +12 | Medium | Cut-on-action | 8 |
| 4 | Method — the accountability pipeline | 48–68 | +14 → +18 | Medium | Match-cut | 8 |
| 5 | Objection valley + testimony — "our culture kills this" | 68–86 | −3 → +20 | Close-up | L-cut | 9 |
| 6 | Identity shift + decision | 86–100 | +22 → +25 | Close-up | — | 9 |

No flat stretch exceeds 15% scroll depth. Exactly one smash-cut on the page (scene 2 → 3), as the grammar allows.

### The Scenes

**Scene 1 — Hero (−5 → +8, wide, exits on a J-cut)**
> Headline: "Your last ideas portal collected 4,000 ideas. Name one that shipped."
> Subhead: "Idea programs don't die from lack of ideas. They die in committee. IdeaWake is the pipeline that forces every idea to a funded decision — or kills it fast, on the record."
> CTA: "Show me the pipeline →"
> Visual: slow pan across a grayed-out idea board — hundreds of cards, every one stamped "Pending review."

The J-cut: scene 2's stat ("9 months") fades in at the hero's bottom edge before the hero exits.

**Scene 2 — Stakes valley (−6 → −10, smash-cut out)**
> "The average enterprise idea waits 9 months for a decision that never comes. Your board asked for innovation ROI by Q4 — and right now, your portal's submission count is the only number you have."

Cost-of-inaction phrase for the Valley gate: *"your portal's submission count is the only number you have."* Career-grade stakes, specific to this VP. Valley Depth: 8.

**Scene 3 — Proof (+10 → +12; the smash-cut lands here: gray graveyard → live pipeline color)**
> "Meridian Bank ran a portal for three years: 6,200 ideas, 4 pilots. Eighteen months on IdeaWake stage-gates: 23 funded pilots, 6 in production, $11.4M in tracked value."
> — named VP Innovation, photo, company context.

**Scene 4 — Method (+14 → +18, match-cut out: "dies in committee" from the hero returns as "where this dies in your org")**
Three stage-gates, told as transformation-promise, not feature-list: **Sponsor** (every idea gets a named owner within 14 days or is archived on the record) → **Evidence** (a 30-day cheap test, not a committee opinion) → **Fund/Kill** (a decision with a date). "No idea waits more than 90 days for a verdict."

**Scene 5 — Objection valley + testimony (−3 → +20, L-cut out)**
> "You're thinking: our middle managers will never sponsor anything risky. Correct — under your current incentives, they won't."

Then a VP Innovation at a national grocery chain — same entry belief — on what changed when sponsorship became a visible scoreboard. Her last line lingers over the start of scene 6 (the L-cut): *"The committee didn't get nicer. It got a deadline."*

**Scene 6 — Identity shift + decision (+22 → +25)**
> "Next budget season, you're not defending a portal. You're presenting a pipeline: ideas in, pilots out, value tracked. That's the VP who gets a bigger mandate — not a smaller one."
> CTA: "Book a 45-minute working session — bring your dead portal's export. We'll map your first 90-day pipeline on the call."
> Permission beat: "Pilot-scoped. No enterprise contract until you've shipped something."

### Gate Evidence (as it would be pasted)

- **Valley gate: PASS** — scene 2, altitude −10, phrase quoted above.
- **Midpoint win gate: PASS** — first scene ≥ +10 at 28% scroll; objection valley at 68%.
- **Identity shift gate: PASS** — scene 6 counts: "you/your" = 7, "we/our/IdeaWake" = 1. Quoted sentence: "That's the VP who gets a bigger mandate — not a smaller one." Identity Shift score: 8.
- **Exit state gate: PASS** — "execution accountability is the differentiator" ← scenes 3 + 4; "ready to book a working session" ← scene 6; "bring real portal data" ← scene 6 CTA. Zero empty rows.
- **Wow Gate: 8** — reviewer (did not build it): "I felt called out at the hero — '4,000 ideas, name one that shipped' is exactly our portal. I felt relief at the method section, because someone finally treats kill-decisions as a feature. I wanted to book the session because of 'bring your dead portal's export' — it implies they've seen this before."

---

## DEAD vs. ALIVE — Concrete Examples

### Dead (hero section)
```
Headline: "Intelligent Solutions for Modern Business"
Subhead:  "We help companies achieve their goals through AI-powered automation."
CTA:      "Learn More"
Visual:   Stock photo of people in a meeting.
```
Altitude: 0. Entry state = exit state. No valley. No stakes. No specific visitor.

### Alive (hero section)
```
Headline: "You've outgrown every tool you've tried."
Subhead:  "Your operation is complex enough that off-the-shelf software
           creates as many problems as it solves. RIG builds the thing
           that fits what you actually do."
CTA:      "Show me what that looks like →"
Visual:   Motion reel of a real build — fast, specific, not stock.
```
Altitude: −5 (stakes, validation of pain) → +10 (recognition, "that's me"). Valley established. Arc begins.

---

### Dead (social proof section)
```
"5-star rating"
"Trusted by 200+ clients"
[Generic logos]
"Excellent service, highly recommend." — J.S., CEO
```
No transformation. No stakes. No entry state / exit state for the testimonial subject.

### Alive (social proof section)
```
"We'd tried three agencies. The decks were beautiful. Nothing shipped.
 We gave RIG 90 days. We got a working system in 30."
 — Marcus Hale, Head of Operations, Clearpath Logistics

[Photo. Specific outcome metric. Company context.]
```
Entry state (burned, skeptical). Exit state (working system, 30 days). Stakes (time, money, three prior failures). This is a scene, not a quote.

---

## ANTI-PATTERNS

**The Feature Parade**
Sections organized as: Features → How It Works → Pricing → About → Contact. Each section answers a question. None creates an arc. Visitor arrives at CTA having been educated but not moved.

**The Trust Accordion**
Every section communicates trustworthiness. Logos. Certifications. Awards. Security badges. Review scores. All positive, all competent. No valley. No stakes. No story. The visitor trusts the company and feels nothing. Trust without desire is not conversion.

**The Long Scroll That Earns Nothing**
Big site. Lots of scroll. No compression. Dead time everywhere. Visitor scrolls past sections that ask nothing of them. By the CTA they are fatigued, not primed.

**The Generic-Visitor Hero**
Hero written for "anyone who might need this." No specific entry state. No specific stakes. No recognition moment. The visitor doesn't see themselves — they see a product looking for customers.

**The Beautiful Flat Line**
Award-tier visuals. Pristine animation. Technically impeccable. Zero narrative tension. The Wow Gate fails: observers say "stunning" but cannot name a felt emotion at any specific beat.

---

## HOW THIS GETS FAKED

The five ways this card gets performed instead of run. Each has an observable tell.

**1. The cosmetic valley.** A section styled dark with an ominous headline, annotated −8 on the curve, copy reading neutral. Tell: no quotable cost-of-inaction phrase exists in the section — the Valley gate's evidence field can only be described, never filled.

**2. The retroactive curve.** The altitude curve is drawn after the sections were built — one point per existing section — to make a brochure look authored. Tell: no scene was cut, merged, or reordered as a result of the curve; git history shows the copy committed before the curve existed.

**3. Testimonial cosplay.** Social proof formatted as a transformation story — but no last name, no company, no verifiable number; or the quote's entry state doesn't match the page's stated visitor entry state. Tell: the testimonial can't survive the question "could a buyer call this person?"

**4. The self-scored Wow Gate.** The builder reviews their own site, or briefs the reviewer on which emotions to expect. Tell: the review happens in the same session as the build, or the reviewer's quote uses the same emotion words as the scene annotations.

**5. Altitude inflation.** Every scene annotated +12 or higher; the curve is a staircase. Tell: the minimum value in the scene table is ≥ 0. A curve with no negative point means no valley was authored — the Valley gate fails by arithmetic.

---

## EDGE RULES

**Do NOT use this card for:**
- Utility pages — pricing tables, docs, login, support, legal. The visitor arrives decided; arc machinery adds friction where the page's only job is to get out of the way.
- Checkout / signup flows where the entry state is already "ready to act." Authoring a valley there manufactures doubt at the threshold.
- SEO / informational pages where the visit intent is a fact lookup.

**The degenerate case:** a one-scroll page or a sub-30-second visit intent given the full six-scene treatment. The result is a melodramatic landing page where one sharp sentence would convert better. If the transformation gap is small, the arc must be short.

**Minimum viable version** (low-stakes pages — run this instead of skipping the card wholesale):
1. One sentence each: entry state, exit state.
2. One valley line — a cost of inaction the visitor would wince at — placed before the CTA.
3. Peak beat in second person: who they become, not what the product does.
4. CTA names a specific next step with stakes. "Learn more" is banned.
5. One non-builder reads it and names a felt emotion. If they can't, rewrite the hero before shipping.

---

## RECORD AFTER EVERY RUN

Append one row per shipped page to `docs/authored-experience/telemetry/website-runs.md` (create on first run). Promote durable patterns — e.g., "late objection-valley beats early for enterprise buyers" — to project memory.

| Field | What to log |
|-------|-------------|
| `needle_result` | Needle metric value vs. target (or "baseline — first ship") |
| `wow_gate_score` | Score + the reviewer's verbatim quote |
| `lowest_scene` | Lowest Aliveness score on the page + which scene |
| `valley_retention` | % of sessions scrolling past the deepest valley |
| `gates_failed_first_pass` | Which gates failed before rework |
| `cuts_used` | Count by cut type (flags smash-cut overuse: > 1 = grammar violation) |

---

## COMMAND

```bash
/authored-experience website "[entry-state]" "[exit-state]"
```

Example:
```bash
/authored-experience website "burned by agencies, skeptical, time-pressured" "decided, ready to book a call this week"
```

Pipeline: output contract → altitude curve → scene list with emotional targets → cut grammar decisions → Director assignment → explicit gate list → build approval.

---

*VC1 v2. Inherits all rules from `00-ROOT-DOCTRINE.md`. Paired audit command: `.claude/commands/website-arc.md` (same IdeaWake worked example, draft-v1 side).*
