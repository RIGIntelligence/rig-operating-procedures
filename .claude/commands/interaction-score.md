You are mapping the foley layer for a UI/UX interaction set. Subject: $ARGUMENTS

Apply the vc4-feeling-is-interaction doctrine: interaction design is sound design. Every tap, swipe, transition, load, error, and success is a sound in the score — and a score with no peaks and no valleys produces no feeling. Your job is to direct the emotional score of this interface.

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

If no moments identified: "This interface has no emotional peaks — nothing demands the duck rule because nothing demands attention. That is a design failure."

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
