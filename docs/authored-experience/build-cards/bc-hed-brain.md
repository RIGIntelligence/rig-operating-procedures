# HED Brain Build Card
**AUTHORED EXPERIENCE BUILD CARD**
**The Operator's Decision IS the Second Brain**

> The transformation is: *HED employee asks an unanswerable question → authored insight arc → confident, owned, time-bound decision.*
> Not "a dashboard was built." Not "data was retrieved."
> The employee asked something hard, and the system handed back a decision-quality answer — with the uncertainty declared, the sources cited, and the reasoning visible.
> If the decision-maker doesn't trust the answer enough to act on it, the build failed.

---

## What This System Produces

**Entry state:** An HED employee has a question that currently requires 4 meetings, 3 spreadsheets, and 2 Slack threads to partially answer — and they still aren't sure if they got it right.
**Exit state:** They ask the HED Brain. It returns a structured insight arc: the answer, the confidence level, the evidence behind it, what's missing, and the recommended next action. They decide. They own it.

The system is not a search engine. It's an authored reasoning loop — one that surfaces anomalies, flags contradictions, and routes to the right domain expert when the question needs one. It is a second brain for the organization, not a database with a chat interface.

---

## The Transformation Arc

```
Unanswerable Question
       ↓
   Domain Routing
       ↓
   Evidence Assembly
       ↓
   Anomaly / RCA Detection ← This is the valley.
       ↓                      The system doesn't skip the hard part.
   Domain Reasoning            It confronts the contradiction first.
       ↓
   Confidence-Banded Answer
       ↓
   Owner Routing + Approval Gate
       ↓
   Committed Decision (with declared gaps)
```

**The valley matters.** An insight system that skips anomaly detection produces confident-sounding wrong answers. The HED Brain is designed to surface what's uncertain before presenting what's confident. The answer rises from the investigation — it is not asserted at the top and then padded with data.

---

## The 11-Agent ConductorAgent Mesh

### 6 Domain Agents

| Agent | Domain | What They Reason Over |
|---|---|---|
| **Finance-DA** | Financial intelligence | Budget adherence, cost variance, forecast drift, capital allocation signals |
| **HR-DA** | People intelligence | Headcount trends, attrition signals, performance patterns, org health indicators |
| **Operations-DA** | Process intelligence | Throughput, cycle time, bottleneck detection, capacity planning signals |
| **Compliance-DA** | Regulatory and risk intelligence | Policy adherence, regulatory exposure, audit trail integrity, risk flags |
| **Market-DA** | External intelligence | Competitive signals, market trend alignment, customer behavior patterns |
| **Tech-DA** | Technical systems intelligence | System health, integration status, capability gaps, technical debt signals |

Each domain agent reasons over its domain using the evidence the 5 personas assembled. Domain agents do not retrieve — they reason. The separation is intentional.

### 5 Personas (Evidence Assembly)

| Persona | Role | What They Do |
|---|---|---|
| **Scout** | Source finder | Identifies which connected data sources contain relevant evidence for the question |
| **Extractor** | Data puller | Retrieves structured records from source systems — no inference, only extraction |
| **Grapher** | Relationship mapper | Links extracted facts into a knowledge graph; surfaces connections the question didn't ask for |
| **Reasoner** | Inference engine | Applies domain-specific reasoning chains over the graph; flags anomalies and contradictions |
| **Router** | Decision router | Routes the reasoned insight to the correct human owner with context, confidence level, and recommended next action |

### The Value Stream

```
Question arrives → Scout identifies relevant sources
                 → Extractor pulls structured evidence
                 → Grapher links and maps relationships
                 → Reasoner applies domain logic; flags anomalies
                 → Domain Agent generates insight arc
                 → Router packages for human owner
                 → Approval gate (if action required)
                 → Decision logged to ProofPacket
```

---

## Decision-Confidence Curve

The HED Brain does not present conclusions at uniform confidence. Every answer carries an explicit confidence band, declared missing information, and a recommended action calibrated to the uncertainty level.

```
Confidence Band Architecture:

HIGH (≥ 80%):
  Evidence: multiple corroborating sources, no contradictions found
  Missing info: declared (none impeding action)
  Recommendation: act with stated conditions

MEDIUM (50–79%):
  Evidence: partial corroboration, some gaps
  Missing info: declared (specific named gaps)
  Recommendation: act if named gaps can be resolved; here's how to resolve them

LOW (< 50%):
  Evidence: limited, conflicting, or too stale to trust
  Missing info: declared (structural — more data needed before reasoning is valid)
  Recommendation: gather first; here's the fastest path to the missing evidence

ANOMALY DETECTED (any confidence level):
  System detects a contradiction between retrieved evidence and expected patterns.
  RCA (Root Cause Analysis) runs before recommendation is issued.
  Answer is NOT presented until anomaly is characterized.
  The valley is authored: the system says "something doesn't match" before it says "here's what to do."
```

**Rule:** An answer without a confidence band is not a HED Brain answer. It is a hallucination in a well-formatted box. The band is non-negotiable.

---

## Gates and Quality Standards

### Cite Before You State

Every quantitative claim in a HED Brain response must have a traceable source citation:
- Source system name
- Record identifier or query reference
- Retrieval timestamp (staleness matters)
- Confidence contribution (does this source corroborate or conflict?)

Zero tolerance for uncited quantitative claims. Uncited claims = 0% confidence, regardless of how confident the Reasoner persona sounds.

### Declared Missing Information

Every HED Brain response must include a `missing_info` field. If nothing is missing, that must be stated explicitly — not omitted. Omission is not the same as completeness.

```json
"missing_info": {
  "gaps": ["string — named specific gap"],
  "impact_on_confidence": "string — how this gap affects the answer",
  "resolution_path": "string — fastest way to get this information"
}
```

### ISO Governance — Proprietary Data Handling

- Proprietary HED data never written to external systems without explicit approval
- On-premise first: reasoning runs locally where data classification requires it
- Every promoted signal (any insight that informs a durable decision) requires a signed ProofPacket
- Immutable audit log: every query, every retrieval, every inference is logged with agent ID, timestamp, and version
- Silent writes are a hard block — no data mutation without a routed approval gate

### 550-Question Acceptance Framework

The HED Brain is validated against a 550-question acceptance suite before any deployment gate. The suite covers:

| Category | Question Count | What It Tests |
|---|---|---|
| Factual retrieval | 100 | Accuracy of evidence extraction |
| Confidence calibration | 100 | Does stated confidence match actual accuracy? |
| Anomaly detection | 75 | Does the system surface contradictions before conclusions? |
| Missing info declaration | 75 | Does the system declare gaps instead of filling them with inference? |
| Routing accuracy | 75 | Does the Router land with the right human owner? |
| Adversarial (deliberately wrong inputs) | 75 | Does the system fail gracefully rather than confidently wrong? |
| Cross-domain reasoning | 50 | Can the system integrate evidence from multiple domain agents? |

A deployment gate requires ≥ 92% pass rate on factual retrieval, ≥ 88% on confidence calibration, and 100% pass rate on adversarial failure modes.

---

## Build Phases

### Phase 0: Data Connectors + Ingestion Layer
**Goal:** Every connected HED data source can push structured records into the ingestion pipeline without data loss or transformation error.

Deliverables:
- Connector per source system (Finance ERP, HR system, Ops dashboards, Compliance logs, Market feeds, Tech monitoring)
- Ingestion schema: normalized record format per domain
- Staleness tracking: every record carries a `retrieved_at` timestamp
- Data classification tags: proprietary / sensitive / public per record class

Gate: All connectors operational, zero data loss on 1000-record smoke test per source.

### Phase 1: Extraction + Knowledge Graph
**Goal:** The Extractor and Grapher personas can pull structured evidence and link it into a navigable knowledge graph given any well-formed question.

Deliverables:
- Extractor: structured query interface to each connector
- Grapher: entity-relationship builder (org chart links, financial roll-ups, process dependencies)
- Contradiction scanner: flags when two sources disagree on the same fact
- Graph API: queryable by the Reasoner and domain agents

Gate: Given 50 test questions, Extractor + Grapher return relevant evidence for ≥ 90% of questions within latency threshold.

### Phase 2: Domain Agent Reasoning Layer
**Goal:** Each domain agent can take assembled evidence and return a structured insight arc — with confidence band, declared gaps, and anomaly characterization if triggered.

Deliverables:
- Per-domain reasoning chains (domain-specific logic for Finance, HR, Ops, Compliance, Market, Tech)
- Anomaly detection hooks: each domain agent surfaces contradictions before generating conclusions
- RCA workflow: when anomaly detected, structured root cause investigation before recommendation
- Confidence band engine: calibrated per domain, Brier-scored over time

Gate: Domain agents pass relevant subset of 550-question acceptance suite (≥ 88% on confidence calibration per domain).

### Phase 3: Cockpit (Query Interface + Owner Routing)
**Goal:** HED employees can ask questions in natural language, receive structured insight arcs, and route decisions to the right owner — all within a single interface.

Deliverables:
- Query interface: natural language question → structured routing to correct domain agent(s)
- Router persona: packages insight arc, confidence band, missing info, and recommended action for human owner
- Owner routing logic: maps question type to accountable human
- Approval gate UI: any recommended action above a defined stakes threshold requires human approval before execution
- ProofPacket signer: signs completed decisions to immutable audit log

Gate: 20 live test questions from real HED employees. ≥ 85% rated as "I trust this enough to act on it."

### Phase 4: Calibration + Learning
**Goal:** The system gets better. Confidence bands tighten over time as Brier scores are tracked. Reasoning chains are updated as domain patterns evolve.

Deliverables:
- Brier score tracking per domain agent (forecasting accuracy over time)
- Calibration dashboard: shows confidence drift, accuracy gaps, and recommended chain updates
- Learning loop: approved decisions feed back into the system as calibration data (with human review)
- Anomaly pattern library: recurring anomaly types are documented and fast-pathed

Gate: After 90 days of production use, average confidence calibration error < 15% across all domains.

---

## Gate JSON

```json
{
  "connectors_operational": "boolean — Phase 0 gate",
  "graph_coverage": "float — % of test questions with relevant evidence returned",
  "domain_reasoning_calibrated": "boolean — ≥ 88% on confidence calibration per domain",
  "anomaly_detection_live": "boolean — no conclusion precedes anomaly characterization",
  "all_claims_cited": "boolean — zero uncited quantitative claims",
  "missing_info_declared": "boolean — every response includes missing_info field",
  "owner_routing_accurate": "boolean — ≥ 90% routing accuracy on 550Q suite",
  "approval_gate_active": "boolean — high-stakes actions require explicit human approval",
  "proofpacket_signed": "boolean — per promoted signal",
  "audit_log_immutable": "boolean — all queries, inferences, and decisions logged",
  "acceptance_suite_pass_rate": "float — must be ≥ 0.92 on factual retrieval",
  "employee_trust_rating": "float — ≥ 0.85 on Phase 3 live test"
}
```

---

## DoneContract

The build is done when ALL of the following are true — not when a chatbot returns answers:

- [ ] All 6 domain agents reason over live data (not mocks)
- [ ] All 5 personas operate in the evidence assembly pipeline
- [ ] Confidence bands are present on every response — no band = hard block
- [ ] Missing info is declared on every response — silence is not completeness
- [ ] Anomaly detection runs before conclusions — RCA authored when triggered
- [ ] All quantitative claims cite source, retrieval timestamp, and confidence contribution
- [ ] Proprietary data governance compliant — on-prem where required, audit log active
- [ ] 550-question acceptance suite passes at required thresholds
- [ ] ProofPacket signed per promoted signal
- [ ] Human approval gate active for high-stakes / irreversible decisions
- [ ] Phase 4 calibration loop live — system is designed to get better, not just work once

An HED employee who asks a hard question and gets back a confident-sounding wrong answer is worse off than before the system existed. The build is not done until the answer earns the trust it asks for.

---

## Invocation

```bash
# Invoke via /hed-brain-build
# Required: --phase 0|1|2|3|4|all
# Optional: --domain finance|hr|ops|compliance|market|tech|all (default: all)
# Optional: --acceptance-suite-run (triggers 550Q validation)
#
# Example:
# /hed-brain-build --phase 2 --domain finance --acceptance-suite-run
#
# Approval gate fires automatically before any Phase 3+ action writes to live systems.
# ProofPacket sealer runs at phase completion.
```
