# THE FEELING IS THE INTERACTION
**AUTHORED EXPERIENCE — Vehicle Card 4**
**Micro-Interactions as the Smallest Unit of Emotional Authorship**

> A button click is not feedback that something happened.
> It is the feeling that confirms it happened — and that the user is the one who made it happen.
> If the interaction doesn't author that feeling, it is technically functional and emotionally dead.

---

## OUTPUT CONTRACT

```
ENTRY STATE  : User acts with intent — clicks, submits, deletes, waits
EXIT STATE   : User feels the world changed in response to them, specifically
ARC          : Ambient → Engaged → Confirmation/Resolution (or Error Recovery)
VEHICLE      : Micro-interaction: motion, sound, haptic, state change, timing
DIRECTOR     : The person who decides which moments get peak scoring and which stay ambient
NEEDLE METRIC: Interaction confidence rate — do users repeat the action or hesitate and re-check?
GATE         : Every scored interaction is authored; no beat survives at default settings
NOT SHIPPING : Generic bounce animations, default error red, uniform confirmation green
```

---

## TRANSFORMATION

**Entry State:** User has acted — pressed a button, submitted a form, initiated a delete, watched a progress ring. The action is done. What comes next is the world's answer.

**Exit State:** User feels their action landed. Not "something happened" but "I did that, and the system understood." The difference: one is informational, the other is felt identity confirmation — *I am someone who can use this thing.*

**The failure mode:** The world answers but the user doesn't feel it. Every state change has a visual indicator. All indicators look the same. Technically accessible. Emotionally flat. The user keeps clicking to make sure it worked.

---

## THE ARC

The micro-interaction arc is not the product's macro arc. It is the foley track — the beat-level emotional scoring that makes the larger arc land. Think of it as the difference between a film's score (the macro arc) and the sound design (what you hear when a glass breaks, a door opens, a gun is loaded). Sound design doesn't carry the story. It makes the story believable.

### Act 1 — Setup: Ambient Readiness
The UI is at rest. Nothing is demanding attention. The user exists in a low-altitude state of readiness — competence without stakes.

**Emotional target:** Capable, unhurried.
**Beat signature:** Minimal motion. Hover states that whisper, not announce. No animation unless the user initiates.

**What dies here:** Gratuitous idle animations. Loading spinners that appear when nothing is loading. Continuous micro-motion that trains the user to ignore motion entirely.

### Act 2 — Confrontation: Engaged State
The user acts. The world must respond with the right intensity — not too much, not too little. Every interaction has a "shot scale":

- **Wide** (ambient/continuous): background processes, passive status, ambient readiness. Low intensity. Always present. Never demands attention.
- **Medium** (engaged/progress): form input, upload progress, search results loading. Moderate intensity. Acknowledges the user is in the middle of something.
- **Close-up** (peak/confirmation): success confirmation, destructive action warning, first-value unlock. High intensity. Rare. Must be earned.

**The DUCK rule:** When one element demands attention at close-up scale, **everything else recedes to near-silence.** A success animation that fires alongside a progress spinner alongside a notification badge is a cacophony. The audience hears nothing. The Director's job is to enforce the duck — when one sound rises, the rest fall.

**Emotional target per beat:**
- Button press: *I acted.* (Medium — brief, directional, returns to ambient)
- Form input active: *I'm working.* (Wide — continuous, non-intrusive)
- Upload progress: *Something is happening for me.* (Medium — represents time passing as forward motion, not waiting)
- Error moment: *I made a mistake — here's exactly what.* (Close-up with directed specificity, NOT alarm-red explosion)
- Delete (irreversible): *This matters. I'm sure.* (Close-up with deliberate friction — not a punishment, a beat that respects the weight)
- Success: *It worked. I did that.* (Close-up — brief, bright, returns immediately to ambient)
- Empty state: *Here's what this becomes.* (Medium — invitation, not absence)

### Act 3 — Resolution: Confirmation and Return
The interaction is complete. The world is at a new state. The user returns to ambient — but at a slightly higher altitude. The feeling that lingers is *competence:* I acted, the world responded, I understand this system.

**What kills resolution:** The confirmation that never ends. A success toast that stays on screen so long it becomes furniture. A loading spinner that outlives its usefulness by 300ms. Resolution must be crisp — confirm, then recede.

---

## TAXONOMY: THREE INTERACTION TYPES

Understanding *where* an interaction sits in the diegetic layer determines its scoring register.

### Diegetic (In-World)
The interaction makes sounds and motions that would plausibly exist inside the product's world. A typewriter sound on form submission. The click of a physical switch toggling a setting. The drag-and-drop that feels like physically moving an object.

**When to use:** When you want the interaction to feel *real* — like operating physical machinery. High affordance, high presence.
**Risk:** Can feel gimmicky if the product's genre is data-heavy or professional. Match genre first.

### Non-Diegetic (Scoring)
Ambient scoring that exists outside the product's world — purely emotional. A low-frequency hum during background processing that tells the user "the system is thinking." A harmonic resolution when a long workflow completes. The product's "music."

**When to use:** For temporal arcs — anything that takes time. Progress, loading, background sync. Non-diegetic scoring fills time that would otherwise feel like waiting.
**Risk:** Users who work in silence (muted, AirPods, public space) get nothing. Never let non-diegetic be the *only* scoring layer.

### Trans-Diegetic (Bridge)
An element that starts in one register and crosses to another. The progress ring (non-diegetic — scoring time passing) that transforms into a checkmark (diegetic — a real object that now exists in the world). The upload bar that becomes a file thumbnail.

**When to use:** For transformations. When one state becomes a fundamentally different state — not just "done" but "now it exists as a thing."
**This is the highest-craft interaction type.** A well-authored trans-diegetic interaction makes the user feel the transformation happened *through* them.

---

## HAPTIC NOTATION

For mobile and native interfaces. Three levels, each with a specific emotional register:

| Level | Physical Weight | Emotional Signal | Use For |
|-------|----------------|------------------|---------|
| Light | Barely perceptible tap | Attention without alarm | Hover confirmation, focus states, passing feedback |
| Medium | Clear, single pulse | Confirmation | Button press, successful completion, state toggle |
| Heavy | Firm double-pulse | Stakes, consequence | Delete confirmation, payment confirmation, error with consequence |

**Rule:** Heavy haptic without a visual state change is a ghost — the user felt something but doesn't know what. Haptic always pairs with a visible state change.

**Anti-pattern:** Using heavy haptic for routine actions to make them feel important. This trains the user to ignore heavy haptic. Reserve it for irreversible actions and errors.

---

## LATENCY BUDGET

Foley must feel instant. The perceptual onset threshold is **≤16ms** (one frame at 60fps). Beyond this, the interaction starts to feel "heavy" — not weighty in the emotional sense, but laggy.

| Interaction Type | Target Onset | Hard Ceiling | Beyond This |
|----------------|-------------|-------------|-------------|
| Button press feedback | ≤16ms | 50ms | Feels broken |
| Form validation | ≤100ms | 200ms | Feels slow |
| Upload progress first frame | ≤100ms | 300ms | User questions if it started |
| Success confirmation | ≤16ms | 100ms | Feels disconnected |
| Error message | ≤16ms | 100ms | User already clicked again |

**Rule:** Slow foley is worse than no foley. A confirmation animation that fires 400ms after the tap trains the user to distrust the system. If you cannot hit the latency budget, remove the animation and use an instant state change.

---

## THE MICRO EMOTIONAL ARC (PER INTERACTION)

Most interactions should stay at near-zero emotional altitude. The arc exists at the session level, not the click level. Scoring every interaction as a peak produces no peaks — just noise.

```
MOST interactions : near-zero altitude (ambient, competence-confirming)
SOME interactions : medium altitude (progress, engagement confirmation)
FEW interactions  : close-up peak (success, error, irreversible action)
```

**The peak is earned by rarity.** If every button has a celebration animation, no button feels worth celebrating. The Director's job is to identify the three to five moments in the product that deserve a scored peak — and to strip everything else to ambient.

**Which moments earn peaks:**
1. First value unlock (the moment the product delivers its core promise for the first time)
2. Successful completion of a consequential action (sent, saved, published, paid)
3. Irreversible action confirmation (deleted, cancelled, transferred)
4. Error with cause identified (not just "something went wrong" — "here's what and why")
5. Empty state first encounter (the invitation to begin)

Everything else: ambient or medium. No exceptions without Director approval.

---

## GATES

### Universal Micro-Interaction Gates (all must pass before ship)

Each gate is written so a fresh agent can evaluate it true/false from artifacts — no interpretation, no vibes. A gate without its artifact is FAILED, not "probably fine."

**G1 — Peak Rarity Gate.**
*Check:* The interaction inventory table exists, every interaction row is tagged with a shot scale, and `count(close-up rows) / count(all rows) ≤ 0.05` — OR, for flows where one interaction repeats many times per session, `expected close-up firings per session / expected total interaction events per session ≤ 0.05` (state which denominator you used and show the arithmetic).
*BLOCK if:* the ratio exceeds 0.05, the inventory has fewer rows than `screens × 3`, or the arithmetic is not shown.

**G2 — DUCK Gate.**
*Check:* For every close-up moment there is a screen recording (or frame-by-frame description from a live run) of the UI in that exact state, and the count of simultaneously animating/attention-demanding elements in it equals 1. Badges incrementing, spinners spinning, and toasts entering all count as elements.
*BLOCK if:* any close-up state has ≥2 moving elements, or no recording/run artifact exists for any close-up.

**G3 — Latency Gate.**
*Check:* The latency table contains a measured or instrumented number (in ms, from a device or profiler run — not copied from the Target column) for every scored interaction, and every number is ≤ its hard ceiling from the Latency Budget table.
*BLOCK if:* any cell exceeds its ceiling, any cell is empty, or the Actual column is byte-identical to the Target column.

**G4 — Genre Consistency Gate.**
*Check:* A one-line genre statement exists at the top of the score sheet (e.g., "training logger: utilitarian, gym-floor context, user mid-set with sweaty hands"). Every diegetic/non-diegetic/trans-diegetic register choice in the inventory has a one-clause rationale that references that genre line. Genre Fit rubric (below) scored ≥5.
*BLOCK if:* the genre line is missing, any register choice has no rationale, or Genre Fit < 5.

**G5 — Haptic Pairing Gate (mobile).**
*Check:* For every row with haptic level Heavy, the spec names the specific visible state change that fires in the same frame (element + property that changes). Verified by triggering each heavy haptic once on device and observing the screen.
*BLOCK if:* any heavy haptic row has no named visual pair, or the on-device trigger shows no screen change.

**G6 — Valley Gate.**
*Check:* The inventory contains ≥1 interaction explicitly tagged VALLEY whose spec includes deliberate added friction with a number on it (hold duration ≥400ms, or a two-step confirm, or an undo window) — and that interaction is destructive/irreversible, not routine.
*BLOCK if:* zero VALLEY-tagged rows exist, or the only "valleys" are confirm dialogs slapped on routine actions (valley count > destructive-action count = fake).

**G7 — Default-Cleared Gate.**
*Check:* Every scored interaction row specifies duration (ms), easing curve (explicit cubic-bezier or named curve), and scale/distance values — plus a one-line reason for the easing choice. Cross-check: no easing value in the sheet matches the default of the animation library in package.json (e.g., framer-motion default spring, Tailwind `ease-in-out`) unless the reason line explicitly defends keeping it.
*BLOCK if:* any scored row is missing duration, easing, scale, or the reason line; or an undefended library default appears.

---

## GATE RUBRICS — NUMERIC FORM

The qualitative judgments ("is it alive?", "is the peak earned?") become 1–10 scores. Score every close-up and medium interaction on R1; score the product once on R2–R5. Anchors at 2, 5, 8. A score without a one-line justification is invalid.

**R1 — Aliveness (per scored interaction)**
- **2:** Default library animation. Communicates only "something happened." Swapping it onto any other button would change nothing.
- **5:** Authored duration/easing, but the emotional register is unstated — the user notices the motion but couldn't say what it means.
- **8:** Direction, weight, and scale each communicate the specific meaning of THIS action. Removing it would make the action feel unconfirmed.
- **Threshold:** BLOCK any close-up below 6. BLOCK any medium below 4.

**R2 — Peak Earnedness (per close-up)**
- **2:** Fires on a routine action (≥1×/minute of normal use).
- **5:** Fires on completion-type events but >5× per typical session.
- **8:** Fires ≤3× per session, only on moments the user might screenshot or tell someone about.
- **Threshold:** BLOCK any close-up below 7.

**R3 — DUCK Compliance (per close-up state)**
- **2:** Three or more elements animate or demand attention simultaneously during the peak.
- **5:** One competitor remains (a badge increments, a timer pulses) alongside the peak element.
- **8:** Exactly one moving element; everything else static or dimmed; verified by recording, not memory.
- **Threshold:** BLOCK below 7.

**R4 — Genre Fit (product-level)**
- **2:** Register contradicts genre — slot-machine confetti in a medical logger, sterile silence in a kids' game.
- **5:** Neutral defaults. Neither on-genre nor off-genre; foley says nothing about what kind of product this is.
- **8:** Every register choice traces to the stated genre line; a user could guess the product category from the foley alone.
- **Threshold:** BLOCK below 5.

**R5 — Resolution Crispness (product-level)**
- **2:** Confirmations persist >4s or require manual dismissal; success states become furniture.
- **5:** Returns to ambient but lingers noticeably (1.5–4s); the user waits out the confirmation.
- **8:** Confirm then recede within 1.2s; ambient state fully restored; nothing left on screen the user must process.
- **Threshold:** BLOCK below 5.

**Ship line:** all individual thresholds met AND mean of all recorded scores ≥ 7.0.

---

## WORKED EXAMPLE — TRANSFORMFIT WORKOUT LOGGING

A complete run against TransformFit's workout-logging flow: set completion, PR detection, rest timer. This is the pattern to match — every field filled, every gate run with real numbers.

**Genre line (G4 input):** Training logger. Utilitarian, gym-floor context. User is mid-workout, breathing hard, phone in one hand, often with music playing in headphones. Foley must work eyes-half-open and sound-off.

### Interaction inventory

| # | Interaction | Frequency/session | Shot scale | Haptic | Sound type | Register rationale (vs genre line) |
|---|------------|------------------|-----------|--------|-----------|-----------------------------------|
| 1 | Open today's workout | 1× | Wide | None | Diegetic (screen slide) | Spatial orientation only; gym user wants in, fast |
| 2 | Tap set row to focus | ~25× | Wide | None | Diegetic (row highlight) | Routine; anything more is noise at this frequency |
| 3 | Weight/rep stepper tap (+/−) | ~60× | Wide | None | Diegetic (number tick) | 60×/session — any haptic here is haptic spam |
| 4 | Set completion tap (checkmark) | ~25× | Medium | Light (selection) | Diegetic (checkmark fill) | The drumbeat of the session. Felt, never celebrated |
| 5 | Rest timer auto-start | ~25× | Wide | None | Non-diegetic (ring begins draining) | Scores time passing; must not demand attention |
| 6 | Rest timer final 3 seconds | ~25× | Medium | None | Non-diegetic (ring pulse quickens) | Rising cue; visual-only because headphones/music |
| 7 | Rest timer complete | ~25× | Medium-close | Medium (notification) | Trans-diegetic (ring snaps to "GO" chip) | The one repeated beat that may interrupt — it IS the user's cue |
| 8 | **PR detected** | 0–2× | **Close-up (PEAK)** | Medium (notification) | Trans-diegetic (typed weight morphs into PR badge) | The screenshot moment. The number the user just typed becomes a record — transformation through them |
| 9 | Delete logged set | 0–1× | **Close-up (VALLEY)** | Heavy (impact) at hold-complete | Diegetic (row dims, collapses down-and-out) | Destructive; 500ms hold = authored friction |
| 10 | Skip/fail set | 0–3× | Medium | Light | Diegetic (row marked, neutral gray) | Not an error, not punishment — gray, never red |
| 11 | End workout → summary | 1× | **Close-up (PEAK)** | Medium | Trans-diegetic (session rolls up into summary card) | Session resolution; earns its peak by being 1×/session |
| 12 | Empty state (new program, day 1) | rare | Medium | None | Non-diegetic (ghost preview of filled log) | Invitation, not absence |
| 13 | Auto-save | continuous | Wide | None | None — fully silent | Background trust; any indicator would say "I might fail" |

### DUCK rule application map

1. **PR moment (the collision that matters):** PR detection fires at the exact instant the rest timer wants to auto-start. Stacked, they cancel — the peak dies. **Authored sequence:** PR beat plays alone for 900ms (timer start suppressed, badge counters frozen, no toasts), THEN the rest timer ring begins. The timer's true elapsed time still counts from set completion — the ring starts 900ms in, already partially drained. The duck costs nothing real.
2. **Delete hold:** during the 500ms hold, the rest timer's pulse animation pauses (countdown continues — time is real), all row hovers disabled. One thing is happening: the user is deciding.
3. **Rest-timer-complete downgrade:** if the user is mid-keystroke in the next set's weight field, timer-complete downgrades from medium-close (haptic + GO chip) to a light ring flash. Never yank attention from active input.

**Stays silent under DUCK, always:** stepper taps (#3), auto-save (#13), row focus (#2). These never rise regardless of state.

### Latency audit (measured on iPhone 13, profiler run 2026-06-09)

| Interaction | Target | Hard ceiling | Measured | Verdict |
|-------------|--------|-------------|----------|---------|
| Checkmark fill (#4) | ≤16ms | 50ms | 12ms | PASS |
| Rest ring first frame (#5) | ≤100ms | 300ms | 140ms (was 380ms — ring was waiting on a network ack; now optimistic) | PASS after fix |
| PR beat onset (#8) | ≤100ms | 100ms | 90ms | PASS |
| Delete collapse start (#9) | ≤16ms after hold | 50ms | 14ms | PASS |
| Summary card (#11) | ≤100ms | 300ms | 210ms | PASS |

### Gates run

- **G1:** close-up firings/session ≈ 2 (PR) + 1 (summary) + 0.5 (delete) = 3.5 of ~165 interaction events → **2.1% ≤ 5% PASS.**
- **G2:** recordings of PR state, delete hold, summary — each shows exactly 1 moving element after the timer-suppression fix. **PASS.** (First pass FAILED: timer ring animated under the PR badge.)
- **G3:** table above, all measured, all ≤ ceiling. **PASS** (one violation found and fixed).
- **G4:** genre line stated; 13/13 rows have register rationale; Genre Fit scored 8 ("visual-first because headphones; gray not red for failed sets — a user could guess 'gym logger' from the foley"). **PASS.**
- **G5:** one heavy haptic (#9); visual pair = row collapse starting same frame; verified on device. **PASS.**
- **G6:** one VALLEY row (#9), friction = 500ms hold, destructive-action count = valley count = 1. **PASS.**
- **G7:** all scored rows specify duration/easing/scale + reason (e.g., #8: "260ms, cubic-bezier(0.16,1,0.3,1) — fast attack, long settle: arrival, not bounce"). No undefended library defaults. **PASS.**

### Rubric scores

R1: #4 = 7, #7 = 8, #8 = 9, #9 = 8, #11 = 7 · R2: #8 = 9, #9 = 8, #11 = 8 · R3: 8 (post-fix) · R4: 8 · R5: 8 (PR badge persists as a row marker — diegetic object, not a lingering confirmation). **Mean 8.0 ≥ 7.0. SHIP.**

**Needle metric check, 2 weeks post-ship:** set-completion re-tap rate (user taps checkmark again to "make sure") fell from 9% to 1.5%. The interaction confidence rate moved. That is the proof, not the spec sheet.

---

---

## DEAD vs ALIVE

### Dead: The Uniform Bounce
Every button in the product has the same `scale(0.97)` press animation, 150ms duration, ease-in-out. Every success shows a green checkmark with the same fade-in. Every error shows the same red banner with the same shake.

**Why it fails:** The user learns to ignore it. The uniform language says "something happened" but never says *what* happened or *what it means*. A delete confirmation has the same emotional weight as a filter toggle. The user stops reading confirmations.

### Alive: The Scored Sequence
A delete interaction: the item first dims (acknowledging the action), then a friction pause fires (500ms hold required — built-in valley), then the item collapses with a crisp directional exit (down and out, never just fade — it went somewhere), then the count updates, then a brief ambient confirmation (not a celebration — this was intentional, not good news). Heavy haptic at the friction hold. No sound.

The user feels: *That was real. It's gone. I made it gone deliberately.* The product respected the weight of the action.

### Dead: The Loading Spinner as Status
A generic 3-ring spinner for all loading states. Appears immediately. Disappears when done. No progress. No indication of what's happening. No time estimate.

**Why it fails:** Time is a valley. Unscored waiting is dread. The user's imagination fills the vacuum with worst-case scenarios (is it broken? did it start? did it fail silently?).

### Alive: The Authored Progress Beat
Upload progress: a track fills directionally (left to right — the spatial grammar of time passing), with a number (specific, real, not fake-smooth), and a low-frequency ambient hum (non-diegetic scoring — the system is alive and working). When it completes: the bar becomes the file thumbnail (trans-diegetic — the file now *exists* as an object), a crisp tactile confirmation, the hum resolves. The user feels the transformation — from *waiting* to *it exists.*

---

## ANTI-PATTERNS

**The Celebration Inflation:** Every action is a success moment. Confetti on form submit. Party emoji on filter select. Stars on profile save. Nothing is special because everything is special.

**The Apology Animation:** Error states that are softer than neutral states — gentle fade, muted color, no weight. The product is embarrassed by its own errors. The user feels responsible for something the system can't name.

**The Silent Irreversible:** Delete, cancel, disconnect — actions with real consequences — handled with the same visual weight as changing a font size. No friction. No valley. No authored beat. The user doesn't feel the weight until it's too late.

**The Progress Lie:** A progress bar that jumps to 80% immediately and then stalls. The user's nervous system knows it's a lie. The trust cost exceeds whatever smoothness the fake progress was supposed to create.

**The Animation That Explains Nothing:** A modal that bounces when it opens. The bounce communicates nothing except "this is an animation." Direction, weight, and scale communicate meaning. Bounce communicates "a developer was learning CSS transitions."

**The Haptic Spam:** Light haptic on every hover, every focus, every keystroke. By the end of the first screen, the user's hand is desensitized. When the heavy haptic fires on a delete confirmation, it lands at the same weight as a cursor blink.

---

## HOW THIS GETS FAKED

The five ways this procedure gets performed without being done. Each has an observable tell.

**1. The Renamed Default.** The spec sheet claims "authored easing" but the values are the animation library's defaults with a rationale written after the fact. *Tell:* the easing values in the sheet match the defaults of the library in package.json (framer-motion default spring, Tailwind `ease-in-out`, CSS `ease`), and every "reason" line is a generic virtue ("feels smooth") that would justify any curve on any interaction.

**2. Inventory Shrinkage.** G1's 5% ratio is gamed by enumerating only the interesting interactions — the denominator shrinks until the peaks look rare. *Tell:* the inventory has fewer rows than `screens × 3`, contains no high-frequency rows (steppers, row focus, keystrokes), or has no frequency-per-session column at all.

**3. The Unrun DUCK.** G2 is checked by reasoning about the code ("the toast shouldn't fire during the success state") instead of running the UI in the peak state. *Tell:* no recording or live-run artifact exists for any close-up state. The TransformFit run above caught a real collision (timer ring animating under the PR badge) that code-reading had missed — an unrun DUCK check finds zero collisions, every time.

**4. The Copied Latency Column.** G3's "Measured" column is the Target column retyped. *Tell:* Actual values are byte-identical to targets, are all suspiciously round (50, 100, 100), or no device/profiler is named. Real measurements are jagged: 12ms, 140ms, 90ms — and at least one usually fails on first pass.

**5. The Confirm-Dialog Valley.** G6 is satisfied by counting ordinary confirmation dialogs as "authored friction." *Tell:* valley count exceeds destructive-action count; the "valleys" appear on routine actions; no friction has a number on it (hold duration, undo window). A dialog that says "Are you sure?" on a filter reset is not a valley — it's noise wearing a valley's badge.

---

## RECORD AFTER EVERY RUN

Log these six fields after every scoring run. Destination: the project's learning log (`docs/authored-experience/learning-log.md` in the target repo, or project memory if no log exists). This is how the rubric anchors and latency ceilings get recalibrated against reality.

```
flow_scored          : <flow name, e.g. "TransformFit workout logging">
interactions_count   : <inventory rows> / peak_ratio: <close-up firings ÷ total events, %>
duck_collisions_found: <count found by recording that code-reading missed>
latency_violations   : <count found> / <count fixed before ship>
gates_blocked_pass1  : <which gates failed first pass, e.g. "G2, G3">
rubric_mean          : <final mean> ; needle_followup: <re-tap/hesitation rate at +2 weeks, if measured>
```

A run with `duck_collisions_found: 0` and `gates_blocked_pass1: none` across three consecutive flows is a signal the gates are being faked, not that the work is clean.

---

## EDGE RULES

**Do not run this procedure on:**
- Internal/admin tools used less than weekly — the user never builds the muscle memory foley depends on.
- CLI or text-stream surfaces — there is no motion layer; scoring register collapses to output formatting (different doctrine).
- Static marketing/doc pages with no state changes — that's VC1 (story) territory, not interaction foley.
- Pre-validation prototypes — authoring foley on a flow that may not survive user testing is craft spent on a corpse. Validate the flow first.

**The degenerate case:** over-scoring a small utility. A 3-screen tool gets every state "authored" until the whole product vibrates with intention — which is the Celebration Inflation anti-pattern arrived at via the doctrine itself. If the total interaction inventory is under 8 rows, the full procedure is heavier than the product. Use the minimum viable version.

**Minimum viable version (low-stakes flows, <8 interactions):**
1. List the interactions; tag exactly ONE peak and (if anything is destructive) ONE valley.
2. Everything else: instant state change (≤16ms), one defined duration+easing, no haptic, no sound.
3. Record the peak state once; confirm exactly one element moves (mini-G2).
4. Log the telemetry block. Done.

---

## INVOCATION

```bash
/interaction-score [interaction-type] [shot-scale] [diegetic-layer]

# Examples:
/interaction-score form-submit close-up trans-diegetic
/interaction-score upload-progress medium non-diegetic
/interaction-score delete-confirm close-up diegetic

# Full-flow run (the worked-example pattern):
/interaction-score TransformFit workout logging — set completion, PR detection, rest timer
```

The invocation produces: animation spec (duration, easing, scale), haptic spec (level), sound/hum spec (register, duration), latency target, and the gate checklist for this specific interaction.

---

*Vehicle Card 4 — extends 00-ROOT-DOCTRINE.md. The Feeling IS the Interaction.*
