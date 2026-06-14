# /business-os-intake — Build a Living Company Model

**The Business Model IS the OS.**
Build a living, operating model of a company so every recommendation fits this business — not generic advice.

---

## INVOKE

```
/business-os-intake $ARGUMENTS
```

Pass: company name and your relationship context (e.g., "Acme Corp — I'm evaluating them as a customer" or "IdeaWake — Mike is on retainer")

---

## THE 12-PART LIVING MODEL

These are operating objects, not notes. Each section has provenance, date, and a hypothesis flag.

---

### 1 · COMPANY
```
Legal name / DBA:
Founded:
Stage:           [pre-seed | seed | series A | growth | enterprise | public]
Business model:  [how do they make money? one sentence, causal]
HQ / geography:
Key dates:       [funding rounds, pivots, milestones]
```

---

### 2 · PEOPLE
```
CEO:             [name + background + decision style]
Key leaders:     [who matters? what do they own?]
Team size:       [approximate, by function]
Culture signals: [what do Glassdoor, LinkedIn, job postings tell you?]
Key gaps:        [who is clearly missing from the team?]
```

---

### 3 · CUSTOMERS
```
ICP:             [who is the ideal customer? be specific — not "enterprises"]
Jobs-to-be-done: [what job do customers hire this company to do?]
Key pains:       [what frustrates customers most?]
Proof of demand: [retention, NPS, reviews, quotes]
Anti-ICP:        [who should they NOT sell to? who churns?]
```

---

### 4 · OFFERS
```
Products/services:   [what do they sell?]
Pricing:             [model + range]
Differentiation:     [what is genuinely different? not marketing copy]
Weaknesses:          [what are they clearly NOT good at?]
```

---

### 5 · WORKFLOWS (how value is created)
```
Core value creation process:  [how does work actually get done?]
Key bottlenecks:               [where does it slow down or break?]
Automation level:              [what is manual that could/should be automated?]
```

---

### 6 · FINANCIALS
```
Revenue:         [range or known figure]
ARR/MRR:         [if SaaS]
Burn rate:       [if known]
Runway:          [estimated]
Unit economics:  [CAC, LTV, payback period — if known]
Funding:         [investors, round, amount]
```

---

### 7 · COMPETITORS
```
Direct:          [who does the same thing?]
Indirect:        [who solves the same problem differently?]
Their moat:      [what makes the strongest competitor hard to displace?]
Differentiation: [where does this company actually win?]
Threat level:    [1-10 for each competitor]
```

---

### 8 · STRATEGY
```
Stated direction:       [what does leadership say they're building toward?]
Actual bets:            [what are they actually investing in?]
Constraints:            [capital, talent, market, regulatory]
Key strategic questions: [what is genuinely undecided?]
```

---

### 9 · TECHNOLOGY
```
Stack:           [key technologies]
Debt level:      [estimated low/medium/high]
Capabilities:    [what can they build? what can't they?]
AI posture:      [ignoring | experimenting | integrating | AI-native]
```

---

### 10 · MARKETS
```
TAM:             [estimated total addressable market]
Segment focus:   [which part of the market are they targeting?]
Growth:          [is the market growing, flat, or shrinking?]
Timing:          [is the timing right for their approach?]
```

---

### 11 · RISKS
```
Key threats:     [top 3 things that could kill or significantly damage this company]
Mitigation:      [are they addressing these? how?]
Black swans:     [what low-probability, high-impact event would change everything?]
```

---

### 12 · DECISIONS IN FLIGHT
```
Open questions:  [what is genuinely undecided right now?]
Pending bets:    [what have they committed to but not yet validated?]
Your role:       [what decisions do you influence? what do you need to know?]
```

---

## PROVENANCE RULES

Every claim in this model must be tagged:
- `[FACT]` — verifiable, citable
- `[HYPOTHESIS]` — inferred from evidence, not confirmed
- `[UNKNOWN]` — not yet found; needs investigation

Never present hypotheses as facts. Date all claims. Contradictions are flagged, never buried.

---

## GATES — checkable (a fresh agent evaluates each true/false)

Each gate names what to observe, the expected value, and the action on fail. No gate passes on vibes.

```json
{
  "all_12_sections_present":        { "observe": "count of ### headings 1–12 with at least one non-placeholder field filled", "expect": "== 12", "on_fail": "BLOCK" },
  "every_field_tagged":             { "observe": "fields lacking a [FACT]|[HYPOTHESIS]|[UNKNOWN] tag", "expect": "== 0", "on_fail": "BLOCK — untagged field corrupts downstream recommendations" },
  "facts_carry_a_source":           { "observe": "[FACT] lines with no citation (URL, filing, doc, named person)", "expect": "== 0", "on_fail": "BLOCK — a FACT with no source is a HYPOTHESIS in disguise" },
  "contradictions_flagged":         { "observe": "claims that conflict with another claim and are not marked CONTRADICTION", "expect": "== 0", "on_fail": "BLOCK if buried" },
  "all_claims_dated":               { "observe": "claims with no as-of date", "expect": "== 0", "on_fail": "WARN" },
  "missing_declared_per_section":   { "observe": "sections with zero [UNKNOWN] tags AND zero stated gaps", "expect": "== 0", "on_fail": "BLOCK — every model has gaps; a section with none is under-investigated, not complete" },
  "top_3_questions_cite_sections":  { "observe": "of the 3 strategic questions, how many name a section # they come from", "expect": "== 3", "on_fail": "BLOCK" },
  "next_move_grounded":             { "observe": "RECOMMENDED NEXT MOVE references a specific field in the model by section", "expect": "true", "on_fail": "BLOCK — generic advice" }
}
```

---

## WORKED EXAMPLE — `/business-os-intake IdeaWake — Mike is on retainer; goal is winning IdeaWake more enterprise customers`

Abbreviated to the load-bearing fields (full run fills all 12). Tags and dates are part of the output, not commentary.

**1 · COMPANY** — Business model: `[FACT, as-of 2026-06-11]` per-seat + platform SaaS license; enterprises pay annually to run internal innovation/idea-management programs. Stage: `[HYPOTHESIS]` growth (named enterprise logos, no public mega-round). HQ: `[UNKNOWN]` — not yet confirmed.

**2 · PEOPLE** — CEO: `[FACT]` Coby (verify spelling before any outbound — source: Mike, retainer context). Decision style: `[UNKNOWN]`. Key gap: `[HYPOTHESIS]` enterprise-grade demand-gen / ABM motion looks thin given the logo tier they already serve.

**3 · CUSTOMERS** — ICP: `[FACT]` AbbVie / Kroger / US-Bank-tier enterprises (Fortune-500, regulated, multi-BU). JTBD: `[HYPOTHESIS]` "give us a governed way to surface and triage employee/partner ideas at scale without it dying in spreadsheets." Anti-ICP: `[HYPOTHESIS]` SMBs — seat math and procurement overhead don't fit.

**4 · OFFERS** — Differentiation: `[HYPOTHESIS]` enterprise governance/workflow depth over consumer-grade idea boards. Weakness: `[UNKNOWN]` — no teardown of their funnel/onboarding yet.

**7 · COMPETITORS** — Direct: `[HYPOTHESIS]` Brightidea, Qmarkets, HYPE Innovation. Threat level: `[UNKNOWN]` per-competitor (needs scored teardown). `CONTRADICTION` to resolve: "growth stage" (§1) vs. "thin demand-gen" (§2) — either the logos came inbound/founder-led, or there's an unseen GTM engine.

**8 · STRATEGY** — Key strategic question: `[HYPOTHESIS]` are they trying to move up-market into bigger enterprise seats, or widen into mid-market? The answer changes Mike's entire GTM recommendation.

**TOP 3 STRATEGIC QUESTIONS** (each cites a section):
1. (§2,§7) If demand-gen is thin yet AbbVie-tier logos are landed, what is the *actual* acquisition channel — and is it repeatable, or founder-relationship-bound?
2. (§3,§8) Up-market (bigger seats in existing-tier accounts) vs. broaden to mid-market — which does Coby believe, and does the product support it?
3. (§4,§7) Where does IdeaWake measurably win vs. Brightidea/Qmarkets in a head-to-head enterprise eval — and is that win provable in a demo?

**WHAT IS STILL MISSING:** HQ/geo, CEO decision style, pricing range, unit economics, funding specifics, competitor threat scores, product weaknesses. Sources to close: their site + careers page, Crunchbase/PitchBook, G2/Capterra reviews, a 40-prospect persona teardown, and a direct ask to Coby on §8.

**RECOMMENDED NEXT MOVE:** Before any deck or outreach, close §7 with a scored competitor teardown (Brightidea/Qmarkets/HYPE) and §3 with 3 real customer-pain quotes from G2 — those two fields are what every "win more enterprise customers" recommendation will hang on. Grounded in §3 + §7, not generic.

---

## OUTPUT

After completing the 12-part model:

**TOP 3 STRATEGIC QUESTIONS this model surfaces:**
1. [question this model raises that wasn't obvious before]
2. [question]
3. [question]

**WHAT IS STILL MISSING:**
[explicit declaration of what you don't know and where to find it]

**RECOMMENDED NEXT MOVE:**
[one specific action, grounded in the model — not generic advice]

---

## HOW THIS GETS FAKED (catch these)

1. **Tag laundering** — slapping `[FACT]` on an inference to clear the `every_field_tagged` gate.
   *Tell:* a `[FACT]` line with no source. Run `facts_carry_a_source` — every FACT must name a URL, filing, review, or person.
2. **Zero-UNKNOWN polish** — filling all 12 sections so it *looks* complete, with no gaps named.
   *Tell:* a section with no `[UNKNOWN]` tag and no stated gap. A real model of a company you don't run always has holes; `missing_declared_per_section` flags the over-confident section.
3. **Generic question dressed as specific** — "How do they improve sales?" with no section behind it.
   *Tell:* a TOP-3 question that doesn't name a section # — it would read identically for any SaaS. `top_3_questions_cite_sections` catches it.
4. **Contradiction burial** — smoothing two conflicting claims into one confident sentence instead of flagging.
   *Tell:* no `CONTRADICTION` marker anywhere despite mixed evidence (e.g. "growth stage" + "thin GTM"). A model with conflicting inputs and zero flagged contradictions was sanded, not investigated.

---

## OUTPUT CONTRACT (what a run MUST return — verifiable)

A completed `/business-os-intake` returns, in order:
1. **The 12-part model**, every filled field carrying exactly one of `[FACT] | [HYPOTHESIS] | [UNKNOWN]` and an as-of date.
2. **TOP 3 STRATEGIC QUESTIONS**, each prefixed with the section number(s) it derives from.
3. **WHAT IS STILL MISSING** — a list, with a named source to close each gap.
4. **RECOMMENDED NEXT MOVE** — one action, referencing specific section fields.
5. **GATE RESULTS** — the 8 gates above, each printed `name: PASS/FAIL` with the observed value. Any BLOCK ⇒ the run is not done; fix and re-run, do not present partial as final.

A run missing any of items 1–5, or presenting a BLOCK gate as passed, is non-compliant.

---

## DEAD VERSION (reject this)

> "IdeaWake is a B2B SaaS startup in the innovation management space. They have enterprise customers and are growing. We should focus on their product roadmap and sales motion."

Generic. No model. Every recommendation that follows is advice for any B2B SaaS company. The alive version knows IdeaWake specifically — who Coby is, what deal sizes look like, what customers actually complain about, what's undecided right now.


---

## FULL-STACK CODEGEN (this is a builder)

This procedure emits **running code**, not just a plan. Once the harness has designed the
transformation and named the spec, the IMPLEMENT step calls the generator bridge — it does
NOT hand-write the app:

```bash
rig build business-os-intake "<the spec you authored>" --out ./out --verify
```

or via MCP: `rig_build(procedure="business-os-intake", spec="...", verify=true)`.

Routing: `business-os-intake` -> archetype **a1** (the existing app_studio full-stack generator:
FastAPI backend + Alembic migrations + OpenAPI + React frontend + typed TS client where the
archetype includes them).

**Loop exit-test (checkable):** the generated tree exists AND (for full-stack archetypes)
`backend_present` and `frontend_present` are both true AND `--verify` (tsc --noEmit + vite
build) is green. Files written without a green build do NOT pass the gate — that is the dead
version (code that exists but does not run).
