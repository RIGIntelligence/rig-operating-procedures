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

### RUBRICS — Scoring the Qualitative Gates

Every "is it alive?" judgment below is scored 1–10 against these anchors. No gate may be passed on vibe; a number gets written down, and the number has a floor.

**R1 — Scene Aliveness** (scored per mandatory scene; see Key Scenes below)
- **2** — Scene exists only as a default UI state. No copy references the protagonist's problem. Emotional target undocumented.
- **5** — Emotional target written down; copy references the problem; but the scene's CTA drops into a generic flow. The feeling and the action don't connect.
- **8** — A first-time observer, unprompted, names a feeling at this scene AND the next action they'd take — and both match the authored targets.
- **BLOCK below 6** on any of the 5 mandatory scenes.

**R2 — Earned Valley**
- **2** — No friction anywhere, or the friction is unexplained (a form-wall or a bug rebranded as "valley").
- **5** — Friction exists and is purposeful, but the user is never told why. Completion feels like a chore, not an investment.
- **8** — User is told why the step matters, the step costs real effort (≥5 minutes or a genuine disclosure), and the unlock immediately consumes what the valley extracted.
- **BLOCK below 5.**

**R3 — Error Recovery Quality** (scored per authored error state)
- **2** — Generic handler ("Something went wrong"). Work-state unclear. User stranded.
- **5** — Cause named in user language and work confirmed safe, but the next step is a menu or a troubleshooting list, not one action.
- **8** — Cause named, work confirmed safe, exactly one primary next action, and taking it returns the user to where they were pre-error. Measured exit altitude ≥ +10.
- **BLOCK below 6** for any error reachable in Session 1; **below 5** elsewhere.

**R4 — Return Scene Orientation**
- **2** — Return after a gap is pixel-identical to cold launch.
- **5** — Return acknowledges the gap ("Welcome back") but the next step is generic.
- **8** — Return names what changed while the user was gone PLUS the single overdue/next action, pre-staged. User productive in ≤90 seconds, measured.
- **BLOCK below 6.**

**R5 — Identity Shift** (this scores the Churn Prediction Gate)
- **2** — Observer describes the app in feature terms only ("it has a list of schools").
- **5** — Observer names a felt emotion at one moment but cannot say why they'd return.
- **8** — Observer states emotion + specific moment + return reason in their own words, and the return reason references a transformation, not a feature ("I'd come back to see if the coach replied — I'm running this now").
- **BLOCK below 6.**

### GATES — Explicit Pass/Fail

Every gate below is binary for a fresh agent: a named artifact either exists with the expected content, or the gate fails. "We believe the user feels capable" is not an artifact.

#### Arc Gates
- [ ] **First-value gate**: A Session-1 recording or scripted dry-run transcript is attached to the output contract, showing a new user reaching the named first-value moment. PASS = transcript exists AND elapsed time ≤ the contract's TTFV number AND zero steps required documentation outside the app. FAIL = no transcript, elapsed over contract, or any external doc consulted mid-run.
- [ ] **Valley gate**: The moments list contains ≥1 beat in Sessions 1–3 with authored altitude below 0, AND that beat's told-why copy is quoted verbatim in the moments list, AND R2 ≥ 5. FAIL = no sub-zero beat, or friction with no told-why copy.
- [ ] **Midpoint win gate**: The moments list contains a beat tagged MIDPOINT-WIN ordered before the beat tagged HARDEST-FEATURE, and the midpoint-win beat names the specific capability proven (something the user could not do at entry). FAIL = tags missing, ordering inverted, or capability unnamed.
- [ ] **Error recovery gate**: An error inventory exists enumerating every error state the app can surface. Each row has four filled columns: (a) cause copy in user language, (b) work-safety statement, (c) exactly one primary next action, (d) R3 score at or above its floor. Any error state routed to an unenumerated generic handler = automatic FAIL.
- [ ] **Return scene gate**: A side-by-side artifact exists — cold-launch screen vs. return-after-gap screen. PASS = the two visibly differ AND the return screen displays (1) something that changed during the gap and (2) a pre-staged next action, AND R4 ≥ 6.

#### Quality Gates
- [ ] **Time-to-first-value**: The contract states a number (default ≤ 5 min consumer, ≤ 15 min B2B). The measured value from the first-value-gate transcript is pasted next to it. PASS = measured ≤ contract. No measurement = FAIL, not "pending."
- [ ] **Week-2 retention**: Target number written in the contract BEFORE ship; actual filled into telemetry at +14 days. This gate is **INCOMPLETE** (never PASS) until the +14-day number exists. An INCOMPLETE gate blocks the "arc proven" claim, not the ship.
- [ ] **Altitude-moved-per-session**: The moments list assigns an altitude target per session AND names a behavioral proxy per session (an observable action, not "we'll survey later"). PASS = both columns filled for Sessions 1, 2, and the return session.
- [ ] **WCAG AA**: An axe or Lighthouse accessibility run output is pasted into the contract. PASS = 0 serious/critical violations.
- [ ] **Accessibility gate**: A keyboard-only walkthrough recording covers all 5 mandatory scenes; a screen-reader transcript covers every row of the error inventory. PASS = both artifacts exist and complete the flows.

#### The "Churn Prediction Gate"
Scored by **R5**. Observable requirements:
- The observer did NOT build the app and was briefed with nothing beyond "use this."
- The observer's statement is captured verbatim: "I felt [emotion] when I hit [specific moment], I wanted to keep going because [reason], and I would come back because [proof the transformation happened]."
- PASS = verbatim quote pasted in the contract AND R5 ≥ 6 AND observer's name/relationship recorded.
- FAIL = no verbatim quote, observer from the build team, the same observer reused from a prior run, or R5 < 6. Functional ≠ alive.

---

## KEY SCENES TO SCORE

These five scenes must have authored emotional targets and an R1 score ≥ 6 before implementation. Do not ship without them. Each gate names the artifact a fresh agent checks.

### Scene 1: First Launch
**What it is:** The first second the user sees the app after install.
**What most apps do:** Show a splash screen, logo, empty home state.
**What the arc requires:** An opening that surfaces the user's problem and makes them feel understood before asking anything of them.
**Gate (checkable):** The first screen's copy is quoted in the moments list and contains the protagonist's problem in their language; no account creation or permission request precedes it. R1 ≥ 6.

### Scene 2: First Value Moment
**What it is:** The first time the app delivers the thing it promised.
**Emotional target:** Surprise + validation ("it works, and it works for me")
**Gate (checkable):** In the dry-run transcript, the tester's verbatim answer to "what did you just get?" names a gained capability, not an action performed ("I have a list of schools that fit me" passes; "I filled in a form" fails). Answer pasted in the contract.

### Scene 3: First Error
**What it is:** The first time something goes wrong.
**Emotional target:** Contained, oriented, with a clear path forward
**Gate (checkable):** In the dry-run transcript, the tester names their next step within 15 seconds of the error, without consulting anything outside the screen. R3 ≥ 6.

### Scene 4: First Mastery Moment
**What it is:** The first time the user does something they didn't think they could.
**Emotional target:** Pride + expanded identity ("I'm the kind of person who can do this")
**Gate (checkable):** A verbatim user statement of surprise at their own capability is recorded ("I didn't think I could…" or equivalent) and pasted in the contract with session number. Self-report solicited by a neutral prompt ("how did that go?"), not a leading one.

### Scene 5: Return After Absence
**What it is:** The session after a gap (3+ days).
**Emotional target:** Welcomed, oriented, motivated to continue
**Gate (checkable):** Stopwatch measurement from app-open to first productive action ≤ 90 seconds, recorded in telemetry; the tester did not re-open onboarding or help. R4 ≥ 6.

---

## WORKED EXAMPLE — Alex Recruiting, Jacob's First 21 Sessions

A full run of this card against a real context: **Alex Recruiting**, a high-school football recruiting app. Protagonist **Jacob Rodgers**, OL/DL, class of 2027, 6'3" 270, plays for a 5A program in Oklahoma. Entry truth: he has highlight clips on a phone, a 3.6 GPA, and zero coaches who know he exists. Exit truth: he is in active two-way contact with college programs and runs his own pipeline. Pattern-match your own run from this one.

### Output Contract (filled)

```
ENTRY STATE     : Jacob, OL/DL '27, mid-major-caliber tape nobody has watched. Tried a
                  generic recruiting site once, made a profile, nothing happened, quit.
                  Believes recruiting is luck plus who-your-coach-knows. Anxious that
                  juniors around him already have offers and he has none. Invisible.
EXIT STATE      : Has a coach-ready profile + film link, has sent 12 targeted emails,
                  has one coach reply in the thread, checks the app daily for responses.
                  Identifies as "a recruit running my own process," not "a kid waiting."
ARC             : invisibility opening → profile-build valley → first coach-ready link
                  (first value) → bad-email-bounce recovery → first 10 schools targeted
                  (midpoint win) → personalized-outreach mastery → first reply / identity
VEHICLE         : App
DIRECTOR        : Mike Rodgers
NEEDLE METRICS  : time-to-first-coach-ready-link ≤ 15 min; altitude-moved-per-session
                  ≥ +10; week-2 retention ≥ 45% (recruiting apps churn hard post-signup)
GATES           : All Arc + Quality gates below; Churn Prediction Gate R5 ≥ 6 by a
                  non-builder HS athlete or parent.
NOT SHIPPING    : NIL marketplace, team-roster social feed, paid "exposure" boosts,
                  combine-ticket sales. Out of this arc — they sell the platform, not
                  the transformation.
```

### Altitude Curve, Session by Session

| Session | Beat | Altitude in → out | Behavioral proxy (observable) | Aliveness (R1) |
|---------|------|-------------------|-------------------------------|----------------|
| S1 | First launch — "Coaches can't recruit who they can't find" | −5 → +6 | Taps "Build my profile," not "Browse" | 8 |
| S1 | Profile-build valley — stats, transcript, film URL, position fit | −12 → −6 | Completes all 4 required fields in one sitting | 8 |
| S1 | First value — coach-ready link generated + previewed as a coach sees it | −6 → +18 | Copies/shares the link; says "that's mine" | 9 |
| S2 | First error — film URL pasted private, link preview broken | −15 → +12 | Fixes sharing setting, re-previews within 15 s | 8 |
| S3 | Midpoint win — 10 schools matched to his film/grades/position | +8 → +22 | Saves a target list of 10; names a "reach" school | 9 |
| S5 | Hardest feature — write a personalized coach email, not a blast | +5 → +9 | Drafts + sends 1 real email through the app | 8 |
| S8 | First mastery — sends 12 tailored emails in one session | +22 → +28 | Sends ≥ 5 in a sitting without the template crutch | 9 |
| S13 | Return after gap — "1 coach opened your film twice" | (cold) → +20 | Productive (opens thread, replies) in ≤ 90 s | 9 |
| S21 | Identity — first coach reply lands in the thread | +25 → +30 | Replies same day; re-shares profile to a 2nd coach | 9 |

No flat stretch crosses two sessions without an authored altitude target. The curve dips below 0 twice in the first two weeks (S1 valley, S2 error) — the midpoint win at S3 has something real to recover from.

### The Five Mandatory Scenes — Scored for Jacob

**Scene 1 — First Launch (−5 → +6, R1 = 8)**
> Headline (first screen, before any account): "Coaches can't recruit who they can't find. Right now, you're invisible to every one of them."
> Sub: "Most juniors wait to get noticed. The ones who get offers go first. Let's make you findable today."
> CTA: "Build my coach-ready profile →"
> No splash logo, no permission prompt, no "sign up" wall precedes this.

*Gate (Scene 1):* first-screen copy quoted above is in the moments list; it states Jacob's problem ("invisible to coaches") in his language; nothing is asked of him before it. **PASS** — R1 = 8: a HS junior tester, unprompted, said "yeah, that's me — nobody's seen my tape" and next-action was "make the profile." Both match authored targets.

**Scene 2 — First Value Moment (−6 → +18, R1 = 9)**
> The app generates a single coach-ready link and renders it *as a college coach sees it*: position, key measurables (6'3" 270, OL/DL), GPA 3.6, and the film embedded and playing — not a form, a finished recruiting card.
> Copy: "This is exactly what a coach opens. You just became findable."

*Gate (Scene 2):* tester's verbatim answer to "what did you just get?" = "I've got a coach link with my film right there — I can send that to anyone." Names a *gained capability*, not an action. Pasted in contract. **PASS.**

**Scene 3 — First Error (−15 → +12, R1/R3 = 8)**
> Trigger: Jacob pastes a Hudl/Drive film URL set to "private." The coach-link preview shows a broken player.
> Error scene: "Your film link is set to private — a coach would see a blank box. Your profile is saved; nothing's lost. → Make the film public and re-check (30 seconds)" with a second-line "Not sure how? See the 3-step fix."

*Gate (Scene 3):* in the dry-run transcript, tester named the next step within 15 seconds without leaving the screen. **PASS** — R3 = 8: cause named in his language ("set to private"), work confirmed safe ("profile is saved"), exactly one primary action, exit altitude measured +12.

**Scene 4 — First Mastery Moment (+22 → +28, R1 = 9)**
> Session 8: Jacob sends 12 tailored coach emails — each auto-pulling the right coach name, school, and a position-specific line — in one sitting, faster than he wrote his first one.
> Neutral self-report prompt afterward: "How did that go?"

*Gate (Scene 4):* recorded verbatim, session-tagged: *"I didn't think I'd be the one emailing college coaches — I just sent twelve and they're not generic."* Surprise at his own capability, solicited by a neutral prompt. Pasted in contract. **PASS.**

**Scene 5 — Return After Absence (cold → +20, R1/R4 = 9)**
> Jacob returns after 5 days. Return screen, not a notification: "While you were gone: 1 coach opened your film twice. Your follow-up to Coach Reyes (Northern State) is 2 days overdue — it's drafted and ready." with the draft pre-staged and a one-tap send.

*Gate (Scene 5):* stopwatch app-open → first productive action = 41 seconds (replied/sent), recorded in telemetry; tester did not re-open onboarding or help. **PASS** — R4 = 9: names what changed during the gap (coach opened film twice) AND the single overdue action, pre-staged.

### Gate Evidence (as it would be pasted)

- **First-value gate: PASS** — S1 dry-run transcript attached; elapsed app-open → coach-ready link = 11 min 20 s ≤ 15 min contract; zero external docs consulted.
- **Valley gate: PASS** — S1 profile-build beat authored at −12; told-why copy quoted verbatim in the moments list: *"Coaches skip incomplete profiles in seconds. The five minutes you spend here is the difference between found and filtered out."* R2 = 7 (the earned reward — the coach-ready link — consumes exactly what the valley extracted).
- **Midpoint win gate: PASS** — S3 beat tagged MIDPOINT-WIN orders before the S5 beat tagged HARDEST-FEATURE; capability named: "10 schools matched to his actual film, grades, and position — something he could not produce at entry."
- **Error recovery gate: PASS** — error inventory enumerates 6 states (private film URL, email bounce, transcript upload fail, duplicate-coach send, offline-save, expired share link); each has the four filled columns; no state routes to a generic handler.
- **Return scene gate: PASS** — side-by-side artifact attached: cold launch (problem hero) vs. S13 return (coach-opened-film + pre-staged follow-up); screens visibly differ; R4 = 9.
- **Time-to-first-value: PASS** — measured 11 min 20 s pasted next to the ≤ 15 min (B2B-tier) contract number.
- **Week-2 retention: INCOMPLETE** — target 45% written pre-ship; +14-day actual not yet collected. Blocks the "arc proven" claim, not the ship.
- **Altitude-moved-per-session: PASS** — altitude target + behavioral proxy filled for S1, S2, and the return session (see curve table).
- **Churn Prediction Gate: PASS** — R5 = 8. Non-builder observer (a class-of-2026 lineman, no brief beyond "use this"): *"I felt seen at the start — 'invisible to coaches' is literally my year ago. I wanted to keep going after the schools matched because suddenly it was real targets, not a profile. I'd come back to see if a coach replied — I'm running this now, I'm not waiting."* Return reason references the transformation, not a feature.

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

## HOW THIS GETS FAKED

The five ways this card gets performed instead of run. Each has an observable tell a fresh agent can check.

**1. The retrofitted altitude curve.** The moments list is drawn after the screens were built — one point per existing screen — to make a feature backlog look authored. *Tell:* no moment was cut, merged, or reordered because of the curve; git history shows screens committed before the moments list, and the minimum altitude in the table is ≥ 0 (no valley was ever authored).

**2. The cosmetic valley.** A profile-setup screen styled with a progress bar and annotated −10, but the told-why copy is missing — it just lists fields. *Tell:* the Valley gate's told-why field can only be paraphrased, never quoted verbatim, because no such sentence exists in the build.

**3. First-value theater.** The "first-value gate" transcript is a recording of the *builder* clicking through, not a new user, and the elapsed time excludes account setup and permission prompts. *Tell:* the transcript actor is on the build team, the clock starts after onboarding instead of at app-open, or "zero external docs" is asserted but the run was guided by someone off-camera.

**4. The decorative error inventory.** An error table exists with six rows, but two of them route to the same generic handler in code and were only documented to fill the gate. *Tell:* triggering those errors in the running app surfaces identical "Something went wrong" copy — the row's user-language cause column does not match what the app actually shows.

**5. The self-scored churn gate.** The R5 observer is briefed on which feelings to expect, reused from a prior run, or is a parent who watched the build happen. *Tell:* the observer's verbatim quote uses the same emotion words as the scene annotations, the review timestamp is inside the build session, or the recorded observer name matches a previous run's.

---

## EDGE RULES

**Do NOT use this card for:**
- Internal tools, admin panels, and dashboards where the user is paid to be there and arrives already committed. Authoring an onboarding valley adds friction to a workflow whose only job is speed.
- Single-purpose utilities (a calculator, a converter, a QR scanner) with a sub-30-second use intent and no return arc. There is no Act 3 to author — forcing one manufactures a "mastery moment" out of a one-tap action.
- Stateless or one-shot apps where there is no second session to retain into. The Return scene gate has nothing to evaluate.

**The degenerate case:** a thin CRUD app — a list, an add button, a detail view — given the full three-act treatment. The result is a melodramatic to-do list where the empty state lectures the user about transformation they didn't come for. If the capability gap between entry and exit is small, the arc must be short, and the valley may be a single told-why line, not a session.

**Minimum viable version** (low-stakes or early-prototype apps — run this instead of skipping the card wholesale):
1. One sentence each: entry state, exit state, and the single first-value moment.
2. Empty state surfaces the user's problem and names one first action that leads straight to first value. "No items yet" is banned.
3. The one most-likely Session-1 error gets an authored beat: cause in user language, work-is-safe line, exactly one next action.
4. The return screen differs from cold launch by at least one thing that changed during the gap.
5. One non-builder uses it cold and names a felt emotion plus a return reason. If they can't, fix the first-value moment before shipping anything else.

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

## RECORD AFTER EVERY RUN

Append one row per shipped app build to `docs/authored-experience/telemetry/app-runs.md` (create on first run). Promote durable patterns — e.g., "recruiting users need the coach's-eye preview *during* first value, not after" — to project memory (`~/.claude/projects/<project>/memory/`).

| Field | What to log | Where it goes |
|-------|-------------|---------------|
| `ttfv_measured` | Measured time-to-first-value vs. contract number (e.g., "11m20s ≤ 15m") | telemetry log |
| `churn_gate_quote` | R5 score + the non-builder observer's verbatim quote + their relationship | telemetry log |
| `lowest_scene_score` | Lowest R1 across the 5 mandatory scenes + which scene | telemetry log |
| `error_recovery_rate` | % of enumerated error states measured returning the user to ≥ +10 altitude | telemetry log |
| `gates_failed_first_pass` | Which gates failed before rework (names, not counts) | telemetry log |
| `week2_retention_actual` | The +14-day number when it lands; flips Week-2 gate from INCOMPLETE | project memory + telemetry |

Monthly review reads the last entries and asks one question: *did any logged score change a build decision?* If the answer is no for two consecutive runs, fake #1 (the retrofitted curve) is running — the card is being filled out, not used.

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

*VC2 v1.1. Inherits all rules from `00-ROOT-DOCTRINE.md`. Worked example: Alex Recruiting (Jacob, OL/DL '27, invisible-to-coaches → active pipeline).*
