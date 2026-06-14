You are designing or auditing the protagonist journey for an app. Subject: $ARGUMENTS

Apply the vc2-experience-is-app doctrine: the app is not a tool. It is a transformation machine. Every screen, every state, every empty state is a beat in the protagonist's journey. Author it accordingly.

---

**STEP 1: DEFINE THE PROTAGONIST**

Every app has a protagonist — the user at a specific moment in their life, with a specific problem.

- WHO: Not a demographic. A person in a moment. "The founder at 11pm who just lost a deal and doesn't know why."
- WHAT THEY WANT: The surface desire (what they think they need)
- WHAT THEY NEED: The deeper transformation (what would actually change their situation)
- WHAT STANDS IN THEIR WAY: The antagonist (their own habits, their fear, complexity, time)

Protagonist defined: [name the specific person-in-a-moment]

---

**STEP 2: MAP THE 5 KEY EMOTIONAL MOMENTS**

These are the non-negotiable beats of every app's arc. Score each one:

**Moment 1: First Launch**
- Current state: What does the user feel 10 seconds after first open?
- Target state: [wonder / clarity / excitement / trust]
- Emotional altitude: [0-100]
- Dead version: A splash screen and a permission request
- Alive version: An immediate signal that this app knows what matters to them

**Moment 2: First Value**
- How quickly does the user experience something genuinely useful?
- The gap between install and first value is where most apps die
- Target: First value delivered in ≤ [X] actions
- Current gap: [audit or spec]
- Emotional altitude at first value: [0-100]

**Moment 3: First Error**
- This is the most under-designed moment in most apps
- An error is a narrative beat — it can be handled like a director would handle a setback: "here's what happened, here's what it means, here's your next move"
- Current error handling: [describe]
- Emotional altitude at first error: [0-100]
- Target: Error feels like a guide, not a failure

**Moment 4: First Mastery**
- The moment the user does something they couldn't do before
- This is the peak of the app's arc — the protagonist proves they've grown
- Is this moment deliberately designed or accidental?
- How does the app acknowledge/celebrate mastery? (Not a confetti animation — something with meaning)
- Emotional altitude at first mastery: [0-100]

**Moment 5: Return After Absence**
- What happens when a user comes back after 3 days away?
- Does the app remember where they were? Does it orient them?
- Does it feel like a relationship or a cold terminal?
- Emotional altitude on return: [0-100]

---

**STEP 3: PLACE THE DELIBERATE VALLEY**

Onboarding friction that makes the unlock feel earned is NOT a UX problem. It is a narrative decision. The valley in an app is the moment where the user is asked to invest — to trust — before they've received full value. This investment is what creates ownership and retention.

- Valley location in the journey: [where in onboarding/first use]
- Valley type: [setup effort / learning curve / commitment ask / vulnerability / customization]
- Valley depth: [how hard should it be? If it's too easy, there's no earned peak]
- What makes the valley WORTH IT: [what does the user unlock by passing through it?]

Anti-pattern: skipping the valley to reduce friction. Apps that eliminate all friction also eliminate all ownership. The user invested nothing, so they'll leave for nothing.

---

**STEP 4: EMPTY STATE = INCITING INCIDENT**

The empty state is not a placeholder. It is the inciting incident of the protagonist's journey — the moment they enter the story. It must:
1. Make the user feel the gap (the problem)
2. Make the solution feel achievable (not overwhelming)
3. Give them ONE clear first move

Audit or design the empty state:
- Current/intended empty state: [describe]
- Does it produce a feeling? [YES / NO]
- Does it give one clear first move? [YES / NO]
- Emotional altitude: [0-100]
- Dead version: "You haven't added anything yet." (No feeling. No direction.)
- Alive version: [design it]

---

**STEP 5: RETENTION CHECK**

The transformation must stick. Ask:
1. Does the app create a new habit or just serve an old one?
2. What does the user's life look like AFTER they've mastered this app?
3. Is that future self visible from within the app?
4. What is the re-engagement trigger — the thing that brings them back?

Retention mechanism: [name it]
Future self signal: PRESENT / MISSING

---

**OUTPUT: THE APP ARC BRIEF**

Deliver a director's brief for the app — or the gap analysis if auditing an existing one:

1. Protagonist definition (one paragraph — specific person in a specific moment)
2. 5-moment emotional map (table format with altitude scores)
3. Valley design (where, what type, depth, unlock)
4. Empty state recommendation
5. Retention mechanism
6. Single most important change/decision

Format as a brief, not a report. Directorial. Opinionated. Specific.

---

**OUTPUT CONTRACT (the run is invalid unless ALL of these are present)**

The command MUST return, in this order:

1. `PROTAGONIST:` one paragraph, names a person + a timestamped moment (a clock time or a calendar event), states want vs. need vs. antagonist. No demographic-only descriptions.
2. `EMOTIONAL MAP:` a markdown table with exactly 5 rows (Moments 1–5), columns: Moment | Current altitude | Target altitude | Dead version | Alive version. Every altitude is an integer 0–100.
3. `VALLEY:` location + type (one of: setup effort / learning curve / commitment ask / vulnerability / customization) + depth + the named unlock.
4. `EMPTY STATE:` the rewritten alive version + the ONE first move it offers.
5. `RETENTION:` named mechanism + `Future self signal: PRESENT | MISSING`.
6. `KEYSTONE CHANGE:` exactly one sentence naming the single highest-leverage change.
7. `SELF-SCORE:` the gate table from below with PASS/FAIL per row.

If auditing rather than designing, every altitude is the *observed* value and each Alive version is the *gap-closing* recommendation.

---

**CHECKABLE GATES (a fresh agent evaluates each as true/false against the output above)**

| # | Gate (observable) | Expected value | PASS condition |
|---|---|---|---|
| G1 | Protagonist contains a clock time or named calendar event | true | A specific moment is stamped, e.g. "11:40pm Sunday after film" |
| G2 | Protagonist states want ≠ need (two distinct sentences) | true | Surface desire and deeper transformation are different |
| G3 | Emotional map row count | 5 | Exactly 5 moment rows, none merged or dropped |
| G4 | Every altitude is an integer 0–100 | true | No blanks, no ranges like "70-80", no "[0-100]" placeholders |
| G5 | At least one moment has target − current ≥ 25 | true | The brief identifies a real altitude gap to close |
| G6 | Valley type ∈ {setup effort, learning curve, commitment ask, vulnerability, customization} | true | One of the five, not invented |
| G7 | Valley names a concrete unlock (not "value") | true | The unlock is a specific capability/state |
| G8 | Empty state offers exactly ONE first move | 1 | Not zero, not a menu of three |
| G9 | Retention line ends in PRESENT or MISSING | true | Literal token present |
| G10 | KEYSTONE CHANGE is one sentence | 1 | No list, no "and also" |

A run with any FAIL row is not done — fix and re-emit.

---

**HOW THIS GETS FAKED (and the tell)**

1. **Placeholder altitudes left as `[0-100]`.** Agent copies the template scaffolding instead of committing to numbers. *Tell:* search the output for `[` or `0-100` — if either survives, G4 fails.
2. **Demographic protagonist ("ambitious recruits aged 16-18").** Agent describes a segment, not a person in a moment. *Tell:* no clock time / named event → G1 fails; want and need collapse into one line → G2 fails.
3. **The valley gets deleted "to reduce friction."** Agent claims a frictionless onboarding is the design. *Tell:* Valley depth reads "none / instant" and no unlock is named → G7 fails. The doctrine treats removed friction as removed ownership.
4. **Confetti-as-mastery.** Agent designs Moment 4 as a generic celebration animation. *Tell:* the Alive version mentions confetti/badges/toasts with no protagonist-specific meaning → it is a Dead version mislabeled Alive; reviewer marks Moment 4's alive column unmet.

---

**WORKED EXAMPLE — `/app-arc Alex Recruiting / Jacob (OL/DL)`**

`$ARGUMENTS` = `Alex Recruiting / Jacob (OL/DL)`

PROTAGONIST: Jacob, a junior offensive/defensive lineman, 10:50pm on a Sunday after rewatching his own game film for the third time, knowing he played well but having no idea which of the 200 college programs would even open his email. He *wants* a list of coaches to contact. He *needs* proof — a believable, coach-legible case that he belongs at a specific tier — and the discipline to send it consistently. The antagonist is the silence: he sends, hears nothing, assumes it means no, and quits before the season that would have gotten him recruited.

EMOTIONAL MAP:

| Moment | Current | Target | Dead version | Alive version |
|---|---|---|---|---|
| 1 · First Launch | 35 | 80 | "Create your recruiting profile" form | "You're a 6'4" OL with a 5.1 forty. Here are 12 programs already recruiting that exact profile." — instant evidence the app sees him |
| 2 · First Value | 40 | 85 | Empty coach list to fill in manually | One coach-ready outreach email drafted from his real film + measurables, in ≤2 actions |
| 3 · First Error | 20 | 70 | "Email failed to send." | "Coach Reyes's inbox bounced — he moved to Tulsa in March. Here's his new address; want to resend?" — the setback becomes a scouting update |
| 4 · First Mastery | 30 | 90 | A "10 emails sent!" badge | The first coach *replies* — and the app surfaces "This is a D2 program that took 3 linemen last cycle. Here's how to answer so you stay in the funnel." |
| 5 · Return After Absence | 25 | 80 | App opens to the same empty dashboard | "Welcome back. While you were out, 2 coaches viewed your film and a JUCO camp near you opened registration. Pick up where you left off: 1 reply waiting." |

VALLEY: Located at first-use, right after launch — *before* the app will draft outreach, Jacob must upload 3 real film clips and enter verified measurables (height, weight, forty, bench). Type: **vulnerability** (he has to expose his actual tape and numbers, which can read as "not good enough"). Depth: meaningful — ~10 minutes and the small fear of seeing his profile judged. Unlock: a coach-legible scouting card the app uses to match him to the *right tier* of programs, so his outreach lands as credible instead of spray-and-pray. Skipping it would let him send generic emails that coaches ignore — the exact silence that is his antagonist.

EMPTY STATE: Not "No coaches added yet." Instead: a single populated example — "Here's what Coach Mills at a D2 program sees when you reach out. Want yours to look like this? Add your first clip." One first move: **Add your first film clip.**

RETENTION: The reply-and-respond loop — every coach view or reply is a re-engagement trigger pushed as a notification ("A coach watched 40 seconds of your pass-pro clip"), and the app shows the *future self* explicitly: a recruiting timeline that visibly advances rung by rung (cold list → first view → first reply → camp invite → offer). Future self signal: PRESENT.

KEYSTONE CHANGE: Replace the blank profile-builder first launch with an immediate, measurables-driven program match so Jacob sees proof the app understands his specific game in the first 10 seconds.

SELF-SCORE:

| # | PASS/FAIL |
|---|---|
| G1 | PASS — "10:50pm on a Sunday after rewatching his own game film" |
| G2 | PASS — wants a coach list; needs coach-legible proof + sending discipline |
| G3 | PASS — 5 rows |
| G4 | PASS — all altitudes integers 0–100 |
| G5 | PASS — Moment 4: 90 − 30 = 60 |
| G6 | PASS — valley type = vulnerability |
| G7 | PASS — unlock = tier-matched coach-legible scouting card |
| G8 | PASS — one first move: "Add your first film clip" |
| G9 | PASS — ends in PRESENT |
| G10 | PASS — one sentence |


---

## FULL-STACK CODEGEN (this is a builder)

This procedure emits **running code**, not just a plan. Once the harness has designed the
transformation and named the spec, the IMPLEMENT step calls the generator bridge — it does
NOT hand-write the app:

```bash
rig build app-arc "<the spec you authored>" --out ./out --verify
```

or via MCP: `rig_build(procedure="app-arc", spec="...", verify=true)`.

Routing: `app-arc` -> archetype **a4** (the existing app_studio full-stack generator:
FastAPI backend + Alembic migrations + OpenAPI + React frontend + typed TS client where the
archetype includes them).

**Loop exit-test (checkable):** the generated tree exists AND (for full-stack archetypes)
`backend_present` and `frontend_present` are both true AND `--verify` (tsc --noEmit + vite
build) is green. Files written without a green build do NOT pass the gate — that is the dead
version (code that exists but does not run).
