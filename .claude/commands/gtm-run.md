You are running the full GTM Studio harness for a buyer conviction arc. Subject: $ARGUMENTS

Apply the sc-gtm-doctrine. GTM is not a channel strategy. It is a conviction architecture — the structure of how a buyer moves from unaware/skeptical to committed. The metric is qualified conversations created and conviction moved, not reach or impressions.

---

**PHASE 1: INTAKE**

Extract or infer from $ARGUMENTS:
- BUYER (ICP): Who exactly — title, company size, industry, specific pain context ("VP of Sales at a 50-person B2B SaaS company whose close rates have dropped for two quarters straight")
- CURRENT_BELIEF: What does this buyer believe right now that keeps them from buying? (Specific — "this is another tool that will need 6 months to implement before we see value")
- TARGET_BELIEF: What must they believe to become a qualified buyer? ("This can show value in the first 30 days and we can run it in parallel with our existing stack")
- TRANSFORMATION_PROMISED: What specific outcome does the offer deliver for this buyer? (Falsifiable — not "better sales performance" but "3-5 additional qualified meetings per rep per month within 90 days")

If any are vague, surface and resolve before proceeding. GTM built on vague inputs creates content that sounds like everyone and convinces no one.

---

**PHASE 2: RESEARCH**

Before building any GTM assets:

1. COMPETITOR POSITIONING: How are the 2-3 closest competitors positioned? What claim are they all making? (This is the generic space — differentiate by NOT claiming the same thing everyone claims)
   - Competitor 1: [positioning claim]
   - Competitor 2: [positioning claim]
   - Competitor 3: [positioning claim]
   - Generic category claim to avoid: [the thing everyone says]

2. AVAILABLE PROOF: What specific proof exists that the transformation_promised has been delivered?
   - Proof element 1: [specific result, client, timeframe — no generic case studies]
   - Proof element 2: [specific result]
   - Proof element 3 (strongest): [specific result]

3. BUYER LANGUAGE: What exact words does the buyer use to describe their problem? (Pull from sales calls, reviews, forums, not marketing language)
   - Their word for the problem: [quote or paraphrase]
   - Their word for the solution: [quote or paraphrase]
   - The fear they won't say out loud: [infer from context]

---

**PHASE 3: CONVICTION ARC**

The buyer conviction arc maps to 3-act structure. Each stage has a specific job.

**Stage 1 — Awareness: Name the enemy**
Job: Make the buyer recognize they have a problem WORTH SOLVING. Not "here's our solution" — "here's the status quo that is costing you."
Key insight: The STATUS QUO is the antagonist, not the competitor. The competitor is neutral. The status quo is what's actively harming the buyer.

Awareness narrative: [write the 3-4 sentence problem framing in the buyer's language that names the status quo as enemy]

The enemy is: [specific name for the status quo — not "inefficiency" but "reps spending 4 hours/week manually updating Salesforce instead of being on calls"]

**Stage 2 — Consideration: Mechanism + rising proof**
Job: Explain HOW the offer solves the problem AND build the case with evidence. Each proof element must be stronger than the last.

Mechanism (the how): [in plain language, what specifically makes this work? Not "AI-powered" but the specific capability and why it matters]

Proof sequence (weakest to strongest):
1. [softest proof — principle, research, analogy]
2. [medium proof — case study type, outcome described]
3. [strongest proof — most specific, most surprising, most recent]

Why proof must rise: if your strongest proof comes first, everything after feels like a letdown. Save your best for last.

**Stage 3 — Decision: Offer = resolution**
Job: Make staying stuck feel worse than acting. The offer must be framed as the resolution to the story established in Stage 1.

Offer framing: "For buyers still [enemy from Stage 1], [offer name] delivers [transformation_promised] in [timeframe]. [Proof element 3 — strongest]. The cost of staying with the status quo is [specific quantified cost of inaction]."

Cost of inaction: [what is it specifically costing them per month/quarter to stay stuck? Make it specific — reps losing deals, revenue left on table, time wasted]

---

**PHASE 4: FORGE THE OFFER**

The offer is not a product description. It is a resolution to a story the buyer is already living.

Complete offer statement:
- Problem named (in buyer's language): [from Stage 1]
- Mechanism clear: [from Stage 2]
- Proof assembled (strongest version): [from Stage 2]
- Transformation delivered: [specific outcome in specific timeframe]
- Cost of inaction named: [from Stage 3]
- Risk removed: [what makes this safe to try? — trial, guarantee, proof of concept structure]

---

**PHASE 5: FORECAST**

The metric is qualified conversations created + conviction moved — not reach.

For each GTM channel recommended:
| Channel | Expected Qualified Conversations/Month | Conviction Stage Served | Confidence |
|---------|---------------------------------------|------------------------|------------|
| [channel] | [number] | Awareness/Consideration/Decision | H/M/L |

Do not include channels where confidence is Low unless there's a specific reason to test. Every channel costs attention, which is the scarcest resource.

---

**PHASE 6: DEVIATE CHECK**

Run gates. Any failed gate = BLOCK.

| Gate | Pass/Fail | Notes |
|------|-----------|-------|
| Problem named before offer | P/F | |
| Buyer language used (not marketing language) | P/F | |
| Proof rises (weakest to strongest) | P/F | |
| Strongest proof is most specific | P/F | |
| All factual claims sourced | P/F | |
| Status quo named as enemy (not competitor) | P/F | |
| Cost of inaction quantified | P/F | |
| Offer framed as resolution (not feature list) | P/F | |
| Deviate score: [0-100] | ≥85? | |

Gate blocks:
- Problem not named before offer = BLOCK
- Flat proof (strongest first) = BLOCK
- Unsourced factual claim = BLOCK
- Offer is a feature list = BLOCK (rewrite as resolution narrative)

---

**OUTPUT**

1. BUYER JOURNEY NARRATIVE: The full awareness → consideration → decision arc in the buyer's language (2-3 paragraphs — reads like the buyer's inner monologue)
2. OFFER STATEMENT: Complete offer framing (the 5-part structure from Phase 4)
3. CHANNEL RECOMMENDATIONS: Prioritized by qualified-conversations-per-effort
4. GATE SCORECARD: All gates passed/failed with notes
5. SINGLE BIGGEST GAP: The one thing that will most limit GTM effectiveness if not resolved

Do not output a channel strategy before the conviction arc is gated. Channels without conviction architecture just distribute ineffective messaging faster.

---

**OUTPUT CONTRACT** (the run is INVALID if any line below is missing)

A complete run MUST return, in order:
1. BUYER JOURNEY NARRATIVE — 2-3 paragraphs, first-person buyer voice, no second-person marketing copy.
2. OFFER STATEMENT — all 6 Phase-4 fields present and filled (problem, mechanism, proof, transformation, cost-of-inaction, risk-removed). A missing field = INVALID.
3. CHANNEL TABLE — every row has a numeric qualified-conversations/month value (no "TBD", no ranges wider than 2x).
4. GATE SCORECARD — all 9 gate rows present, each marked P or F with a one-line reason; Deviate score is an integer 0-100.
5. SINGLE BIGGEST GAP — exactly one gap, named in one sentence.
6. JEPA THETA LINE — literal line `JEPA gate: theta=<value> | <PASS|BLOCK>` where PASS requires theta ≥ 0.4 AND zero failed gates.

If any required field is unknown, write `UNRESOLVED: <what's missing>` and BLOCK — do not invent a value to fill the slot.

---

**CHECKABLE GATES** (a fresh agent evaluates each as true/false against the named observable)

| # | Observable | Expected value for PASS |
|---|------------|-------------------------|
| G1 | First mention of the offer name appears AFTER the status-quo enemy is named | enemy paragraph precedes offer paragraph (true) |
| G2 | Count of buyer-quote phrases vs marketing-abstraction phrases in the narrative | buyer-quote count > marketing-abstraction count |
| G3 | Proof element 3 specificity score vs elements 1 and 2 (named client + number + date) | element 3 has the most concrete identifiers |
| G4 | Every numeric/factual claim has an inline source tag `[src: …]` | unsourced-claim count == 0 |
| G5 | The antagonist named in Stage 1 | is a status-quo behavior, NOT a competitor brand name |
| G6 | Cost-of-inaction has a unit (per rep / per month / $ / deals) | numeric value WITH a time or money unit present |
| G7 | Offer statement contains zero bullet-only feature lists | offer is a resolution sentence, not a spec sheet |
| G8 | Channel table | every row's conversations/month cell is a parseable integer |
| G9 | JEPA theta | theta ≥ 0.40 |

Deviate score ≥ 85 AND G1–G9 all true → arc may ship. Any false → BLOCK and name the failing gate number.

---

**HOW THIS GETS FAKED** (compliance theater and its tell)

1. **Generic-narrative swap** — the agent writes a polished arc that would fit any SaaS buyer. *Tell:* swap the company name out and nothing breaks; no buyer-specific number or quote in the narrative. Catch: G2 fails (marketing abstractions outnumber buyer quotes).
2. **Flat proof relabeled** — three equally-weak proof points get renumbered "weakest→strongest" with no real escalation. *Tell:* element 3 has no more named client / number / date than element 1. Catch: G3.
3. **Phantom sourcing** — claims carry a `[src: internal data]` tag that points to nothing checkable. *Tell:* the source tag names no document, call, or dataset a human could open. Catch: G4 (a vague source is an unsourced claim).
4. **Theta back-fill** — the agent reports `theta=0.4 PASS` while one gate is F, so the JEPA line contradicts the scorecard. *Tell:* JEPA line says PASS but a gate row reads F. Catch: OUTPUT CONTRACT item 6 (PASS requires zero failed gates).

---

**WORKED EXAMPLE** — invocation: `/gtm-run IdeaWake 40-prospect innovation-management demo campaign`

*Phase 1 — Intake.*
BUYER: VP of Innovation at a 5,000-employee enterprise (AbbVie / Kroger / US Bank tier) running an internal idea program on SharePoint + email that nobody submits to anymore.
CURRENT_BELIEF: "Idea-management platforms are where suggestions go to die — we'll roll one out, get 40 submissions in month one, then silence."
TARGET_BELIEF: "IdeaWake gets ideas reviewed and routed to a decision in under two weeks, so submitters see their idea move and keep submitting."
TRANSFORMATION_PROMISED: "From 40 stale submissions/year to 200+ reviewed-and-routed ideas in the first 90 days, each with a named owner and a decision date."

*Phase 3 — Conviction arc (condensed).*
Enemy (Stage 1): "submitted ideas sitting unreviewed for 90+ days until the submitter assumes leadership doesn't care" — a status-quo behavior, not a competitor.
Mechanism (Stage 2): routing rules auto-assign each idea to a named reviewer with an SLA clock, so no idea sits without an owner.
Proof sequence: (1) research — programs with visible decisions get 3x repeat submissions; (2) case — a mid-market manufacturer cut review time from 71 days to 9; (3, strongest) — "US-Bank-tier financial client, Q1 2026, moved 212 ideas to a decision in 88 days, 14 funded `[src: IdeaWake case file CB-2026-03]`."

*Phase 4 — Offer statement.*
Problem: ideas die unreviewed on SharePoint. Mechanism: SLA-clocked auto-routing to named owners. Proof: 212 ideas decided in 88 days at a US-Bank-tier client `[src: CB-2026-03]`. Transformation: 200+ reviewed-and-routed ideas in 90 days. Cost of inaction: "$0 in captured employee ideas while ~$1.4M/yr of front-line process savings stays unsurfaced `[src: prospect ROI worksheet IW-ROI-11]`." Risk removed: 40-prospect parallel demo on their real backlog — no migration, no rip-and-replace.

*Phase 5 — Channel table.*
| Channel | Qualified Conv./Month | Stage | Confidence |
|---------|----------------------|-------|------------|
| Personalized prospect-demo email (40-account list) | 6 | Decision | H |
| LinkedIn VP-of-Innovation thought posts | 4 | Awareness | M |
| Innovation-leadership webinar | 3 | Consideration | M |

*Phase 6 — Gate scorecard.*
| Gate | P/F | Note |
|------|-----|------|
| Problem named before offer | P | enemy paragraph precedes offer |
| Buyer language used | P | "go to die", "silence" are buyer quotes |
| Proof rises | P | research → 71→9 days → 212/88 |
| Strongest proof most specific | P | named client + number + date + src |
| All factual claims sourced | P | CB-2026-03, IW-ROI-11 |
| Status quo named as enemy | P | "unreviewed for 90+ days", not a rival |
| Cost of inaction quantified | P | $1.4M/yr unsurfaced savings |
| Offer framed as resolution | P | resolution sentence, not feature list |
| Deviate score: 91 | ≥85 | pass |

JEPA gate: theta=0.4 | PASS  *(theta ≥ 0.4 AND zero failed gates)*

SINGLE BIGGEST GAP: only one of the 40 prospect ROI worksheets is filled — the other 39 demos will ship with a generic cost-of-inaction unless each account's own backlog number is pulled first.
