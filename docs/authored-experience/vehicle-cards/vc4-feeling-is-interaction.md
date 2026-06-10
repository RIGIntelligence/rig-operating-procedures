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

**G1 — Peak Rarity Gate:** Count the number of close-up scale interactions in the product. If more than 5% of interactions score at close-up, BLOCK. The peaks are not rare enough to land.

**G2 — DUCK Gate:** For every close-up moment: does everything else recede? Run the UI in that state. Are there competing animations, badges, or motion elements demanding attention simultaneously? If yes, BLOCK.

**G3 — Latency Gate:** For every scored interaction: measure onset-to-feedback latency. If any interaction exceeds its hard ceiling (see table above), BLOCK.

**G4 — Genre Consistency Gate:** Does the scoring register (diegetic / non-diegetic / trans-diegetic) match the product's genre? A utility app with theatrical SFX is off-genre. A creative tool with sterile silent state changes is off-genre. State the genre, score to it, or BLOCK.

**G5 — Haptic Pairing Gate (mobile):** Every heavy haptic must have a corresponding visible state change. If the heavy haptic fires and the screen doesn't change, BLOCK.

**G6 — Valley Gate:** Is there at least one authored high-friction interaction — a moment where the system slows the user down on purpose (irreversible action warning, destructive confirm)? If every interaction is equally smooth, the product has no valleys. BLOCK.

**G7 — Default-Cleared Gate:** No interaction ships at default animation library settings. Every scored interaction has a defined duration, easing curve, and scale that was chosen, not accepted. If you can't state why you chose the easing curve, it wasn't chosen. BLOCK.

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

## INVOCATION

```bash
/score-interaction [interaction-type] [shot-scale] [diegetic-layer]

# Examples:
/score-interaction form-submit close-up trans-diegetic
/score-interaction upload-progress medium non-diegetic
/score-interaction delete-confirm close-up diegetic
```

The invocation produces: animation spec (duration, easing, scale), haptic spec (level), sound/hum spec (register, duration), latency target, and the gate checklist for this specific interaction.

---

*Vehicle Card 4 — extends 00-ROOT-DOCTRINE.md. The Feeling IS the Interaction.*
