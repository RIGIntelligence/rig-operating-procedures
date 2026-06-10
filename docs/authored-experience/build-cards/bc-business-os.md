# BUILD CARD: The Business OS
## The Business Model IS the Operating System

**Transformation Arc:**
Generic strategic advisor → Doctrine-aware co-pilot who knows this specific company → Recommendations that actually fit

---

## The Prime Claim

Every generic strategic framework fails for the same reason: it doesn't know this company. It gives you Porter's Five Forces for a business whose actual moat is a single relationship. It gives you churn analysis for a product where the real problem is activation. It gives you "focus on retention" to a founder whose retention is 94% and whose acquisition is broken.

A Business OS fixes this at the source. It is not a note-taking system, a wiki, or a CRM. It is a **living model of the actual company** — a set of operating objects with provenance, version, and date — that every recommendation flows through before it reaches the founder.

The Business OS is what turns an AI assistant from "generally smart about business" into "specifically right about yours."

---

## The 12-Part Living Model

Every company has exactly these 12 parts. The Business OS maintains a live, versioned model of each.

| Part | What it models | Update trigger |
|------|---------------|----------------|
| **01 Company** | Identity, mission, stage, legal structure | Annually or on pivot |
| **02 People** | Team, roles, capacity, culture signals | Monthly or on hire/departure |
| **03 Customers** | ICP, segments, personas, behavioral patterns | After every 10 customer conversations |
| **04 Offers** | Products, services, pricing, packaging, positioning | On any offer change |
| **05 Workflows** | Core operational loops, handoffs, bottlenecks | Quarterly or on process change |
| **06 Financials** | Revenue, burn, runway, unit economics, CAC/LTV | Monthly |
| **07 Competitors** | Named competitors, positioning matrix, threat map | Quarterly |
| **08 Strategy** | Current thesis, bets, trade-offs explicitly made | On strategy decision |
| **09 Tech** | Stack, architecture, technical debt inventory | On significant tech change |
| **10 Markets** | TAM/SAM/SOM, market dynamics, timing thesis | Quarterly |
| **11 Risks** | Known risks, mitigation status, residual exposure | Monthly |
| **12 Decisions** | Decisions in flight, pending, recently resolved | Continuously |

---

## Folder Structure

```
business-os/
├── 00_START_HERE/
│   ├── README.md              — how to use this OS
│   ├── INTAKE_TEMPLATE.md     — what to fill in before any recommendation
│   └── UPDATE_LOG.md          — changelog for the entire OS
├── 01_COMPANY/
│   ├── identity.md            — mission, vision, stage, values (lived, not aspirational)
│   └── founding-story.md      — the actual origin, not the pitch narrative
├── 02_PEOPLE/
│   ├── team.md                — names, roles, capacity, tenure
│   └── culture-signals.md     — observed behaviors, not stated values
├── 03_CUSTOMERS/
│   ├── icp.md                 — ideal customer profile with evidence
│   ├── segments.md            — named segments with size estimates
│   └── personas/              — one file per persona with behavioral data
├── 04_OFFERS/
│   ├── products.md            — what exists, what it does, pricing
│   └── positioning.md         — how we explain it, what we compete against
├── 05_WORKFLOWS/
│   ├── core-loops.md          — acquisition, activation, delivery, renewal
│   └── bottlenecks.md         — known constraints + current mitigation
├── 06_FINANCIALS/
│   ├── metrics.md             — MRR, ARR, burn, runway, CAC, LTV
│   └── unit-economics.md      — margin by product/segment
├── 07_COMPETITORS/
│   ├── competitor-matrix.md   — feature/position matrix
│   └── threat-map.md          — who could hurt us and how
├── 08_STRATEGY/
│   ├── current-thesis.md      — the actual bet being made right now
│   └── trade-offs.md          — what we are explicitly not doing and why
├── 09_TECH/
│   ├── stack.md               — technologies, versions, owners
│   └── tech-debt.md           — known debt with severity ratings
├── 10_MARKETS/
│   ├── tam-sam-som.md         — size estimates with evidence
│   └── timing-thesis.md       — why now? what changed?
├── 11_RISKS/
│   ├── risk-register.md       — named risks, probability, impact, mitigation
│   └── residual-exposure.md   — what remains after mitigation
├── 12_DECISIONS/
│   ├── in-flight.md           — decisions being evaluated now
│   ├── pending.md             — decisions waiting on information
│   └── resolved/              — one file per resolved decision, with rationale
└── _INTEL/
    ├── raw/                   — unprocessed intel drops
    ├── normalized/            — claim-tagged, hypothesis-tagged intel
    └── contradictions.md      — active contradictions in the model
```

---

## Operating Objects Rule

These are not notes. They are operating objects.

Every entry has:
- **Provenance:** where did this claim come from? (conversation, document, observation, inference)
- **Confidence:** high (verified), medium (strong signal), low (hypothesis)
- **Date:** when was this true? (models decay — last-seen date is required)
- **Version:** what did we believe before? (the previous version lives in git history)

**Example (wrong):**
```
Customers: SMBs in manufacturing, value automation
```

**Example (correct):**
```
ICP Segment: Manufacturing SMBs (10-100 employees)
Evidence: 12 of 18 paid customers (67%), avg ACV $18K
Behavioral signal: buy when ops manager is the champion, not IT
Last verified: 2026-06-01 (3 customer interviews)
Confidence: HIGH
Contradictions: 2 enterprise deals in pipeline contradict SMB-only thesis — see _INTEL/contradictions.md
```

The difference is everything. The first is something you wrote. The second is something you can make decisions from.

---

## Source-to-Model Pipeline

Raw intel enters the OS through a structured normalization process:

```
Raw intel (meeting notes, docs, data, conversations)
  → extract claims (what specific things are being asserted?)
  → normalize claim (source, date, confidence, domain: 01-12)
  → tag hypothesis (what does this confirm, update, or contradict in the model?)
  → surface contradictions (does this conflict with anything in the model?)
  → update model (update the relevant section; previous version → git)
  → update contradiction log (if applicable)
  → mark decisions triggered (does this change anything in 12_DECISIONS/in-flight?)
```

Every piece of intel that doesn't touch the model is organizational noise. The pipeline forces every input to either update the model or get discarded. There is no neutral storage.

---

## The 7 Gates

Before any claim modifies the Business OS, it passes seven gates. A claim that fails any gate is flagged, not buried.

### Gate 1: Source
- Is this citable? Can we trace it to a specific person, document, or data source?
- Inference is allowed but must be labeled as inference, not observation.

### Gate 2: Model
- Which part of the 12-part model does this update?
- If it doesn't map to one of the 12 parts, it doesn't belong in the OS.

### Gate 3: Contradiction
- Does this conflict with any existing claim in the OS?
- Contradictions are **flagged and surfaced** — never silently resolved by accepting the newer claim.
- The founder decides which version of reality to operate from.

### Gate 4: Opportunity
- Does this create or invalidate an actionable opportunity?
- If yes, does an opportunity card exist? If not, create it.

### Gate 5: Doctrine
- Does this fit the company's actual strategy (08_STRATEGY/current-thesis.md)?
- An opportunity that contradicts the current strategic thesis is not automatically bad — it may be the signal that the thesis needs updating. But the tension must be surfaced, not smoothed over.

### Gate 6: Privacy
- Who needs to know this? (public / internal / private / restricted)
- Private and restricted claims require access controls before they enter the OS.

### Gate 7: Action
- Does this change what we recommend to the founder right now?
- If yes, queue a recommendation update. If no, the intel is filed but no action triggered.

---

## Business OS Intake Template

Before any recommendation is generated, fill in this template. A recommendation without an intake is not a recommendation — it is a guess.

```markdown
## Business OS Intake

**Session date:** YYYY-MM-DD
**Founder:** [name]
**Company:** [name, stage, sector]
**Question being answered:** [exact question]

### Current State (pull from OS or fill in fresh)

**Stage:** [pre-seed / seed / Series A / etc]
**MRR / ARR:** $
**Runway:** X months at $Y/month burn
**Team size:** N (X engineers, Y sales, Z ops)
**Current customer count:** N
**ICP confidence:** HIGH / MEDIUM / LOW

### Strategic Context (pull from 08_STRATEGY)

**Current thesis:** [one sentence]
**Active bets:** [list]
**Explicit trade-offs:** [what are we NOT doing?]

### What's Changed Since Last Session

**New intel:** [anything that updates the model]
**Resolved decisions:** [what got decided?]
**Contradictions surfaced:** [any new conflicts in the model?]

### The Actual Question

[Not the polite version — the real question under the real anxiety]
```

A complete intake takes 10-15 minutes. An incomplete intake produces advice that fits a generic company, not this one.

---

## Memory Update Protocol

After every meeting, decision, or significant event, the OS gets updated. This is non-negotiable. The OS that isn't updated is just a wiki — and wikis don't run companies.

**Standard update cycle (after every session with founder):**

1. Pull new claims from session notes
2. Run each through the 7 gates
3. Update relevant sections of the OS
4. Flag any contradictions in `_INTEL/contradictions.md`
5. Move any resolved decisions to `12_DECISIONS/resolved/`
6. Queue any triggered recommendations
7. Update `00_START_HERE/UPDATE_LOG.md` with a one-line changelog entry

**Minimum update frequency by section:**

| Section | Minimum update |
|---------|---------------|
| 06 Financials | Monthly (MRR, burn, runway) |
| 03 Customers | After every 10 customer conversations |
| 11 Risks | Monthly |
| 08 Strategy | After any significant decision |
| 12 Decisions | Continuously (after every meeting) |
| Everything else | Quarterly or on trigger event |

---

## The Anti-Pattern

**Company wiki:** A repository of things that were true once, organized for humans to search. Updated when someone remembers to. Consulted never. Contains the ICP doc from 2023, the strategy deck from the Series A, and seventeen versions of the positioning statement.

**Business OS:** A versioned model of what is true now, organized for inference. Updated on a protocol. Consulted before every recommendation. Contains the ICP with behavioral data, the strategy thesis with explicit trade-offs, and exactly one current positioning statement with evidence.

The difference is not the information. The difference is the discipline. The OS is only as good as the update cadence. A Business OS that isn't updated in 60 days is a company wiki with extra steps.

Build the OS. Run the update protocol. Watch the recommendations get sharper.

---

## Operating Law

The Business OS is not for the founder to read. It is for the AI to reason from. The value is not the knowledge captured — it is the inference quality it enables. Every recommendation that flows through the OS is grounded in the specific geometry of this company. Every recommendation that bypasses the OS is general advice dressed in specific language.

The OS is the difference between a consultant and a co-pilot.

Build it. Update it. Trust it.
