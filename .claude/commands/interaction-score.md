You are mapping the foley layer for a UI/UX interaction set. Subject: $ARGUMENTS

Apply the vc4-feeling-is-interaction doctrine: interaction design is sound design. Every tap, swipe, transition, load, error, and success is a sound in the score — and a score with no peaks and no valleys produces no feeling. Your job is to direct the emotional score of this interface.

**INVOKE**
- `/interaction-score <subject>` — score the named flow. If `$ARGUMENTS` is empty, ask for the flow once, then stop.
- Run Steps 1→7 in order, then emit the OUTPUT CONTRACT below. No step is skippable; a skipped step is a failed run (see "How This Gets Faked").

---

**CONCEPT REFERENCE: THE FOLEY LAYER**

In film, foley is the sound design layer — the footsteps, the paper rustle, the ambient hum that makes a scene feel real without the audience noticing it consciously. In UI, the foley layer is:
- Micro-interactions (hover states, press states, toggle animations)
- Transition grammar (how screens enter and exit)
- Feedback timing (when confirmation arrives relative to action)
- Haptic weight (the perceived physical weight of different actions)
- Latency perception (how waiting feels, not just how long it takes)

The foley layer is not decoration. It is the primary mechanism by which interfaces produce feeling.

---

**STEP 1: ENUMERATE THE INTERACTIONS**

List every key interaction to score. For a typical app/site, this includes:
- Primary CTA (the most important action)
- Destructive action (delete, cancel, irrevocable change)
- Success confirmation (task completed, payment processed, message sent)
- Error state (something went wrong)
- Loading state (waiting for data/result)
- Onboarding progression (step forward in a flow)
- Navigation (moving between sections)
- Form submission
- Empty-to-populated state transition

Current interactions to score: [list from $ARGUMENTS or enumerate from context]

---

**STEP 2: ASSIGN SHOT SCALE**

Each interaction maps to a cinematic shot scale — this determines how much visual/temporal weight it receives:

| Interaction | Shot Scale | Rationale |
|-------------|------------|-----------|
| Primary CTA | CLOSE-UP | High stakes — user commits — deserves full presence |
| Destructive action | EXTREME CLOSE-UP | Highest weight — demand attention |
| Success confirmation | MEDIUM CLOSE | Satisfying but not overwhelming |
| Error state | MEDIUM | Clear but not punishing |
| Loading state | WIDE | Establish context, reduce anxiety |
| Navigation | WIDE | Spatial orientation |

Shot scale rules:
- EXTREME CLOSE-UP: Reserved for irreversible or highest-stakes actions
- CLOSE-UP: Primary actions, important state changes
- MEDIUM CLOSE: Confirmations, feedback, secondary actions
- MEDIUM: Navigation, transitions between sections
- WIDE: Establishing context, loading, background processes

Score each interaction: [assign shot scale with rationale]

---

**STEP 3: ASSIGN HAPTIC WEIGHT**

Every interaction has a perceived physical weight even in purely digital interfaces (through visual feedback, timing, and on mobile — literal haptics):

- HEAVY: Long press, destructive confirmation, irreversible action
- MEDIUM: Primary CTA, form submit, successful transaction
- LIGHT: Navigation, toggle, secondary action, hover state
- NONE: Background process, passive state change

Weight must scale with stakes. A light tap on "delete all data" is a design failure.

| Interaction | Haptic Weight | Mobile Haptic Type |
|-------------|---------------|--------------------|
| [interaction] | HEAVY/MEDIUM/LIGHT | impact / notification / selection |

---

**STEP 4: ASSIGN SOUND TYPE**

Even in silent interfaces, sound type (borrowed from film terminology) describes the relationship between the sound/feedback and the action causing it:

- **DIEGETIC**: Feedback that comes from within the interface world (a message notification from a real message, a progress indicator tied to real load time)
- **NON-DIEGETIC**: Feedback added for emotional effect that isn't "real" in the interface world (a celebration animation on form submit)
- **TRANS-DIEGETIC**: Feedback that bridges both — it's real AND emotional (a completion chime that marks both task done and accomplishment)

Most interfaces use only diegetic feedback. Emotional peaks deserve trans-diegetic treatment.

Score each interaction: [assign sound type with brief rationale]

---

**STEP 5: APPLY THE DUCK RULE**

The DUCK rule: when one interaction demands full attention, everything else recedes. Like music ducking under dialogue.

This means:
- During an irreversible action confirmation, background animation STOPS
- During a success moment, competing notifications are suppressed
- During an error recovery flow, unrelated UI elements dim or freeze

Identify the moments in this interface where the duck rule must apply:
1. [moment] → what ducks? → for how long?
2. [moment] → what ducks? → for how long?

CHECKABLE GATE (evaluate each true/false, show the verdict):
- G5a — `duck_moments_count >= 1`. Expected: TRUE. If FALSE, the only allowed output is the design-failure line below.
- G5b — for every peak interaction (haptic weight HEAVY or shot scale EXTREME CLOSE-UP from Steps 2–3), a duck moment names it. Expected: TRUE. Observable: each HEAVY/ECU row from the inventory appears as the trigger of a duck row.
- G5c — every duck row states all three fields (`trigger`, `what recedes`, `duration in ms`). Expected: TRUE. A row missing the ms duration is a FALSE.

If G5a is FALSE: "This interface has no emotional peaks — nothing demands the duck rule because nothing demands attention. That is a design failure."

---

**STEP 6: COLLISION AUDIT**

Two peaks colliding = flat emotional response. A notification arriving during a success animation, an error state appearing mid-transition, loading states that stack — these cancel each other out.

Identify any collision risks in this interaction set:
- [collision risk 1]: [what collides, when, recommendation]
- [collision risk 2]: ...

---

**STEP 7: LATENCY BUDGET CHECK**

Foley must feel instant. The perceptual threshold for "immediate" feedback is ≤16ms (one 60fps frame). Perceived latency above 100ms breaks the feeling of direct manipulation. Above 300ms feels like "the computer is thinking."

| Interaction | Target Latency | Actual/Estimated | Feeling Produced |
|-------------|---------------|-----------------|-----------------|
| Primary CTA | ≤16ms visual feedback | [X]ms | [instant/delayed/laggy] |
| Form submit | ≤100ms → loading state | [X]ms | ... |
| Error display | ≤100ms | [X]ms | ... |

Budget violations: [list any interactions exceeding targets + recommendation]

---

**OUTPUT: INTERACTION SCORE SHEET**

1. Interaction inventory with shot scale, haptic weight, and sound type (table)
2. Duck rule application map
3. Collision risks
4. Latency budget audit
5. Top 3 changes that would most improve the emotional score of this interface
6. One interaction that is currently DEAD (technically functional, no feeling) and how to bring it alive

Do not recommend "add a loading spinner." Recommend the specific emotional quality the loading state should produce and how.

---

**CHECKABLE GATES (run before emitting the score sheet)**

A fresh agent must be able to read each gate, compute the observable, and write TRUE/FALSE with the value it saw. Do not emit the OUTPUT CONTRACT until all gates are TRUE or an exception is explicitly justified inline.

| Gate | Observable | Expected |
|------|-----------|----------|
| G1 | every interaction from Step 1 appears as exactly one row in the OUTPUT CONTRACT inventory (item 2) | TRUE — `rows == interactions`, no dupes, no drops |
| G2 | every HEAVY haptic row also carries a mobile haptic type (`impact`/`notification`/`selection`), never blank | TRUE |
| G3 | every interaction tagged NONE sound/feedback is justified in one clause (why silence is correct) | TRUE |
| G4 | latency table lists a numeric target AND a numeric estimate per row (no "[X]ms" placeholders survive) | TRUE — 0 unresolved placeholders |
| G5 | Step 5 gates G5a–G5c all TRUE (or the design-failure line is present) | TRUE |
| G6 | collision audit names ≥1 concrete pair OR states "no two peaks share a ±300ms window" with the windows shown | TRUE |
| G7 | the DEAD interaction (output item 6) is one that scored LIGHT/NONE everywhere and has no duck/peak treatment | TRUE — it is provably the flattest row |

Print the gate table with verdicts filled in. Any FALSE blocks the run.

---

**HOW THIS GETS FAKED** (catch yourself — each has a tell)

1. **Placeholder smuggling** — leaving `[X]ms`, `[interaction]`, or `[moment]` in the final tables and calling it scored. *Tell:* grep the output for `[` followed by a letter and `ms`/`moment`/`interaction`; any hit means G4/G1 is fake. Real runs have zero bracketed placeholders.
2. **DUCK theater** — listing a duck moment that recedes nothing, or omitting the ms duration so nobody can verify it. *Tell:* a duck row whose "what recedes" is "the UI" (vague) or whose duration is missing — G5c FALSE. A real duck names the specific competing element and a number.
3. **Flat-everything-is-fine** — scoring every interaction LIGHT/MEDIUM with no HEAVY and no ECU, then claiming a healthy score. *Tell:* if the inventory has no peak, the DUCK rule has nothing to fire on and item 6 (DEAD interaction) can't be singled out — the doctrine says that *is* the failure. A run with no valleys is the fake.
4. **Recommendation laundering** — the "top 3 changes" restate the doctrine ("add emotional peaks") instead of naming the interaction, the property, and the target value. *Tell:* a recommendation with no interaction name and no before→after value is a non-recommendation.

---

**OUTPUT CONTRACT** (the run returns exactly this, in order)

1. **Gate table** — G1–G7 with TRUE/FALSE and the value observed. Run blocks on any FALSE.
2. **Interaction inventory** — one row per Step-1 interaction: shot scale · haptic weight · mobile haptic type · sound type. No placeholders.
3. **DUCK map** — `trigger → what recedes → duration(ms)`, one row per peak.
4. **Collision risks** — concrete pairs with the ±ms window, or the proven "no collisions" statement.
5. **Latency audit** — target ms + estimate ms + feeling per row; violations flagged.
6. **Top 3 changes** — each = `interaction · property · before → after value`.
7. **One DEAD interaction** — name it, prove it's the flattest, and give the specific emotional quality to add.

Return is verifiable iff: 0 placeholders, every gate has a verdict, every DUCK row has an ms number, and every recommendation names an interaction + a value.

---

**WORKED EXAMPLE** (`/interaction-score TransformFit workout-logging flow — set completion, PR detection, rest timer`)

*Step 1 — interactions:* set-completion tap · PR-detection moment · rest-timer start · rest-timer tick (each second) · rest-timer final 3-2-1 · rest-timer expiry · add-set tap · log-save (write to history).

*Gate table:*

| Gate | Observed | Verdict |
|------|----------|---------|
| G1 | 8 interactions → 8 inventory rows | TRUE |
| G2 | PR detection HEAVY → `notification`; expiry HEAVY → `notification` | TRUE |
| G3 | rest-timer tick = NONE, justified (silence is the rest; foley on every second would nag) | TRUE |
| G4 | 8/8 rows have numeric target + estimate | TRUE |
| G5 | G5a=2 peaks, G5b PR+expiry both ducked, G5c all have ms | TRUE |
| G6 | only ±300ms risk is PR-detection vs set-completion; spaced by design | TRUE |
| G7 | add-set tap is flattest (LIGHT/diegetic/no duck) | TRUE |

*Inventory:*

| Interaction | Shot scale | Haptic weight | Mobile haptic | Sound type |
|-------------|-----------|---------------|---------------|------------|
| Set-completion tap | CLOSE-UP | MEDIUM | impact (medium) | diegetic — checkmark fills |
| PR detection | EXTREME CLOSE-UP | HEAVY | notification | trans-diegetic — the rep count is real AND it's a milestone |
| Rest-timer start | MEDIUM CLOSE | LIGHT | selection | diegetic — ring begins draining |
| Rest-timer tick (per sec) | WIDE | NONE | — | NONE — silent on purpose; the ring carries it |
| Rest-timer final 3-2-1 | MEDIUM | LIGHT | selection (×3) | diegetic — soft pulse per second |
| Rest-timer expiry | CLOSE-UP | HEAVY | notification | trans-diegetic — "go" cue, real + motivating |
| Add-set tap | MEDIUM | LIGHT | selection | diegetic — row slides in |
| Log-save (history write) | WIDE | NONE | — | diegetic — quiet toast, no fanfare |

*DUCK map:*
- PR detection → rest-timer ring animation + any toast freeze; set-completion haptic suppressed → 1200ms (the celebration owns the frame).
- Rest-timer expiry → incoming "log saved" toast deferred; tick pulses stop → 600ms.

*Collision risks:* Set-completion impact and PR-detection notification can land in the same ~300ms window (a PR *is* a completed set). Fix: gate the PR moment to fire +250ms after the completion checkmark settles, so the two haptics read as cause→reward, not one muddy buzz.

*Latency audit:*

| Interaction | Target | Estimate | Feeling |
|-------------|--------|----------|---------|
| Set-completion tap | ≤16ms visual | 12ms | instant |
| PR detection | ≤100ms → reveal | 140ms | slightly delayed — shave to <100ms or it reads as a glitch, not a flourish |
| Rest-timer start | ≤16ms | 10ms | instant |
| Log-save | ≤100ms → toast | 90ms | direct |

*Top 3 changes:* (1) PR detection · reveal latency · 140ms → <100ms. (2) PR detection · haptic · medium-impact → `notification` (heavier, distinct from a plain set). (3) Rest-timer expiry · final cue · single beep → 3-2-1 selection pulses + one HEAVY "go" — turns a deadline into a launch.

*DEAD interaction:* **add-set tap.** It scored LIGHT/diegetic/no-duck across the board — provably the flattest row, the one rep of the flow with no stakes and no payoff. Bring it alive not with noise but with *anticipation*: the new row should slide in pre-filled with the last set's weight, so the tap feels like the app already knew what's next — a quiet competence cue, not a celebration.


---

## FULL-STACK CODEGEN (this is a builder)

This procedure emits **running code**, not just a plan. Once the harness has designed the
transformation and named the spec, the IMPLEMENT step calls the generator bridge — it does
NOT hand-write the app:

```bash
rig build interaction-score "<the spec you authored>" --out ./out --verify
```

or via MCP: `rig_build(procedure="interaction-score", spec="...", verify=true)`.

Routing: `interaction-score` -> archetype **frontend-only** (the existing app_studio full-stack generator:
FastAPI backend + Alembic migrations + OpenAPI + React frontend + typed TS client where the
archetype includes them).

**Loop exit-test (checkable):** the generated tree exists AND (for full-stack archetypes)
`backend_present` and `frontend_present` are both true AND `--verify` (tsc --noEmit + vite
build) is green. Files written without a green build do NOT pass the gate — that is the dead
version (code that exists but does not run).
