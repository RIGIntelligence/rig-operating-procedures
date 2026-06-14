You are running a full Authored Experience audit on a website. Subject: $ARGUMENTS

A website is not a brochure. It is a scored, directed journey from entry state to exit state. Apply the vc1-story-is-website doctrine: the story IS the website, and the website IS the story.

---

**STEP 1: ESTABLISH THE TRANSFORMATION**

Before auditing any section, name:
- VISITOR ENTRY STATE: What does the visitor believe/feel/know when they arrive? (Be specific — not "they're interested" but "they're skeptical that this is different from the 4 other tools they've tried")
- INTENDED EXIT STATE: What should they believe/feel/be ready to do when they leave?
- GAP: How large is the transformation required? (This determines how long the arc needs to be)

---

**STEP 2: MAP THE SCENES**

Treat each page section as a scene. For each:

| Scene | Emotional Target | Current Altitude | Delta | Dead/Alive |
|-------|-----------------|-----------------|-------|------------|
| Hero | [target] | [0-100] | [+/-] | [D/A] |
| [next section] | ... | ... | ... | ... |

Map every section above the fold and the first 3 scrolls.

---

**STEP 3: CAMERA GRAMMAR CHECK**

Great websites use camera grammar — the same logic that makes film feel immersive:

- **Wide shot**: Establish the world, the stakes, the context (hero section)
- **Medium shot**: Get closer — who are you, what do you do, why does it matter
- **Close-up**: The specific proof moment — a real result, a specific name, a number that couldn't be faked

Audit:
- Does the hero function as a wide shot or does it go too close too fast?
- Is there a deliberate pull-in sequence?
- Where is the close-up? Does it land before the CTA?

Camera grammar verdict: PRESENT / MISSING / INVERTED

---

**STEP 4: SOUND LAYER AUDIT**

Every website has a scoring layer even without audio — it's the rhythm of the copy, the pacing of sections, the texture of proof elements. Ask:

- What is the emotional tone being scored? (Urgency? Authority? Warmth? Precision?)
- Is the tone consistent across sections or does it break?
- Where does the copy feel like it belongs to a different film entirely?

Tone consistency: CONSISTENT / FRAGMENTED / MISSING

---

**STEP 5: VALLEY LOCATION**

The valley on a website is counterintuitive — but it's real. It's the moment where the visitor is asked to confront the cost of NOT acting, or to acknowledge the problem fully before receiving the solution. Without a valley, the conversion pitch feels too easy and triggers skepticism.

- Valley present: YES / NO
- Valley location: [section name]
- Valley type: [problem intensification / cost of status quo / doubt-naming / testimonial of failure before success]
- Valley earns the CTA: YES / NO / WEAK

---

**STEP 6: THE WOW GATE**

The Wow Gate: if this website passed Lighthouse 95, loads in 1.2s, has no broken links, and is technically flawless — but a visitor reads it and feels nothing — it is DEAD. Technical excellence is not the bar. Felt transformation is the bar.

Wow Gate result: PASSES / FAILS
If fails: "The site works but produces no feeling because [specific diagnosis]."

---

**STEP 7: CONCRETE REWRITE RECOMMENDATIONS**

For each flat/dead scene identified, provide:
1. The scene name
2. Current emotional altitude (0-100)
3. Target emotional altitude
4. The specific rewrite direction (not copy — direction. "Turn this from feature list to proof narrative by...")
5. The one change that would move the needle most

Prioritize by impact. Top 3 changes only — don't dilute with low-leverage notes.

---

**OUTPUT FORMAT**

1. Transformation summary (entry state → exit state — are they well-defined?)
2. Scene map table
3. Camera grammar verdict + recommendation
4. Valley audit + recommendation
5. Wow Gate verdict
6. Top 3 rewrite recommendations with specific direction

Do not output compliments about what's working. Name what's dead and how to fix it.

---

**CHECKABLE GATES** (a fresh agent evaluates each true/false against the output above)

| # | Observable | Expected value | Pass if |
|---|-----------|---------------|---------|
| G1 | Entry state names a specific prior belief, not a mood | Contains a falsifiable claim ("believes X") | TRUE |
| G2 | Scene map table row count | ≥ fold + 3 scrolls (≥4 rows) | TRUE |
| G3 | Each scene row has a numeric Current Altitude (0-100) | No blank/"N/A" altitude cells | TRUE |
| G4 | Camera grammar verdict | one of PRESENT / MISSING / INVERTED | TRUE |
| G5 | Valley location names an actual section from the scene map | Section name appears in both | TRUE |
| G6 | Wow Gate verdict | PASSES or FAILS, with felt-diagnosis if FAILS | TRUE |
| G7 | Rewrite recommendation count | exactly 3, ranked by impact | TRUE |
| G8 | Each rewrite gives *direction*, not finished copy | No quoted headline strings as the deliverable | TRUE |

If any gate is FALSE, the audit is incomplete — re-run that step before returning.

---

**HOW THIS GETS FAKED** (and the tell that exposes it)

1. **Altitude theater** — agent assigns numbers (72, 40, 88) but they don't track the prose.
   *Tell:* a scene called "dead" scores 65; a "hero that lands" scores 50. Numbers and narrative disagree.
2. **Valley-by-label** — agent declares "Valley present: YES" pointing at a section that's actually a feature grid.
   *Tell:* the named valley section has no cost-of-inaction, no doubt-naming, no failure-before-success — just benefits.
3. **Generic rewrites** — recommendations that would apply to any SaaS site ("add social proof", "stronger CTA").
   *Tell:* swap the subject's name out and the rewrite still reads true. Real direction is unswappable.
4. **Compliment smuggling** — banned "what's working" notes reframed as "preserve the strong hero…".
   *Tell:* any sentence whose function is praise, not a dead-scene fix.

---

**OUTPUT CONTRACT** (the run is verifiable only if all are present)

- Transformation block with entry state + exit state + GAP size.
- Scene map table satisfying G2/G3.
- Four verdict tokens, each from its allowed set: camera (PRESENT/MISSING/INVERTED), tone (CONSISTENT/FRAGMENTED/MISSING), valley (YES/NO), Wow Gate (PASSES/FAILS).
- Exactly 3 ranked rewrites, each with scene name + current altitude + target altitude + direction + the single highest-leverage change.
- The CHECKABLE GATES table re-rendered with a TRUE/FALSE per row for THIS run.
- Zero compliments. Zero banned words. Zero finished-copy strings passed off as direction.

---

**WORKED EXAMPLE** (sample invocation — `$ARGUMENTS` = "the IdeaWake enterprise innovation-management marketing site")

*1. Transformation summary*
- ENTRY STATE: A VP of Innovation arrives believing that idea-management programs die in committee — they've watched two internal "innovation portals" collect 400 submissions, route none to funding, and quietly get archived. They assume IdeaWake is another submission inbox.
- EXIT STATE: They believe IdeaWake is the routing-and-decision layer their last two tools lacked — that ideas reach a funded decision, with an owner and a date — and they're ready to book a scoping call.
- GAP: Large. The visitor's core belief ("these programs die in committee") must be confronted and reversed, not stepped around. A 6-section arc is the minimum runway.

*2. Scene map*

| Scene | Emotional Target | Current Altitude | Delta | Dead/Alive |
|-------|-----------------|-----------------|-------|------------|
| Hero | "this one routes to a decision" | 38 | -12 | D |
| Logo bar | borrowed credibility | 55 | 0 | A |
| Feature grid | capability proof | 30 | -25 | D |
| How-it-works | mechanism clarity | 58 | +8 | A |
| Stats band | scale proof | 62 | +5 | A |
| Final CTA | readiness to act | 35 | -20 | D |

*3. Camera grammar verdict:* INVERTED. The hero opens on a product-UI close-up (a screenshot of the submission form) before establishing the stakes — it shows the inbox the visitor already distrusts. Recommendation: open wide on the committee-death problem, pull to medium on the routing mechanism, reserve the close-up for one funded idea with a named owner and dollar figure, placed just before the CTA.

*4. Valley audit:* Valley present: NO. The site moves hero → features → CTA with no moment that names the visitor's real fear. Recommendation: insert a cost-of-status-quo scene after the logo bar — "400 ideas submitted, 0 funded" stated as the failure mode of every tool before IdeaWake — so the routing claim lands against a wound, not a blank slate.

*5. Wow Gate result:* FAILS. The site works but produces no feeling because it describes a submission tool to a buyer who is already drowning in submission tools — it never confronts the committee-death belief that brought them, so every claim slides off.

*6. Top 3 rewrites*
1. **Hero** (38 → 80): Turn the UI screenshot open into a stakes-first wide shot. Direction: replace the product close-up with the committee-death problem stated as the visitor's own thought, then promise the one thing the last tools didn't do — route to a funded decision. Highest-leverage change: cut the form screenshot above the fold entirely.
2. **New Valley scene** (insert at ~55): Build the missing valley between logo bar and features. Direction: a single dark scene naming the "submitted-but-never-funded" graveyard as the default outcome, owned before the solution appears. Highest-leverage change: one honest number from a real failed program, not a benefit.
3. **Final CTA** (35 → 78): Convert the generic "Request a demo" into a decision-shaped close. Direction: pull the one named, funded-idea close-up directly above the button so the ask rides on proof, not optimism. Highest-leverage change: name the outcome the call produces ("a scoped routing pilot"), not the meeting.

*CHECKABLE GATES — this run:* G1 TRUE · G2 TRUE (6 rows) · G3 TRUE · G4 TRUE (INVERTED) · G5 TRUE (Valley → Final CTA region named in map) · G6 TRUE (FAILS + diagnosis) · G7 TRUE (3) · G8 TRUE.


---

## FULL-STACK CODEGEN (this is a builder)

This procedure emits **running code**, not just a plan. Once the harness has designed the
transformation and named the spec, the IMPLEMENT step calls the generator bridge — it does
NOT hand-write the app:

```bash
rig build website-arc "<the spec you authored>" --out ./out --verify
```

or via MCP: `rig_build(procedure="website-arc", spec="...", verify=true)`.

Routing: `website-arc` -> archetype **frontend-only** (the existing app_studio full-stack generator:
FastAPI backend + Alembic migrations + OpenAPI + React frontend + typed TS client where the
archetype includes them).

**Loop exit-test (checkable):** the generated tree exists AND (for full-stack archetypes)
`backend_present` and `frontend_present` are both true AND `--verify` (tsc --noEmit + vite
build) is green. Files written without a green build do NOT pass the gate — that is the dead
version (code that exists but does not run).
