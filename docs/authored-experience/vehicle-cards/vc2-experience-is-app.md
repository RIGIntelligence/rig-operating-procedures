# THE EXPERIENCE IS THE APP — Vehicle Card 2

> Extends `00-ROOT-DOCTRINE.md`. All root doctrine rules apply.
> This card adds app-specific primitives, grammar, gates, and anti-patterns.

---

## TRANSFORMATION

**Entry State:** User arrives uncertain and stuck — aware they have a problem, unsure if this tool is the one, carrying doubt and possibly prior failure.
**Exit State:** User leaves capable and bonded — they have done something real inside the tool, felt capable doing it, and now identify as a user of this product.

---

## THE ARC — Three Acts Across the User Journey

### Act 1 — INCITING INCIDENT (first launch to first value)
Emotional target: **Oriented but not yet won** (−5 to +10)
The app has seconds before the user forms their first opinion. First launch is the opening scene. The empty state is the inciting incident — not a placeholder, an invitation with stakes.

Beat sequence:
- **Launch scene**: the world before the user does anything; should surface the problem, not the product's capabilities
- **Onboarding valley**: deliberate friction — setup, configuration, commitment — that raises the cost of entry enough that completing it feels earned (altitude −10 to −5)
- **First-value moment**: the first time the app does the thing it promised; this must land within the first session (altitude +15 to +20)

The first-value moment is the most important beat in the entire app arc. Every minute of setup time added before it is a minute of user who doesn't reach it. Author the path to first value first, then design everything else around protecting it.

### Act 2 — ESCALATION (deepening use, encountering the hard parts)
Emotional target: **Competence building through real friction** (+5 to +25)
Act 2 is where most apps lose users at week 2. The initial excitement fades. The novelty is gone. The hard features appear. The learning curve turns steep. The user is in the deepest valley of the entire arc.

The midpoint win is mandatory here. The user must feel like they're winning — genuinely, not via gamified flattery — before the hardest part of the learning curve.

Beat sequence:
- **First error recovery**: the first time something goes wrong; this is a scored beat, not an exception (altitude −15 to 0; recovery authored to +15)
- **Midpoint win**: user accomplishes something they couldn't do on entry; they feel capable (altitude +20)
- **Hardest feature beat**: the steep part of the learning curve arrives; stakes are clear (altitude +5 to +10 during, +25 after)
- **First mastery moment**: user does something they didn't think they could; they feel powerful (altitude +25 to +30)

### Act 3 — RETENTION ARC (return after absence, proof the transformation stuck)
Emotional target: **Identity — "I am someone who uses this"** (+20 to +30)
Retention is not a dashboard metric. Retention is proof the transformation stuck. A user who returns is a user who is still in the arc. A user who doesn't return decided the arc was over.

Beat sequence:
- **Return beat**: what the app says/shows when the user comes back after a gap; this is a scene, not a notification
- **Progress beat**: tangible evidence of cumulative transformation (not streaks — actual capability or output the user didn't have before)
- **Identity confirmation beat**: the moment the user realizes they have changed; they are a different person than they were at entry

---

## UNIVERSAL SKELETON APPLIED

### PRIMITIVE — The Moment (not the feature)
A moment is a beat with:
- Emotional target (what does the user feel in this instant)
- State delta (what does the user know/can-do at exit that they couldn't at entry)
- Recovery path (if this moment fails, what authored beat follows)

Every feature produces moments. A feature list tells you what the app can do. A moments list tells you how the user feels while doing it. Build from moments, not features.

### ARC — Competence/Confidence Curve

```
+30 |                                    * (first mastery moment)
+25 |                        *----*-----/
+20 |              *---------/  (midpoint win)
+15 |    *---------/ (first value moment)
+10 |   /
  0 |  /----*----/ (error recovery valley → resolution)
 -5 |              \
-10 |               * (learning curve valley)
-15 | * (onboarding valley — earned unlock)
    +-------------------------------------------> sessions
    S1     S2     S3     S5     S8     S13    S21+
```

Author this curve per key milestone, not per feature release. Every session has an altitude target. If the curve never dips below 0 in the first two weeks, the midpoint wins don't land — there's nothing for them to recover from.

### GRAMMAR — App-Specific Transition Rules

**Empty state = inciting incident (not placeholder)**
An empty state that says "No items yet. Create your first item." is a failed scene. It has no emotional target. It offers no stakes. It does not move the needle.

An authored empty state surfaces the user's problem, makes the stakes specific, and invites them into the arc with a specific first action that leads directly to the first-value moment.

```
Dead empty state:  "No projects yet. + New Project"
Alive empty state: "Your first project is your proof of concept.
                    Most teams finish it in 20 minutes.
                    → Start your first project"
```

**Onboarding friction = deliberate valley (earned unlock is more powerful)**
Removing all friction from onboarding optimizes for a metric (completion rate) at the cost of the arc (the earned first value feels cheaper). Some friction is structural to the arc. A user who struggled to get here values arrival more.

Rule: Author the friction, don't eliminate it. Make the struggle purposeful and brief. Tell the user why this step matters. Valley + resolution = earned unlock.

**Error recovery = authored beat (not exception handler)**
An error is a scene. The user is at their most vulnerable. They tried something, it failed. This is the highest-stakes beat in the app for trust.

Error recovery arc:
1. Acknowledge the failure honestly — don't obscure it
2. Surface the cause in the user's language — not the system's
3. Offer the exact next step — one action, not a troubleshooting guide
4. Restore orientation — what did they have before the error? Give it back.

Altitude sequence: −15 (error) → +10 (acknowledged + clear path) → +15 (recovered + oriented).

An error handler that returns the user to altitude +15 is building trust. An error handler that returns them to 0 and forces them to start over is churning them.

**Return beat = the most underdesigned scene in every app**
When the user returns after a gap, the app knows:
- How long they were gone
- What they were doing before they left
- What they have not yet done

An authored return beat uses all three. It orients the user instantly, surfaces where they are in the arc, and makes the next step obvious.

### CONTRACT — App Output Contract

```
ENTRY STATE     : [user's problem, emotional posture, prior attempts]
EXIT STATE      : [capability gained, identity formed, emotional state at retention]
ARC             : [onboarding valley → first value → error recovery → midpoint win → mastery → identity]
VEHICLE         : App
DIRECTOR        : [named]
NEEDLE METRICS  : time-to-first-value, emotional-altitude-moved-per-session, week-2-retention
GATES           : [see explicit gates below]
NOT SHIPPING    : [explicit scope exclusions]
```

### CREW — App Crew

| Role | Owns | Does NOT own |
|------|------|------|
| Director | Arc integrity, moment list, output contract | Sprint velocity |
| UX lead | Flow grammar, empty states, error recovery scenes | Visual aesthetics |
| Copy | Onboarding language, error messages as beats, return copy | UI component decisions |
| Engineering | Feature implementation within authored beats | Moment design |
| QA | Gate execution, accessibility, performance | Arc judgment |

**Director must sign off on every moment's emotional target before implementation begins. This is non-negotiable.**

### GATES — Explicit Pass/Fail

#### Arc Gates
- [ ] **First-value gate**: User reaches the first-value moment within Session 1 without external help. FAIL = first value requires more than 1 session or external documentation.
- [ ] **Valley gate**: At least one deliberately authored low exists in the first 3 sessions (onboarding friction or error scenario). FAIL = every session is frictionless and positive.
- [ ] **Midpoint win gate**: A beat exists where the user feels genuinely capable before the hardest feature. FAIL = hardest feature arrives before any earned confidence.
- [ ] **Error recovery gate**: Every error state has an authored recovery path that returns the user to altitude +10 or higher. FAIL = any error state that leaves the user at 0 or below without a clear next step.
- [ ] **Return scene gate**: The re-engagement experience after a gap is a scored scene with a specific emotional target. FAIL = return experience is identical to cold launch.

#### Quality Gates
- [ ] **Time-to-first-value ≤ [N] minutes** (set per product; default ≤ 5 minutes for consumer, ≤ 15 for B2B)
- [ ] **Week-2 retention ≥ [N]%** (set per category; this is the arc proof metric)
- [ ] **Emotional-altitude-moved per session ≥ +10** (measured by user-reported confidence or behavioral proxy)
- [ ] **WCAG AA** compliance across all states
- [ ] **Accessibility gate**: every moment reachable without mouse; every error state readable by screen reader

#### The "Churn Prediction Gate"
PASS condition: A Director-level observer who uses the app for the first time can state: "I felt [emotion] when I hit [specific moment], I wanted to keep going because [specific reason], and I would come back because [specific proof the transformation happened]."

FAIL condition: Observer completes the flow but cannot name a felt emotion at a specific moment. Functional ≠ alive.

---

## KEY SCENES TO SCORE

These five scenes must have authored emotional targets before implementation. Do not ship without them.

### Scene 1: First Launch
**What it is:** The first second the user sees the app after install.
**What most apps do:** Show a splash screen, logo, empty home state.
**What the arc requires:** An opening that surfaces the user's problem and makes them feel understood before asking anything of them.

### Scene 2: First Value Moment
**What it is:** The first time the app delivers the thing it promised.
**Emotional target:** Surprise + validation ("it works, and it works for me")
**Gate:** User can articulate what they gained, not just what they did.

### Scene 3: First Error
**What it is:** The first time something goes wrong.
**Emotional target:** Contained, oriented, with a clear path forward
**Gate:** User can name the next step without reading documentation.

### Scene 4: First Mastery Moment
**What it is:** The first time the user does something they didn't think they could.
**Emotional target:** Pride + expanded identity ("I'm the kind of person who can do this")
**Gate:** User verbalizes surprise at their own capability.

### Scene 5: Return After Absence
**What it is:** The session after a gap (3+ days).
**Emotional target:** Welcomed, oriented, motivated to continue
**Gate:** User reaches productive action within 90 seconds of return without re-reading onboarding.

---

## DEAD vs. ALIVE — Concrete Examples

### Dead (empty state)
```
Screen: Empty list
Text: "No tasks yet."
Button: "+ Add Task"
```
Altitude: 0. No stakes. No invitation. No arc. The user does not know why this matters.

### Alive (empty state)
```
Screen: Empty board with the user's project name already filled in
Text: "The first card you add becomes the seed of your system.
       Teams who add their top 3 priorities on day 1 finish
       projects 40% faster. → Add your first priority"
Button: "Start with my top priority →"
```
Altitude: +5 (oriented, stakes clear, invitation specific). Valley pending (onboarding setup). First value moment authored and in view.

---

### Dead (error message)
```
Error: "Something went wrong. Please try again."
```
Altitude: −15. No acknowledgment. No cause. No next step. User is stranded.

### Alive (error message)
```
Error: "Your file is too large for a direct upload (max 50MB).
        Your work is saved — nothing was lost.
        Two options:
        → Compress and retry (fastest)
        → Share a link instead"
```
Altitude: −10 (error acknowledged) → +10 (work is safe) → +15 (clear path, user chooses). Error recovery arc complete.

---

## ANTI-PATTERNS

**The Sprint-Driven Feature List**
App built as a backlog. Each sprint adds features. No moment list. No arc. No Director. The arc is an accident. Week-2 retention is the first signal anything is wrong. By then the architecture is locked.

**Gamified Flattery**
Badges, streaks, confetti, XP — all positive feedback, no valley, no earned wins. Users are entertained but not transformed. The metrics look good (DAU, session length) until they don't (week-4 churn). Gamification built on top of a flat arc is a defibrillator on a patient who was never alive.

**The Frictionless Onboarding Trap**
Every friction point removed to maximize completion rate. Onboarding takes 45 seconds. User reaches the app with no investment, no earned unlock. The first-value moment arrives but costs nothing. The transformation is cheap. Cheap transformations don't stick.

**The Dashboard Retention Strategy**
Retention engineered via notifications, emails, re-engagement campaigns — push mechanisms layered on top of a product with no Act 3. The user is not returning because the arc pulled them back. They are returning because they were interrupted. There is no identity confirmation beat. Retention without transformation is delay before churn.

**The Exception-Handler Error State**
Every error state routed to a generic "something went wrong" handler. No authored recovery. No return to orientation. Users who hit errors in the first session churn at 3× the rate. The error state is the highest-stakes moment in the app. It is almost never designed.

---

## METRICS THAT MATTER

These are the arc-proof metrics. DAU is not on this list. Session length is not on this list. Both are proxies that can be gamed by a flat line.

| Metric | What it measures | Target |
|--------|-----------------|--------|
| Time-to-first-value | How fast the arc delivers | ≤ 5 min (consumer), ≤ 15 min (B2B) |
| Altitude-moved-per-session | Arc delivery per visit | +10 minimum |
| Week-2 retention | Whether the transformation stuck | Category-dependent; set at contract |
| Error recovery rate | % of error states that return user to +10 altitude | ≥ 90% |
| First-mastery conversion | % of users who reach the mastery moment | Track and improve |

---

## COMMAND

```bash
/authored-experience app "[entry-state]" "[exit-state]"
```

Example:
```bash
/authored-experience app "uncertain, has tried 2 other tools, not sure this is different" "capable, bonded, considers this their system"
```

Pipeline: output contract → moments list with altitude targets → empty state design → onboarding valley design → error recovery authoring → return scene design → gate definition → build approval.

---

*VC2 v1. Inherits all rules from `00-ROOT-DOCTRINE.md`.*
