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
- **Checkable:** PASS = the claim line names a specific person, document, or dataset AND carries a date. "Team conversation" with no name and no date = FAIL. Inferred claims contain the literal word `inference`.

### Gate 2: Model
- Which part of the 12-part model does this update?
- If it doesn't map to one of the 12 parts, it doesn't belong in the OS.
- **Checkable:** PASS = the exact target file path under one of the 12 numbered directories is written next to the claim. No path = FAIL; the claim is discarded or parked in `_INTEL/raw/`.

### Gate 3: Contradiction
- Does this conflict with any existing claim in the OS?
- Contradictions are **flagged and surfaced** — never silently resolved by accepting the newer claim.
- The founder decides which version of reality to operate from.
- **Checkable:** PASS = the target section was searched for conflicting claims and either (a) none found, or (b) an entry naming BOTH claims was added to `_INTEL/contradictions.md`. A newer claim replacing an older one with no contradictions entry = FAIL — verify with `git diff` on the section.

### Gate 4: Opportunity
- Does this create or invalidate an actionable opportunity?
- If yes, does an opportunity card exist? If not, create it.
- **Checkable:** PASS = the question is answered yes/no in writing; if yes, an opportunity card file exists and its path is written next to the claim. A "yes" with no card path = FAIL.

### Gate 5: Doctrine
- Does this fit the company's actual strategy (08_STRATEGY/current-thesis.md)?
- An opportunity that contradicts the current strategic thesis is not automatically bad — it may be the signal that the thesis needs updating. But the tension must be surfaced, not smoothed over.
- **Checkable:** PASS = the claim was compared against `08_STRATEGY/current-thesis.md`; if it contradicts the thesis, a dated tension note exists in `_INTEL/contradictions.md` or `08_STRATEGY/trade-offs.md`. A thesis-breaking claim filed with no tension note = FAIL.

### Gate 6: Privacy
- Who needs to know this? (public / internal / private / restricted)
- Private and restricted claims require access controls before they enter the OS.
- **Checkable:** PASS = the claim carries exactly one label from {public, internal, private, restricted}. For private/restricted: a grep of all client-facing artifacts returns zero hits on the claim's content. Unlabeled claim = FAIL.

### Gate 7: Action
- Does this change what we recommend to the founder right now?
- If yes, queue a recommendation update. If no, the intel is filed but no action triggered.
- **Checkable:** PASS = the question is answered yes/no in writing; if yes, a dated entry exists in the recommendation queue. A "yes" with no queue entry = FAIL.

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

## Worked Example — IdeaWake (run 2026-06-10)

The same scenario the `/business-os-intake` command's worked example uses: IdeaWake, an enterprise innovation-management SaaS (CEO: Coby), AbbVie/Kroger/US Bank-tier customers, Mike on retainer rebuilding their GTM (deck, website, LinkedIn engine, 40-prospect persona demo).

### Filled intake

```markdown
## Business OS Intake

**Session date:** 2026-06-10
**Founder:** Coby (CEO)
**Company:** IdeaWake — bootstrapped growth-stage SaaS, enterprise innovation management

**Question being answered:** Should the next retainer deliverable be the website rebuild or the 40-prospect persona demo?

### Current State

**Stage:** Bootstrapped, ~10 years in market, no priced round found [HYPOTHESIS — absence of evidence, checked 2026-06-10]
**MRR / ARR:** est. $1-3M ARR [HYPOTHESIS — logo count × ACV band, wide error bars]; exact figure UNKNOWN — #1 retrieval item
**Runway:** presumed default-alive [HYPOTHESIS — bootstrapped, a decade old]
**Team size:** est. 5-15 [HYPOTHESIS — LinkedIn headcount, pulled 2026-06-10]; no marketing hire [FACT — the retainer's reason to exist]
**Current customer count:** exact count UNKNOWN; flagship logos AbbVie / Kroger / US Bank tier [FACT — named by CEO]
**ICP confidence:** MEDIUM — the logos are FACT, the buying title behind them is HYPOTHESIS

### Strategic Context (pull from 08_STRATEGY)

**Current thesis:** Win net-new enterprise customers via rebuilt GTM assets — deck, website, LinkedIn engine, persona demo [FACT — engagement scope]
**Active bets:** 40-prospect persona demo as the outbound wedge; LinkedIn engine as air cover [FACT]
**Explicit trade-offs:** NOT repositioning the category this quarter; NOT chasing mid-market; advisor pricing never appears in client assets [FACT]

### What's Changed Since Last Session

**New intel:** Competitor HYPE announced an AI idea-scoring feature [HYPOTHESIS — press release, depth unverified]; one anchor-logo renewal lands in Q4 [FACT — CEO mention, 2026-06-10]
**Resolved decisions:** Deck narrative locked → moved to 12_DECISIONS/resolved/
**Contradictions surfaced:** CEO says "enterprise only" but two inbound mid-market demos were accepted last month — logged to _INTEL/contradictions.md

### The Actual Question

Not "which deliverable next." It's: "Will any of this put meetings on my calendar before the next renewal conversation — and which deliverable proves that fastest?"
```

### 12-part model snapshot (what the OS held after this session)

| Part | Current key claim | Tag | Last verified |
|------|------------------|-----|---------------|
| 01 Company | Bootstrapped Milwaukee SaaS, founded ~2015, annual-subscription model | FACT | 2026-06-10 |
| 02 People | CEO Coby runs founder-led sales; no marketing hire | FACT | 2026-06-10 |
| 03 Customers | F1000 innovation-program leads; AbbVie/Kroger/US Bank-tier logos | FACT (logos) / HYPOTHESIS (buying title) | 2026-06-10 |
| 04 Offers | Idea-management platform; ACV est. $20-60K | HYPOTHESIS | 2026-06-10 |
| 05 Workflows | Pipeline = referrals + CEO outreach; top-of-funnel is the bottleneck | FACT | 2026-06-10 |
| 06 Financials | ARR est. $1-3M; exact figure UNKNOWN | HYPOTHESIS / UNKNOWN | 2026-06-10 |
| 07 Competitors | Planview threat 8/10 via suite bundling; status-quo spreadsheets 8/10 | HYPOTHESIS | 2026-06-10 |
| 08 Strategy | Bet: rebuilt GTM assets → net-new enterprise logos | FACT | 2026-06-10 |
| 09 Tech | Multi-tenant web SaaS; AI posture = experimenting | HYPOTHESIS | 2026-06-10 |
| 10 Markets | Category $1-2B, flat-to-modest; AI budget migration is both threat and opening | HYPOTHESIS | 2026-06-10 |
| 11 Risks | Logo concentration; category fatigue; suite bundling | HYPOTHESIS | 2026-06-10 |
| 12 Decisions | Website language (category vs outcome); demo-first vs site-first sequencing | FACT | 2026-06-10 |

### One intel item through the 7 gates

Intel drop: Coby, on the 2026-06-10 call — *"US Bank's program lead is leaving in August."*

1. **Source:** PASS — direct CEO statement, person named, dated 2026-06-10.
2. **Model:** PASS — target paths: `03_CUSTOMERS/personas/us-bank-program-lead.md` and `11_RISKS/risk-register.md`.
3. **Contradiction:** PASS — no conflict; strengthens the existing logo-concentration claim.
4. **Opportunity:** PASS — yes; card created: "succession play — deck in front of the incoming lead within their first 30 days."
5. **Doctrine:** PASS — fits the win-enterprise thesis, but raises a retention-vs-acquisition tension; tension note added to `08_STRATEGY/trade-offs.md`.
6. **Privacy:** RESTRICTED — personnel information; grep confirms it appears in zero client-facing assets.
7. **Action:** YES — recommendation queue entry, dated: "protect the US Bank renewal before spending Q3 outbound effort on net-new."

Resulting recommendation (note it flows FROM the model): *"Sequence the persona demo ahead of the website rebuild — the Q4 anchor renewal [11_RISKS] plus the departing champion [03_CUSTOMERS] means provable pipeline motion matters before brand polish does."* Delete the cited claims and this recommendation collapses. That is the test.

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

## Numeric Rubrics

"Is the OS alive?" is not a feeling. Score it. Three scales, 1-10, anchored at 2 / 5 / 8.

### Model Freshness (1-10)

- **2** — Half the sections are older than 90 days; UPDATE_LOG silent for a month; financials from two quarters ago. This is a wiki.
- **5** — Cadence table mostly honored; 1-2 sections stale past their minimum; contradictions file exists but is empty despite known tensions.
- **8** — Every section inside its minimum cadence; UPDATE_LOG has an entry for every founder session; at least one contradiction open or recently resolved. (A model with zero contradictions ever recorded is not being tested against reality.)
- **BLOCK below 5:** no recommendation may cite a section that is past 2× its minimum update window. Re-verify the section first.

### Claim Quality (1-10)

- **2** — "SMBs in manufacturing, value automation." Undated, unsourced, no confidence label.
- **5** — Claims carry confidence labels, but provenance is vague ("conversations") and every last-verified date is the intake date.
- **8** — The correct-example standard from the Operating Objects Rule: evidence count, behavioral signal, last-verified date, named contradictions.
- **BLOCK below 6** for any claim a recommendation depends on. The recommendation waits until the claim is upgraded.

### Inference Grounding (1-10) — did the recommendation actually flow through the OS?

- **2** — Recommendation names the company but survives a company swap. Swap "IdeaWake" for any B2B SaaS and it still reads fine = it never used the model.
- **5** — Cites OS sections, but only the generic claims ("they're enterprise-focused").
- **8** — Passes the deletion test: remove the cited claims and the recommendation becomes unjustifiable. (See the worked example's sequencing recommendation.)
- **BLOCK below 6:** discard and regenerate from the model.

---

## The Anti-Pattern

**Company wiki:** A repository of things that were true once, organized for humans to search. Updated when someone remembers to. Consulted never. Contains the ICP doc from 2023, the strategy deck from the Series A, and seventeen versions of the positioning statement.

**Business OS:** A versioned model of what is true now, organized for inference. Updated on a protocol. Consulted before every recommendation. Contains the ICP with behavioral data, the strategy thesis with explicit trade-offs, and exactly one current positioning statement with evidence.

The difference is not the information. The difference is the discipline. The OS is only as good as the update cadence. A Business OS that isn't updated in 60 days is a company wiki with extra steps.

Build the OS. Run the update protocol. Watch the recommendations get sharper.

---

## How This Gets Faked

Five ways this procedure becomes motion without substance. Each has an observable tell.

1. **Intake-day wiki.** All 12 parts heroically filled in one session, never touched again. *Tell:* UPDATE_LOG has exactly one entry, and every "last verified" date in the model is identical.
2. **Confidence inflation.** Everything marked HIGH so the model looks authoritative. *Tell:* HIGH-confidence claims with no evidence line; outside-in claims (built from public sources only) marked "verified."
3. **Contradiction silence.** The OS has been live 60+ days and `_INTEL/contradictions.md` is empty. *Tell:* a real company in active contact generates a contradiction roughly every two weeks. Zero contradictions means Gate 3 isn't running, not that the model is clean.
4. **Pipeline bypass.** Intel pasted straight into sections without a gate pass. *Tell:* claims appear in numbered sections with no corresponding `_INTEL/normalized/` entry and no UPDATE_LOG line.
5. **Decoration citations.** Recommendations cite section numbers but read identically to pre-OS advice. *Tell:* the deletion test (Inference Grounding rubric) — strip the citations and nothing changes.

---

## Record After Every Run

After every update cycle or intake, log these six fields. One line goes to the company's `00_START_HERE/UPDATE_LOG.md`; the full record goes to `_INTEL/telemetry.md`; durable cross-company patterns get promoted to project memory.

| Field | What it captures |
|-------|------------------|
| `sections_touched` | Which of 01-12 were updated this run |
| `claims_added` | Counts by tag: FACT / HYPOTHESIS / UNKNOWN |
| `contradictions_open` | Count after this run (trend matters more than the number) |
| `oldest_section_age_days` | Age of the stalest section — the freshness canary |
| `recs_queued` | Recommendations queued, with sections-cited-per-recommendation |
| `next_move_outcome` | Did the previous run's recommended move get taken? (checked at the START of each run) |

The procedure self-improves through `next_move_outcome`: if recommendations keep going untaken, the model is producing advice the founder doesn't believe — which is itself intel for 02_PEOPLE and 08_STRATEGY.

---

## Edge Rules

**When NOT to build a Business OS:**
- A company you'll interact with once — a teardown or the minimum viable version below, not a 12-part model.
- A company you advise less than monthly. The update protocol will fail, and a stale OS is worse than none: it gives confidently wrong answers with provenance theater attached.
- Your own active build projects — that's what HANDOFF.md and project memory are for. Don't duplicate the substrate.

**Degenerate case:** pre-product / pre-revenue. Eight of the 12 parts are UNKNOWN by definition. Don't fake them. Run a PROVISIONAL OS with only 01 Company, 03 Customers (all hypothesis), 08 Strategy, and 12 Decisions active, with a 2-week re-verify on everything. Label every output "PROVISIONAL MODEL."

**Minimum viable version (5 lines, for low-stakes asks):**
```
Business model one-liner [tag + date]
ICP + strongest single piece of evidence [tag + date]
Current thesis / the active bet [tag + date]
Top risk [tag + date]
The open decision being asked about [tag + date]
```
Use it when the stakes are one conversation, not a retainer. Label the output "MVB — not the full model" so nobody mistakes it for a gated OS.

---

## Operating Law

The Business OS is not for the founder to read. It is for the AI to reason from. The value is not the knowledge captured — it is the inference quality it enables. Every recommendation that flows through the OS is grounded in the specific geometry of this company. Every recommendation that bypasses the OS is general advice dressed in specific language.

The OS is the difference between a consultant and a co-pilot.

Build it. Update it. Trust it.
