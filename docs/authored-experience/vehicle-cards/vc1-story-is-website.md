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

#### Arc Gates
- [ ] **Valley gate**: At least one section is deliberately below the midline altitude (objection raised, stakes surfaced, friction felt). FAIL = every section positive.
- [ ] **Midpoint win gate**: Visitor feels capable/winning before the hardest content (objection section, pricing, commitment ask). FAIL = objection arrives before any earned confidence.
- [ ] **Identity shift gate**: A beat exists where the visitor sees who they become — not who the product is. FAIL = no "you" in the peak beat, only "we/our."
- [ ] **Exit state gate**: The exit state in the output contract is reachable via the arc as built. FAIL = exit state requires a leap the arc doesn't support.

#### Technical Gates
- [ ] **WDS 2.0 ≥ 88** (Web Design Score — visual craft benchmark)
- [ ] **40-Axis Deviation Score ≥ 88** (distinction from category average)
- [ ] **60fps 3D** (motion and 3D elements hold 60fps on mid-tier hardware)
- [ ] **Lighthouse ≥ 95** (performance, accessibility, best practices, SEO)
- [ ] **WCAG AA** (color contrast, keyboard nav, screen reader compatibility)

#### The "Wow Gate" (catches the beautiful flat line)
PASS condition: After reviewing the full site, a Director-level observer who did not build it can state: "I felt [specific emotion] at [specific scene], and [specific emotion] at [specific other scene], and I wanted to [specific action] because of [specific beat]."

FAIL condition: The observer says "it's beautiful" or "very professional" or "well done" without naming a felt emotion tied to a specific beat. Beautiful flat line = fail.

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

*VC1 v1. Inherits all rules from `00-ROOT-DOCTRINE.md`.*
