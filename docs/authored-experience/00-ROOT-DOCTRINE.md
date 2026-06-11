# THE FELT TRANSFORMATION IS THE PRODUCT — Root Doctrine

> All other authored-experience documents are vehicles for this one truth.
> Violating any rule here means shipping a dead thing. We refuse to ship dead things.

---

## PRIME DIRECTIVE

**We refuse to ship dead things.**

A dead thing is technically correct and emotionally inert. It passes QA. It hits Lighthouse 95. It has zero typos. And the person who encounters it feels nothing and does nothing.

A living thing moves the needle. The visitor's state at exit is measurably different from their state at entry — they feel something, decide something, believe something they didn't before.

The artifact (the website, the app, the process, the pitch) is only ever the vehicle. The felt transformation is the product. If the transformation didn't happen, nothing shipped.

---

## THE RENDER FORMULA

```
THE [ESSENCE] IS THE [VEHICLE]
```

- The Story IS the Website.
- The Experience IS the App.
- The Outcome IS the Process.
- The Arc IS the Pitch.
- The Transformation IS the Campaign.

Apply this formula to any output before you start building. If you cannot complete the sentence with a felt transformation as the essence, you are not ready to build. You are about to make a dead thing.

---

## SIX PRIMITIVES

Every authored experience is built from six primitives. Skip one and the output loses its spine.

### 1. PRIMITIVE — Smallest Meaningful Unit
The atomic beat that carries emotion. In a website: a single scene (hero, proof, CTA). In an app: a single interaction (empty state, first value, error recovery). In a process: a single step with stakes.

**Rule:** Every primitive must earn its place. Ask: does this beat move the needle? If the answer is "it's just there," cut it.

### 2. ARC — The Emotional Journey
Why: every output has an emotional arc, whether you author it or not. If you don't author it, it flat-lines. A flat line is a dead thing.

**Arc shape:** Entry State → Valley → Midpoint Win → Peak → Exit State

The valley is not optional. Contrast is the mechanism that makes peaks land. A peak without a valley is noise.

**Altitude range:** −30 (dread, confusion, shame) to +30 (awe, certainty, belonging). Author the altitude per beat, not just the final destination.

### 3. GRAMMAR — Transition Rules
How beats connect. Cut grammar kills pacing; abrupt grammar shocks; smooth grammar disappears (which is correct). Grammar types:
- **Cut-on-action** — transition mid-motion, momentum carries through
- **Match-cut** — two beats share a visual/conceptual echo; link them
- **J-cut / L-cut** — next beat's signal starts before current beat ends; prevents dead air
- **Smash-cut** — hard break for emphasis or humor; use once per output, maximum
- **Montage** — compress dead time (waiting, status-checking, re-explaining) into nothing

**Rule:** Every transition must be authored. No transition should happen by accident.

### 4. CONTRACT — What the Output Must Deliver
The output contract is not a feature list. It is a transformation promise: entry state, exit state, emotional arc, and the single most important thing the audience must feel.

Template:
```
ENTRY STATE : [what they feel/believe/know walking in]
EXIT STATE  : [what they feel/believe/know walking out]
ARC         : [the emotional journey between — including valley]
VEHICLE     : [the artifact carrying the arc]
GATE        : [the observable proof the transformation happened]
```

If you cannot fill every field, you don't have a contract. You have a scope document. Scope documents produce dead things.

### 5. CREW — Who Owns What
The Director owns the arc. The Director's job is to hold the emotional shape of the whole output and reject anything off-genre before it reaches the audience.

Supporting roles own their domain but serve the arc, not their own aesthetic preference.

**Hard rule:** If the Director position is vacant, the arc dies. Committee ownership of arc = no arc. Assign a Director before you start building.

Crew structure:
- **Director** — arc integrity, output contract owner, final gate authority
- **Cinematographer** — visual grammar, scene-to-scene altitude coherence
- **Sound/Tone** — language, copy, score; emotional underlay
- **Editor** — pacing, dead time removal, transition quality
- **QA** — gate execution; reports pass/fail, does not negotiate

### 6. GATES — What Blocks Shipping
Gates are binary. Pass or fail. No partial credit. No "mostly there." A gate that negotiates is not a gate — it is theater.

**Universal gates (every vehicle).** Each gate is written so a fresh agent can evaluate it true/false against artifacts on disk — no interpretation, no vibes:

- [ ] **Arc gate:** A written altitude table exists with one signed number (−30 to +30) per beat, and |exit altitude − entry altitude| ≥ 15. FAIL if any beat has no number or the delta is < 15.
- [ ] **Valley gate:** At least one beat in the altitude table is scored ≤ −10, and it appears before the first beat scored ≥ +10. FAIL if no beat ≤ −10 exists, or it comes after the peak.
- [ ] **Midpoint win gate:** A beat scored ≥ +5 appears in the table after the valley beat and before the peak beat. FAIL if the curve goes straight from valley floor to peak.
- [ ] **Contract gate:** All 8 fields of the output contract contain specific content. FAIL if any field is empty, contains "TBD", a bracket placeholder, or restates the request instead of describing audience state.
- [ ] **Director gate:** The contract names exactly one Director, and a dated sign-off line from that Director exists in the contract document. FAIL if the field names a team, or no dated sign-off exists.
- [ ] **Dead-time gate:** A cut-test log exists with one line per surviving beat in the form "if cut, X breaks." FAIL if any beat lacks an entry, or any entry reads "provides context" or equivalent.

Vehicle-specific gates live in each Vehicle Card.

---

## UNIVERSAL SKELETON

Every output, regardless of vehicle, is built in this order:

```
PRIMITIVE  → identify the atomic beats; cut anything that doesn't earn its place
ARC        → author the altitude curve; plot entry, valley, midpoint win, peak, exit
GRAMMAR    → decide every transition type before building; no accidental cuts
CONTRACT   → fill the output contract template; this is the gate document
CREW       → assign Director; assign supporting roles; no ownership gaps
GATES      → write explicit pass/fail conditions before the first line of build
```

Do not reverse this order. Building before arc = guaranteed dead thing. Building before contract = scope drift. Building before gates = unfalsifiable output.

---

## WORKED EXAMPLE — Universal Skeleton, End to End

Real run: **the IdeaWake engagement deck.** Client: IdeaWake (CEO: Coby), enterprise idea-management SaaS. Audience: VP of Innovation / Head of Continuous Improvement at 10,000+-employee companies (AbbVie / Kroger / US Bank tier). Job: move a buyer who has already watched an internal idea program die from polite skepticism to a booked working session. No RIG pricing or branding in the asset.

### PRIMITIVE pass — cut test applied to every candidate beat

| # | Beat | Verdict | If cut, what breaks |
|---|------|---------|---------------------|
| 1 | Cold open: "Your last idea program collected 400 ideas and implemented 6." | KEEP | No recognition; buyer stays in polite-vendor-meeting mode |
| 2 | The graveyard: the 3 reasons idea programs die (no owner, no evaluation SLA, no implementation loop) | KEEP | Valley collapses; the peak has nothing to resolve |
| 3 | The cost: $4.8M/yr in unimplemented frontline savings at a 12,000-person company, math shown on-slide | KEEP | Stakes stay abstract; valley too shallow to land the peak |
| 4 | Micro-case: a warehouse picker's idea at a grocery-tier client, shipped in 30 days, $240K saved | KEEP | No midpoint win; buyer exits the valley with no evidence anyone survives it |
| 5 | The mechanism: capture → evaluation SLA → named implementation owner, one accountability-loop diagram | KEEP | Belief has no structure to attach to; the micro-case reads as luck |
| 6 | Proof wall: 6 enterprise logos + 3 metric outcomes (ideas implemented, days-to-decision, $ captured) | KEEP | One story reads as anecdote; pattern proof missing |
| 7 | The mirror: "your first 90 days" timeline with blank cells where their numbers go | KEEP | Transformation stays about other companies; no self-projection |
| 8 | CTA: book the 90-minute working session | KEEP | Arc has no exit door |
| — | "About Ideawake" company-history slide | CUT | Nothing breaks. That is the verdict. |
| — | Full feature tour (11 slides) | CUT | Nothing the mechanism diagram doesn't already carry |
| — | Pricing table | CUT | Nothing; pricing before belief re-anchors the meeting to cost |

### ARC — authored altitude per beat

| Beat | Altitude | Why |
|------|----------|-----|
| 1 Cold open | −8 | Recognition stings; the buyer has lived this number |
| 2 Graveyard | −15 | Their private suspicion said out loud, with structure |
| 3 The cost | −20 | Valley floor: failure now has a dollar figure and a yearly clock |
| 4 Micro-case | +8 | Midpoint win: one named person, one shipped idea, 30 days |
| 5 Mechanism | +12 | Belief forms: the outcome has machinery, not magic |
| 6 Proof wall | +18 | Peak: the pattern holds at their tier |
| 7 The mirror | +22 | Peak extends: it is now about them |
| 8 CTA | +20 | Exit: decided, momentum intact |

Delta entry→exit: 28 points. Arc gate passes.

### GRAMMAR — every transition authored

| Transition | Type | Mechanism |
|------------|------|-----------|
| 1→2 | Match-cut | The dead spreadsheet on slide 1 becomes the first headstone in the graveyard |
| 2→3 | Cut-on-action | The third cause of death rolls directly into its dollar cost, mid-sentence |
| 3→4 | Smash-cut | From the $4.8M figure to one employee's name and face. The single permitted smash-cut |
| 4→5 | J-cut | Mechanism language starts inside the story: "what made that 30 days possible was…" |
| 5→6 | Montage | Three case studies compressed into one proof wall; no per-logo narration |
| 6→7 | Match-cut | A client's 90-day chart becomes the prospect's blank 90-day chart |
| 7→8 | Cut-on-action | The mirror ends mid-momentum into the booking ask; no summary slide |

### CONTRACT — filled

```
ENTRY STATE  : VP of Innovation, 10K+ employees; believes idea programs are HR theater
               because their last one collected 400 ideas and implemented 6; polite,
               skeptical, mentally comparing IdeaWake to "do nothing."
EXIT STATE   : Believes idea-program failure is a pipeline-accountability problem, not
               an employee-apathy problem; can name the 3 failure causes unprompted;
               books the 90-minute working session.
ARC          : −8 recognition → −20 cost valley → +8 midpoint win (30-day micro-case)
               → +18/+22 proof-and-mirror peak → +20 decided exit.
VEHICLE      : 12-slide deck, presented live by Coby; leave-behind PDF.
DIRECTOR     : Mike Rodgers (arc integrity); Coby approves claims and genre fit.
NEEDLE METRIC: Working-session booking rate from deck meetings — target ≥ 40%
               (old-deck baseline: 15%).
GATE         : Two cold dry-run listeners both name the 3 failure causes unprompted
               AND rate "would you book?" ≥ 8/10; altitude table shows valley ≤ −12
               and peak ≥ +15.
NOT SHIPPING : Pricing table, feature tour, company history, any RIG branding.
```

### CREW

- **Director** — Mike: owns contract, altitude table, final gate authority.
- **Cinematographer** — deck-studio: one visual system, sourced from IdeaWake's brand, all 12 slides.
- **Sound/Tone** — copy in plain enterprise voice; innovation-buzzword count target: zero.
- **Editor** — holds the 12-slide cap; kills any summary or transition slide.
- **QA** — forge-qa runs the dry-run gate, reports pass/fail, does not negotiate.

### GATES — run result

First dry run FAILED: listener 2 named only 2 of 3 failure causes (the "no evaluation SLA" cause was buried in slide 2's footer). Fix: promoted it to its own headstone. Second dry run PASSED: 3/3 and 3/3 causes named, "would book" scores 8 and 9. Director sign-off dated, deck shipped. That first failure is the point — a gate that never fails was never a gate.

---

## THREE TESTS FOR ALIVENESS

Run these on any output before shipping. All three must pass.

**Test 1 — Did the needle move?**
Compare measurable entry state to measurable exit state. "The visitor felt something" is not measurable. "The visitor's stated confidence went from 2/10 to 8/10" is. Choose a real metric per vehicle (time-to-first-value, scroll depth to CTA, process completion rate, etc.) and verify it moved.

**Test 2 — Did the valley land the peak?**
Find the lowest-altitude beat. Now find the highest. Is the peak credibly higher because of the valley? Remove the valley mentally — does the peak still land? If yes, the valley was decoration, not structure. Rebuild.

**Test 3 — Would removing any beat be felt?**
Take every primitive. Ask: if I cut this, does the arc break? If the answer is "no, it would be fine," the beat is dead weight. Cut it. This test is recursive — run it until every surviving beat is load-bearing.

### Scoring the Three Tests — numeric, anchored

Each test is scored 1–10. **Ship requires all three ≥ 6. Any score < 6 is a BLOCK.** "Mostly there" is a fail.

**Test 1 — Needle Movement Score**
- **2** — No measurable entry or exit state defined; the only claim is "they'll feel more confident."
- **5** — Entry and exit states named and a metric chosen, but no baseline measured; movement is asserted, not observed.
- **8** — Baseline and post both measured on the contract's named metric, on a real audience sample; movement meets or beats the pre-declared target.

**Test 2 — Valley Integrity Score**
- **2** — No beat below 0 altitude; everything positive, reassuring, professionally competent.
- **5** — A valley exists, but mentally removing it leaves the peak intact. Decoration, not structure.
- **8** — Valley ≤ −12 in the altitude table; the peak's content explicitly references the valley's stakes (remove the valley and the peak collapses); the stakes are real, not manufactured.

**Test 3 — Load-Bearing Score**
- **2** — No cut test was run; the beat list is a feature list with stage directions.
- **5** — Cut test run, but 25% or more of surviving beats were kept on "it provides context" reasoning.
- **8** — Every surviving beat has a written one-line "if cut, X breaks," and at least one beat was actually cut during the audit. An audit that cuts nothing audited nothing.

---

## FLAT LINE = DEAD (the single most common failure)

A flat-line output has:
- No valley (everything is positive, reassuring, professionally competent)
- No altitude movement (the audience feels the same at exit as at entry)
- No contrast (all beats at the same emotional register)
- Technical correctness as the primary success criterion

Flat lines are produced by:
- Building from a feature list instead of an arc
- Optimizing for "professional" over "felt"
- Having no Director (the committee smooths all edges)
- Skipping the valley because it feels risky

The flat line is not a conservative choice. It is a guaranteed miss. Dead things don't convert, don't retain, don't get remembered.

---

## VALLEYS BEFORE PEAKS — the contrast law

The law: **contrast is the mechanism that makes peaks land.** A peak without a valley is noise the audience has already tuned out.

Valley types:
- **Confusion valley** — audience faces a hard truth or a gap in their current belief
- **Friction valley** — the path forward requires effort (earned passage)
- **Stakes valley** — cost of failure made vivid
- **Empathy valley** — shared struggle acknowledged before resolution offered

Valley rules:
- Author the valley, don't let it happen by accident
- Valley must be felt, not implied
- Valley must be earned by the peak — don't manufacture suffering, surface real stakes
- Valley depth determines peak height; shallow valley = modest peak

---

## MEMORY RULES

No durable memory without:
1. **Provenance** — where did this come from? (source, session, gate result)
2. **Gate** — what gate did this pass? (arc gate, contract gate, etc.)
3. **Scope** — what vehicle/context does this apply to?

Memory without these three fields is noise. It will be retrieved and applied to the wrong vehicle.

---

## OUTPUT CONTRACT TEMPLATE

Fill before every build. Reference throughout. Present at ship.

```
ENTRY STATE  : [what the audience feels/believes/knows walking in — be specific]
EXIT STATE   : [what they feel/believe/know walking out — be specific, not vague]
ARC          : [emotional journey: entry → valley → midpoint win → peak → exit]
VEHICLE      : [the artifact: website, app, process, pitch, etc.]
DIRECTOR     : [named human or agent responsible for arc integrity]
NEEDLE METRIC: [the observable, measurable proof the transformation happened]
GATE         : [what must be true to ship — explicit pass/fail conditions]
NOT SHIPPING : [what is explicitly out of scope for this output]
```

---

## THE DIRECTOR STANCE

The Director is not the project manager. The Director is not the QA lead. The Director is the person who holds the emotional shape of the entire output and has authority to reject anything that breaks the arc — before it reaches the audience.

Director responsibilities:
- Write and own the output contract
- Author the altitude curve before build begins
- Review every primitive against the arc, not against personal preference
- Reject off-genre output (beautiful but wrong genre; technically correct but arc-breaking)
- Call the valleys; resist the organizational pressure to smooth them out
- Sign the Director gate before shipping

Director anti-patterns:
- Delegating arc ownership to the crew ("just make it feel good")
- Approving individual beats without checking arc coherence
- Letting timeline pressure skip the valley ("we don't have time for that beat")
- Accepting "it looks great" as a gate pass

---

## ANTI-PATTERNS — What Dead Looks Like

**The Feature Parade:** output organized as a list of capabilities. Each capability gets equal emphasis. No arc. No valley. No stakes. Entry state = exit state.

**The Professional Competence Trap:** output designed to convey trustworthiness and expertise. All positive. Smooth. No friction. No felt stakes. Technically impressive. Emotionally inert.

**The Beautiful Flat Line:** 95 Lighthouse, award-tier animation, zero needle moved. The "Wow Gate" catches this: does the audience feel transformed, or just impressed?

**The Committee Smoothing:** every edge filed down by stakeholder feedback. The valley removed because someone was uncomfortable. The peak softened because it felt too bold. The result: nothing.

**The Spec Without Arc:** every feature documented, every user story written, no output contract filled. Build begins without a Director. The arc dies in sprint 1.

---

## HOW THIS GETS FAKED

The doctrine's motions get performed without its substance. Five known fakes, each with its observable tell:

**1. The retrofit contract.** Build first, fill the output contract afterward to match what got built. *Tell:* the contract file's creation timestamp is later than the first build commit, and the entry/exit states describe the artifact's features rather than the audience's state.

**2. The cosmetic valley.** One "challenge" beat inserted so the valley gate ticks, but nothing downstream depends on it. *Tell:* delete the valley beat and re-read — no later beat changes, the peak still "lands." A structural valley leaves a hole; a cosmetic one leaves nothing.

**3. The phantom Director.** A name sits in the Director field; no direction ever happened. *Tell:* zero recorded rejections or change requests from the Director across the entire build. A Director who rejected nothing directed nothing.

**4. The vanity needle.** The metric is chosen after launch from whatever happened to move. *Tell:* the needle metric in the ship report differs from the needle metric in the pre-build contract, or the contract's metric field was edited post-launch (check the diff).

**5. Altitude theater.** The altitude table is drawn from the author's intention and never tested against an actual read. *Tell:* the chart's author and the artifact's author are the same person and no cold reader ever scored a single beat. Self-reported altitude is fiction with axes.

---

## RECORD AFTER EVERY RUN

Append one entry per skeleton run to `docs/authored-experience/learning-log.md`. Durable patterns (a fake caught twice, a gate that keeps failing the same way) get promoted to project memory.

| Field | What goes in it |
|-------|-----------------|
| `artifact` | Vehicle + identifier (e.g., "deck / ideawake-engagement-v2") |
| `contract_fill` | Fields filled with specifics, out of 8 |
| `aliveness` | T1 / T2 / T3 scores, e.g., "7 / 8 / 6" |
| `needle` | Baseline → measured exit on the contract metric |
| `gate_result` | Which gates ran, which failed first, what fixed it |
| `drift_note` | One line: where the build fought the arc hardest |

---

## EDGE RULES — when NOT to run this

**Skip the doctrine entirely for:** artifacts with no human audience encountering them as an experience — cron jobs, schema migrations, internal plumbing; legally constrained copy where the reader's "transformation" is not yours to author; production hotfixes.

**The degenerate case:** arc machinery applied to a 3-line error message or a utility README produces melodrama, not transformation. If total audience contact is under ~10 seconds, the full skeleton is overhead — the valley has no room to resolve and reads as manipulation.

**Minimum viable version** (for low-stakes outputs — use this instead of skipping wholesale):
1. Name the entry state and exit state, one line each.
2. Name one real valley and what resolves it.
3. Name one measurable aliveness signal.
4. One cold reader confirms they felt the dip and the lift.
If you can't fill those four lines, the full skeleton wouldn't have saved you.

---

## COMMAND

```bash
/authored-experience [vehicle] [entry-state] [exit-state]
```

Arguments:
- `vehicle` — website | app | process | pitch | campaign
- `entry-state` — what the audience feels walking in (e.g., "uncertain, comparing options")
- `exit-state` — what they feel walking out (e.g., "decided, ready to book a call")

Example:
```bash
/authored-experience website "uncertain, not sure if RIG is right" "decided, booking a call"
```

This command invokes the full authored-experience pipeline: output contract → arc draft → primitive identification → crew assignment → gate definition → build approval.

---

## POINTERS TO VEHICLE CARDS

| Vehicle | File | Formula |
|---------|------|---------|
| Website | `vehicle-cards/vc1-story-is-website.md` | The Story IS the Website |
| App | `vehicle-cards/vc2-experience-is-app.md` | The Experience IS the App |
| Process | `vehicle-cards/vc3-outcome-is-process.md` | The Outcome IS the Process |

Each Vehicle Card inherits all rules from this root doctrine and adds vehicle-specific primitives, grammar, gates, and anti-patterns.

---

*Root Doctrine v1.1 — adds the IdeaWake worked skeleton, anchored aliveness rubrics, checkable gates, fake-detection, telemetry, and edge rules. All vehicle cards supersede nothing here — they extend it.*
