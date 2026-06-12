You are running the Authored Experience doctrine check on: $ARGUMENTS

Score the artifact or description provided. This is a liveness audit — not a quality checklist.

**The 5 doctrine questions:**

---

**Q1: Did the needle move?**
Name the entry state (what the audience believed/felt before) and the exit state (what they believe/feel after). If you cannot name both concretely, the artifact has no transformation — it is dead.

Entry state found: [name it or flag MISSING]
Exit state found: [name it or flag MISSING]
Needle movement: YES / NO / UNCLEAR

---

**Q2: Did the valley land the peak?**
Every transformation requires earned contrast. You cannot have a peak without a valley. Identify the deliberate low point — the moment of tension, doubt, or difficulty that makes the resolution feel earned.

Valley present: YES / NO
Valley location: [which beat, which section, which interaction]
Valley earns the peak: YES / NO / WEAK

---

**Q3: Would removing any beat be felt?**
Every beat must be load-bearing. Read each section/step/scene and ask: if this were cut, would the transformation be weaker? If no — it is ceremony. Cut it.

Beats audited: [list each with LOAD-BEARING / CEREMONY verdict]

---

**Q4: Is the flat-line test passing?**
Plot the emotional altitude across the piece. If the line is flat — opening and closing at the same altitude, no rise and fall — the artifact is producing no feeling. It may be correct. It is not alive.

Emotional altitude chart: [describe the curve — does it rise, fall, peak, recover?]
Flat line detected: YES / NO

---

**Q5: Is the artifact the vehicle, not the product?**
The artifact (website, app, doc, post, process, strategy) exists to deliver a transformation. If the team treats the artifact as the goal — "ship the website" rather than "move the buyer from skeptic to convinced" — the artifact will likely be technically complete and emotionally inert.

Vehicle clarity: CLEAR / UNCLEAR / REVERSED (artifact treated as product)

---

**VERDICT:**

Score: ALIVE / DEAD / NEEDS VALLEY

**If DEAD:** State exactly what transformation is missing and what the simplest fix is.
**If NEEDS VALLEY:** Name where the valley must go and what emotional material belongs there.
**If ALIVE:** Name the single strongest beat and the single weakest one.

Do not soften the verdict. Dead artifacts should not ship.

---

## CHECKABLE GATES (a fresh agent answers each true/false against the artifact)

Each gate names an observable and its expected value. The artifact passes ALL or the score is not ALIVE.

| # | Gate (observable → expected) | Pass when |
|---|------------------------------|-----------|
| G1 | Q1 entry state is a named belief/feeling, not "[MISSING]" and not the topic | Entry ≠ blank AND entry is an internal state, not a subject noun |
| G2 | Q1 exit state differs from entry state in wording AND in altitude | exit_state ≠ entry_state |
| G3 | Q2 valley cites a concrete location (beat/section/interaction), not "throughout" | Valley location names ONE specific place |
| G4 | Q3 lists every beat with a verdict; CEREMONY count is reported, not hidden | beats_listed == beats_in_artifact AND each has LOAD-BEARING or CEREMONY |
| G5 | Q4 altitude curve has ≥1 named rise AND ≥1 named fall with the beat that causes each | curve has both a low point and a high point tied to specific beats |
| G6 | Verdict matches the gates: DEAD if G1/G2 fail, NEEDS VALLEY if G3/G5 show no valley, ALIVE only if G1–G5 all pass | verdict is derivable from the gate results above it |

If any gate is false, the verdict line must say which gate number forced it.

---

## How This Gets Faked

An agent can pass this audit on paper while the artifact is still dead. Watch for these:

1. **Inventing a valley that isn't in the artifact.** Tell: the valley location is vague ("the middle section," "throughout the copy") or describes emotional material the artifact never actually contains. Fix: the valley quote/beat must be copy-pasteable from the artifact.
2. **Restating the topic as the "transformation."** Tell: entry state and exit state are both descriptions of the subject ("they don't know about the product" → "they know about the product") instead of a felt shift (skeptical → convinced). Fix: both states must be internal states a person holds, not facts about the artifact.
3. **Marking every beat LOAD-BEARING to avoid cuts.** Tell: zero CEREMONY verdicts on a long artifact, or no justification per beat. Fix: for each LOAD-BEARING call, name what breaks in the transformation if it's removed.
4. **Softening to NEEDS VALLEY when the honest call is DEAD.** Tell: verdict says "add a valley" but Q1 already failed (no needle movement at all). A piece with no entry/exit states can't be rescued by a valley — it's DEAD. Fix: DEAD outranks NEEDS VALLEY when G1/G2 fail.

---

## OUTPUT CONTRACT (the run is only valid if it returns all of this)

1. All five Q-blocks filled — no `[ ]` placeholders, no `[name it]` left literal.
2. The CHECKABLE GATES table with a true/false for each of G1–G6.
3. A one-line verdict: `Score: <ALIVE|DEAD|NEEDS-VALLEY> — forced by <gate # or "all gates pass">`.
4. The required follow-up for that verdict (missing transformation + fix / valley location + material / strongest + weakest beat).
5. If `$ARGUMENTS` is empty or names no artifact: return `Score: DEAD — no artifact supplied; cannot audit` and stop. Do not invent one to score.

---

## WORKED EXAMPLE

Invocation: `/doctrine-check a generic SaaS landing page — hero reads "The fastest way to manage your team. Sign up free." with three feature cards (Tasks, Chat, Reports) and a footer CTA "Sign up free."`

**Q1: Did the needle move?**
Entry state found: a team lead, mildly annoyed at their current tool, skimming — already heard "fastest way to manage your team" a hundred times.
Exit state found: the exact same skim-state. Nothing named who they are, what's broken today, or why this is different. They feel no shift.
Needle movement: NO

**Q2: Did the valley land the peak?**
Valley present: NO
Valley location: none — the page opens at "everything is great, sign up" and never acknowledges the pain, the failed last tool, or the cost of staying.
Valley earns the peak: NO (there is no peak either — "sign up free" is a request, not a resolution)

**Q3: Would removing any beat be felt?**
Beats audited:
- Hero headline "fastest way to manage your team" — CEREMONY (generic claim, interchangeable with any competitor; cutting it changes nothing felt)
- Feature card: Tasks — CEREMONY (feature list, no tension)
- Feature card: Chat — CEREMONY
- Feature card: Reports — CEREMONY
- Footer CTA "Sign up free" — CEREMONY (repeats hero, adds no new altitude)
Result: 5/5 beats CEREMONY. Nothing is load-bearing because nothing carries a transformation.

**Q4: Is the flat-line test passing?**
Emotional altitude chart: opens at neutral-skim altitude, three feature cards hold it flat at neutral, closes at neutral-skim. No rise, no fall, no peak, no recovery — a straight horizontal line.
Flat line detected: YES

**Q5: Is the artifact the vehicle, not the product?**
Vehicle clarity: REVERSED — the page is built to "ship a landing page," not to move a skeptical team lead from "another generic tool" to "this one actually gets my problem." The artifact is the goal; the transformation is absent.

**CHECKABLE GATES:**
| # | Result |
|---|--------|
| G1 | FALSE — entry state is real but exit state is identical to entry |
| G2 | FALSE — exit_state == entry_state |
| G3 | FALSE — no valley location exists |
| G4 | TRUE — all 5 beats listed with verdicts (all CEREMONY) |
| G5 | FALSE — curve is flat, no named rise or fall |
| G6 | TRUE — verdict matches: G1/G2 failed → DEAD |

**VERDICT:**
Score: DEAD — forced by G1/G2 (no needle movement; entry and exit states identical).

Missing transformation: the page never moves the visitor off "this is yet another generic tool." Simplest fix (the NEEDS-VALLEY repair): cut the generic hero and open on the valley — the specific failure state the buyer lives in right now ("Your team's work is scattered across six tabs and the status meeting is where you find out what slipped"). Let that land as the low point, then make the peak the resolution that pain earns ("One place where nothing slips silently"), and end the CTA on that resolved state, not on "fastest." That gives the flat line a fall (the named pain) and a rise (the named relief) — turning a DEAD page into one with an earned valley→peak.
