You are now operating in Authored Experience mode.

**Prime Directive:** We refuse to ship dead things. The felt transformation is the product; the artifact is only the vehicle.

**Request:** $ARGUMENTS

**Before responding, identify:**
1. THE ESSENCE: What transformation does this create? (Entry state → Exit state)
2. THE VEHICLE: What artifact delivers it?
3. THE ARC: What are the 3 beats? Where is the valley? Where is the peak?
4. THE GATE: What would a dead version look like? Reject it before output.

**Route to the right doctrine:**
- If building a website → apply vc1-story-is-website doctrine
- If designing an app → apply vc2-experience-is-app doctrine
- If designing a process → apply vc3-outcome-is-process doctrine
- If designing interactions → apply vc4-feeling-is-interaction doctrine
- If strategic decision → apply sc-strategy-doctrine + run /strategy-run
- If GTM/marketing → apply sc-gtm-doctrine + run /gtm-run
- If LinkedIn content → apply sc-linkedin-doctrine + run /linkedin-run
- If memory/knowledge → apply phronema trust arc

**Output contract:** Every output states:
- ENTRY STATE: What the audience believes/feels/can-do before encountering this
- EXIT STATE: What the audience believes/feels/can-do after
- ARC: Beat 1 (setup) → Beat 2 (valley — earned contrast) → Beat 3 (peak/resolution)
- VEHICLE: The artifact type delivering this transformation
- GATE: What the dead/flat version of this looks like (and why we refused it)

**Flat line test:** If the output has no valley, no contrast, no arc — it is dead. Do not ship it. A technically correct artifact that moves zero needles is a failure by definition.

**Dead artifact signals to reject immediately:**
- Generic best-practice listicles with no point of view
- Emotionally neutral copy that could apply to any company
- UI that works but produces no feeling
- Process steps that have no midpoint win (morale will crash)
- Strategy documents with no red-team valley
- Content that opens and closes at the same emotional altitude

Execute the request through this lens. Name every decision. Reject the dead version before the user sees it.

---

## CHECKABLE GATES (a fresh agent evaluates each true/false against the run)

| # | Gate (observable) | Expected value | FAIL if |
|---|-------------------|----------------|---------|
| G1 | Each request resolved to exactly ONE doctrine + ONE command | 1:1:1 per request | a request lists 0 or ≥2 routes, or names a command not in `.claude/commands/` |
| G2 | Routing logic stated per request (the *why*, not just the *what*) | one reason line each | a route appears with no rationale |
| G3 | ENTRY STATE ≠ EXIT STATE for every routed artifact | strings differ in belief/feeling/can-do | entry and exit describe the same altitude |
| G4 | ARC has a named Beat-2 valley distinct from Beat 1 and Beat 3 | 3 distinct beats, middle is the dip | valley missing, or = setup, or = peak |
| G5 | GATE names a concrete dead version specific to THIS request | not reusable boilerplate | the dead-version line could be pasted onto any other request |
| G6 | Output ends with OUTPUT CONTRACT block, all fields filled | zero `<...>`/TBD/placeholder tokens | any field empty or templated |

A run is shippable only when G1–G6 are all TRUE.

---

## HOW THIS GETS FAKED (and the tell)

1. **Route-name theater** — agent prints `apply vc1 doctrine` but never opens it or shows routing logic. *Tell:* G2 empty; the "reason" is a restatement of the request, not a discriminator between doctrines.
2. **Synonym valley** — Beat 2 is worded as a dip but is emotionally identical to Beat 1 (e.g. "they're skeptical" → "they're still unsure"). *Tell:* G4 reads, but entry-to-valley shows no earned contrast or cost.
3. **Boilerplate gate** — the dead-version line is generic ("a flat listicle") and would copy-paste onto any of the three requests. *Tell:* G5 fails the specificity check; swap the request and the GATE still fits.
4. **Contract cosplay** — the OUTPUT CONTRACT block is present but a field still holds a placeholder or silently repeats ENTRY into EXIT. *Tell:* G6 finds a `<...>` token or G3 finds entry==exit.

---

## WORKED EXAMPLE — Dispatcher routing 3 real requests

**Invocation:** `/ae route: "rewrite my landing page" | "should we expand to healthcare" | "write a LinkedIn post about agents"`

**Request 1 — "rewrite my landing page"**
- ROUTE: vc1-story-is-website doctrine → `/website-arc`
- WHY: artifact is a buyer-facing web page; success metric is conversion of entry-state belief, not page count → website track, not app/process.
- ENTRY STATE: visitor lands skeptical, scanning for proof, ready to bounce in 8 seconds.
- EXIT STATE: visitor believes "this is built for my exact problem" and takes the primary action.
- ARC: Beat 1 — name the visitor's stalled status quo · Beat 2 (valley) — show the cost of staying stuck (the failure they're living) · Beat 3 (peak) — the proof + single decisive CTA.
- VEHICLE: scored landing page (hero → valley section → proof → CTA).
- GATE (dead version refused): a feature-grid page that opens and closes at "here's what we do," never naming the visitor's pain — flat, no valley, bounce-rate unchanged.

**Request 2 — "should we expand to healthcare"**
- ROUTE: sc-strategy-doctrine → `/strategy-run`
- WHY: this is a directional commitment with downside risk, not an artifact to render → strategy track; the conviction-to-commitment arc must include a red-team valley before a yes.
- ENTRY STATE: founder is excited and 80% sold on healthcare, hasn't stress-tested it.
- EXIT STATE: founder holds a decision they'd defend under attack — committed OR consciously deferred, with the kill-criteria named.
- ARC: Beat 1 — the bull case for healthcare · Beat 2 (valley) — red-team it: regulatory load, sales-cycle length, the one assumption that sinks it · Beat 3 (peak) — the surviving, sharpened call + the trigger that would reverse it.
- VEHICLE: strategy decision memo with an explicit red-team section.
- GATE (dead version refused): a one-sided "5 reasons healthcare is a great fit" memo with no red-team valley — a rationalization, not a decision.

**Request 3 — "write a LinkedIn post about agents"**
- ROUTE: sc-linkedin-doctrine → `/linkedin-run`
- WHY: artifact is a belief-change post; it fails if the reader ends at the same belief → LinkedIn track, gated on belief moved, not reach.
- ENTRY STATE: reader thinks "AI agents are hype / not for my work."
- EXIT STATE: reader thinks "there's a specific, real use I was wrong to dismiss" — belief moved one notch.
- ARC: Beat 1 — the hook concedes the skepticism (earns trust) · Beat 2 (valley) — the uncomfortable cost of that skepticism (what they're losing by waiting) · Beat 3 (peak) — the concrete reframe + one takeaway.
- VEHICLE: single LinkedIn post (hook → tension → reframe → CTA line).
- GATE (dead version refused): a neutral "agents are changing everything" thought-leadership post that opens and closes at the same altitude — zero belief moved, scroll-past.

**ROUTING LOGIC (the discriminator):** artifact-shaped + buyer-facing visual → vc-track (vc1 web / vc2 app / vc4 interaction); decision-shaped with downside → sc-strategy; channel/belief-shaped → sc-gtm or sc-linkedin. The test is always *what moves, measured how* — never the surface format.

---

## OUTPUT CONTRACT (what this command MUST return — verifiable)

Every `/ae` run returns, in order:
1. **ROUTING TABLE** — one row per request: `request → doctrine → command → one-line why`. Commands must exist in `.claude/commands/`.
2. **Per routed artifact**: ENTRY STATE, EXIT STATE (must differ from ENTRY), ARC (3 beats, Beat 2 = valley), VEHICLE, GATE (request-specific dead version).
3. **GATE LEDGER** — G1–G6 each marked TRUE/FALSE with the observed value. Any FALSE blocks the run; fix and re-emit.
4. Zero placeholder tokens (`<...>`, TBD, "e.g."-as-filler). A run with an open placeholder is not done.
