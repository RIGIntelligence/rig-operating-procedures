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

## GATES

```json
{
  "facts_separated_from_hypotheses": "BLOCK if not — hypothesis presented as fact corrupts all downstream recommendations",
  "contradictions_flagged": "BLOCK if buried",
  "all_claims_dated": "WARN if missing",
  "what_is_missing_declared": "required — every model has gaps; name them",
  "no_generic_advice": "BLOCK — every recommendation must cite a specific part of this model"
}
```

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

## DEAD VERSION (reject this)

> "IdeaWake is a B2B SaaS startup in the innovation management space. They have enterprise customers and are growing. We should focus on their product roadmap and sales motion."

Generic. No model. Every recommendation that follows is advice for any B2B SaaS company. The alive version knows IdeaWake specifically — who Coby is, what deal sizes look like, what customers actually complain about, what's undecided right now.
