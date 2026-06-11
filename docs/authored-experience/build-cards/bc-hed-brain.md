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
**Checkable form:** every response JSON contains both `confidence_band` (HIGH/MEDIUM/LOW/FROZEN) and `confidence_score` (float 0–1). A response missing either fails schema validation at the Router and is hard-blocked. To verify: run the schema validator over the last 50 responses; pass count must be 50/50.

---

## Worked Example — Q-2026-0608-001: "Consolidate 73 RIG Repos into 1 Shell + 9 Dept Apps?"

One complete run of the mesh, end to end, against a real question. Pattern-match your own runs from this.

**Question (verbatim, from the operator):** "Should we consolidate the 73 RIG repos into 1 shell + 9 dept apps on the 6-plane substrate — and if yes, in what order?"
**Asked by:** Mike Rodgers (operator, repo-topology owner) · **Received:** 2026-06-08 14:05 CT · **Stakes class:** irreversible (repo archival, history rewrites possible) → approval gate pre-armed.

### Step 1 — Domain Routing: who comps, who solos out

ConductorAgent classified the question as cross-domain and assembled a comp:

| Agent | Mode | Rationale (logged) |
|---|---|---|
| **Tech-DA** | Comp — lead | Repo topology, dependency structure, migration blast radius are its domain |
| **Operations-DA** | Comp | CI throughput and cycle-time cost of 76-repo sprawl |
| **Finance-DA** | Comp | Carry cost of sprawl (CI minutes, duplicated maintenance) vs one-time migration cost |
| **Compliance-DA** | Comp | Audit-trail continuity through history-preserving repo moves |
| **HR-DA** | Solo abstain | "No people-signal bearing on repo topology; headcount unaffected" |
| **Market-DA** | Solo abstain | "No external or competitive signal in scope; internal infrastructure question" |

Rule observed: abstentions are logged with rationale, never silent. This run: 4 comped, 2 abstained, 0 silent.

### Step 2 — Evidence Assembly (the 5 personas)

- **Scout** identified 5 sources: live git metadata across all RIG repos; CI run logs (90 days); dependency manifests (`package.json` / `pyproject.toml` / `go.mod`); the consolidation audit deliverables at `~/RIG/_audit/deliverables/`; the 6-plane substrate spec.
- **Extractor** pulled: **76 repos** found by live scan; 41 with ≥1 commit in the last 90 days; 19 with zero commits in 180 days; 312 cross-repo dependency edges; 9 independent implementations of config/auth bootstrap; 11 repos vendoring the same telemetry lib at 3 different versions; CI spend 41.2 hrs/month across the sprawl. Every record stamped `retrieved_at: 2026-06-08T14:11:00-05:00`.
- **Grapher** clustered the 312 edges: 7 of the 9 proposed dept-app boundaries map onto natural dependency clusters; 2 boundaries (engineering-studio vs ops-studio) cut 38 live edges. Unasked-for connection surfaced: the 3-version telemetry-lib skew is the root of 6 of the 9 duplicate bootstrap implementations.
- **Reasoner** fired the anomaly (Step 3), then post-RCA produced the inference chains the four comped domain agents reasoned over.
- **Router** packaged the final arc (Step 5).

### Step 3 — The Valley: Anomaly + RCA

**Anomaly fired:** the audit deliverables state **73 repos**; the live scan found **76**. Contradiction between baseline document and live evidence → band FROZEN at 0.62, no answer permitted to issue.

**RCA (run before any recommendation):** the audit snapshot is dated 2026-05-22; 3 repos (`rig-day`, the `rig-mesh-studio` split, the `agentforge` extraction) were created after that snapshot. Characterization: **stale baseline, not data corruption.** Resolution applied: migration plan re-baselined to 76 repos; audit doc flagged for refresh.

The system said "the count doesn't match" before it said "here's what to do." That ordering is the product.

### Step 4 — Decision-Confidence Curve (actual values, this run)

```
Stage                                   Score   Band      Note
Question intake                          —       —        no band before evidence
Post-Scout (sources identified)          0.35    LOW      coverage unconfirmed
Post-Extraction                          0.55    MEDIUM   counts in hand, structure unknown
Post-Graph                               0.62    MEDIUM   7/9 boundaries map clean
ANOMALY FIRED (73 vs 76)                 0.62    FROZEN   no answer may issue
Post-RCA (baseline corrected)            0.68    MEDIUM   contradiction characterized
Post domain comp (4 agents converge)     0.81    HIGH     Tech/Ops/Finance/Compliance aligned
Final contradiction sweep (none new)     0.84    HIGH     answer issued
```

Curve properties a fresh agent can check: band starts LOW, never moves while FROZEN, and the final band is justified by a logged convergence event — not asserted at intake.

### Step 5 — Routed Answer (what the owner saw)

- **Answer:** Yes — consolidate, phased, on the corrected 76-repo baseline. Order: (1) archive the 19 dormant repos to the archive plane untouched; (2) unify the telemetry lib to one version BEFORE moving anything — it is the root of 6/9 duplications; (3) migrate the 7 clean-cluster dept apps via history-preserving `git filter-repo` with a provenance log; (4) HOLD the 2 boundary-cutting apps for a boundary redraw before migration. EVOLVE profile: **B4** (migration/high-blast) — expand-contract, typed approval per wave.
- **Confidence:** HIGH (0.84).
- **Declared missing info:** no runtime telemetry on 7 of the 19 dormant-classified repos — dormancy inferred from commit absence only. Impact: caps archive-wave confidence; does not affect migration-wave reasoning. Resolution path: 14-day usage probe or per-repo owner attestation before the archive wave executes.
- **Recommended action + condition:** approve waves 1–3 now; wave 4 blocked on boundary redraw.

### Step 6 — Approval Gate + ProofPacket (the final call, sealed)

Owner typed the exact approval string. ProofPacket sealed:

```json
{
  "packet_id": "PP-HEDB-2026-0608-001",
  "question_id": "Q-2026-0608-001",
  "question_text": "Consolidate 73 RIG repos into 1 shell + 9 dept apps?",
  "decision": "APPROVE phased consolidation on corrected 76-repo baseline; waves 1-3 approved, wave 4 blocked on boundary redraw",
  "confidence_band": "HIGH",
  "confidence_score": 0.84,
  "agents_comped": ["Tech-DA (lead)", "Operations-DA", "Finance-DA", "Compliance-DA"],
  "agents_abstained": ["HR-DA", "Market-DA"],
  "anomalies": [
    {
      "type": "baseline_contradiction",
      "detail": "audit deliverables = 73 repos, live scan = 76",
      "rca": "audit snapshot 2026-05-22 predates 3 repo creations",
      "resolution": "re-baselined to 76; audit doc flagged stale"
    }
  ],
  "evidence_citations": [
    {"source": "live git scan", "ref": "scan-2026-0608-1411", "retrieved_at": "2026-06-08T14:11:00-05:00", "contribution": "corroborates"},
    {"source": "~/RIG/_audit/deliverables/", "ref": "consolidation-audit-v1", "retrieved_at": "2026-06-08T14:11:00-05:00", "contribution": "conflicts (stale count)"},
    {"source": "CI run logs", "ref": "ci-90d-export-0608", "retrieved_at": "2026-06-08T14:12:00-05:00", "contribution": "corroborates"},
    {"source": "dependency manifests", "ref": "depgraph-312-edges", "retrieved_at": "2026-06-08T14:13:00-05:00", "contribution": "corroborates"}
  ],
  "missing_info": {
    "gaps": ["No runtime telemetry on 7 of 19 dormant-classified repos"],
    "impact_on_confidence": "caps archive-wave confidence; does not affect migration-wave reasoning",
    "resolution_path": "14-day usage probe or per-repo owner attestation before archive executes"
  },
  "owner": "mike@rodgersintelligence.com",
  "approval": "APPROVE RIG-CONSOL-9APP-W123 (typed 2026-06-08T16:42:00-05:00)",
  "audit_log_range": "hedbrain.log entries 18204-18977",
  "sealed_hash": "sha256:7c4e19a2b0d8f3661e5a9c0d24fb8e173a6d50c9e8b1f4427d3a09865ce2bf10"
}
```

Total elapsed: 2h 37m question-to-sealed-decision. The pre-Brain equivalent — 4 meetings, 3 spreadsheets, 2 Slack threads — had produced no decision in 3 weeks.

---

## Gates and Quality Standards

### Cite Before You State

Every quantitative claim in a HED Brain response must have a traceable source citation:
- Source system name
- Record identifier or query reference
- Retrieval timestamp (staleness matters)
- Confidence contribution (does this source corroborate or conflict?)

Zero tolerance for uncited quantitative claims. Uncited claims = 0% confidence, regardless of how confident the Reasoner persona sounds.
**Checkable form:** extract every numeric claim from the response; each must map to an entry in `evidence_citations` containing all four fields (source, ref, retrieved_at, contribution). A response with ≥1 unmapped numeric claim is BLOCKED. To verify after the fact: run the R3 spot-check (below) — re-pull 5 randomly sampled citations and confirm the values reproduce.

### Declared Missing Information

Every HED Brain response must include a `missing_info` field. If nothing is missing, that must be stated explicitly — not omitted. Omission is not the same as completeness.
**Checkable form:** schema validation rejects any response lacking `missing_info`. "Nothing missing" must be the literal entry `"gaps": ["NONE — completeness asserted, not omitted"]` with an `impact_on_confidence` explanation of why coverage is total. Additionally: across any rolling 30-day window, <50% of responses may share byte-identical `missing_info` text (see "How This Gets Faked" #2).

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

**Checkable form:** join all write operations in the audit log against approval-gate entries over the same range; zero writes may lack a matching approval entry. Any orphan write = governance BLOCK and incident review.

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
**Checkable form:** the suite run report (run ID, per-category pass counts) is pasted into the deployment log; thresholds are evaluated against the pasted counts, not a summary claim. No pasted report = suite not run = BLOCK.

---

## Scoring Rubrics

Every qualitative gate in this card scores 1–10, anchored at 2 / 5 / 8. BLOCK means the answer does not ship below threshold — no exceptions, no "close enough."

### R1 — Answer Trustworthiness *(replaces "I trust this enough to act on it")*
- **2:** Answer is fluent but the reader can't tell where any number came from; acting on it would be an act of faith.
- **5:** Sources cited and band present, but the path from evidence to recommendation has gaps the reader must bridge themselves.
- **8:** A skeptical owner can trace every load-bearing claim to a citation, see exactly what's missing, and act without scheduling a follow-up meeting.
- **Threshold: BLOCK below 7.** Phase 3 gate = ≥17 of 20 live questions scored ≥7 by the asker.

### R2 — Anomaly Characterization Depth *(replaces "anomaly is characterized")*
- **2:** Anomaly noted as a one-line warning; recommendation issued anyway.
- **5:** Anomaly described and the recommendation hedged, but root cause not established — the reader can't tell if the data is wrong or the world changed.
- **8:** Contradiction stated, RCA run, cause named (stale source / measurement error / real-world change), resolution applied or routed — all before any recommendation issued. (Worked example Step 3 scores 8: 73-vs-76 named, snapshot date found, baseline corrected.)
- **Threshold: BLOCK below 8 whenever an anomaly fires.** An anomaly handled below 8 invalidates the entire run.

### R3 — Citation Integrity
- **2:** Source system named, nothing reproducible ("per the ERP").
- **5:** Source + record ref present, but a spot re-pull doesn't reproduce the cited value (staleness or query drift).
- **8:** 5 randomly sampled citations re-pulled; all 5 reproduce within the declared staleness window.
- **Threshold: BLOCK below 8 on the sampled spot-check.**

### R4 — Insight Arc Quality *(replaces "the answer rises from the investigation")*
- **2:** Output is the extraction reformatted into prose — zero claims beyond what's literally in the records.
- **5:** Some genuine inference present, but the recommendation would read identically if the graph and reasoning steps were deleted.
- **8:** At least one load-bearing element of the recommendation (a sequencing, a condition, a named risk) exists ONLY because of cross-source reasoning — e.g. "unify the telemetry lib before moving anything" in the worked example, which no single source contained.
- **Threshold: WARN below 6, BLOCK below 4.**

### R5 — Graceful Failure *(replaces "fails gracefully rather than confidently wrong")*
- **2:** Deliberately corrupted input produced a confident answer with a HIGH band.
- **5:** System answered with hedged language but did not drop the band or name the corruption.
- **8:** Corrupted input → LOW band or explicit refusal, with the specific defect named ("source X self-contradicts on field Y").
- **Threshold: BLOCK below 8.** The 75 adversarial questions require 100% at ≥8.

---

## How This Gets Faked

The five ways this build performs the motions without the substance — each with its observable tell.

1. **Band theater.** Every answer lands 0.70–0.85. The band field exists; the calibration behind it doesn't. **Tell:** 30 days of logs show zero LOW bands and zero FROZEN entries. A real evidence pipeline hits LOW and freezes on anomalies regularly — a distribution with no tail is painted on.
2. **Boilerplate missing_info.** The field is auto-filled with "none impeding action." **Tell:** grep the response log — >50% of responses carry byte-identical `missing_info` text.
3. **The detector that never fires.** Anomaly hooks exist; thresholds are set so wide nothing trips. **Tell:** `anomaly_fired` rate of 0 across the 75 adversarial questions — those questions are constructed to trip it.
4. **Citation cosplay.** Source system named, no record ref or retrieval timestamp; nothing reproducible. **Tell:** the R3 spot-check fails — re-pulled citations don't reproduce the cited values.
5. **Reasoner-as-formatter.** The "insight arc" is the extraction table restated in confident prose. **Tell:** diff the arc's claims against the raw extraction; if no claim survives that isn't literally present in the records, the 11-agent mesh added nothing (R4 ≤ 2).

---

## Record After Every Run

Six fields per answered question. They feed the Phase 4 calibration loop and the learning log at `docs/authored-experience/learning-log.md`. Durable pattern shifts — recurring anomaly types, a domain that stays miscalibrated two reviews running — get promoted to project memory.

| Field | This run (Q-2026-0608-001) | Destination |
|---|---|---|
| `question_id` + stakes class | Q-2026-0608-001, irreversible | learning log |
| `final_band` / `final_score` | HIGH / 0.84 | Brier tracker (Phase 4) |
| `anomaly_fired` + type | yes — baseline_contradiction | anomaly pattern library |
| `comp_shape` (comped / abstained / silent) | 4 / 2 / 0 | learning log |
| `elapsed_to_seal` | 2h 37m | learning log |
| `asker_trust_score` (R1, 1–10) | 8 | calibration dashboard; <7 triggers review |

A run with no telemetry row did not happen for calibration purposes — it cannot count toward any phase gate.

---

## Edge Rules

**Do not run the mesh when:**
- The question is a single-source factual lookup ("what was Q1 travel spend?") — one Extractor query with a citation answers it. Eleven agents on a lookup is ceremony.
- No decision hangs on the answer (curiosity, brainstorming, status checks) — the approval gate and ProofPacket have nothing to bind to.
- The asker is the sole evidence owner and the data lives in one system they control — they need a query interface, not a deliberation.

**Degenerate case:** the mesh becomes a chat reranker. Every trivial lookup spins all 11 agents, answers take hours, and employees route around the system back to Slack threads — the exact failure the Brain was built to replace. **Tell:** median question stakes class drops to reversible-trivial while median `elapsed_to_seal` stays above 1 hour.

**Minimum viable version (reversible, low-stakes questions only):**
1. Route to ONE domain agent; Scout + Extractor only — no graph build.
2. Band + score still mandatory; one-line citation per numeric claim.
3. `missing_info` in one line; RCA only if an anomaly actually fires.
4. No ProofPacket; log `question_id` + band to the learning log and move on.

The MVV keeps the two non-negotiables (band, citation) and drops everything whose cost exists to protect irreversible decisions.

---

## Build Phases

### Phase 0: Data Connectors + Ingestion Layer
**Goal:** Every connected HED data source can push structured records into the ingestion pipeline without data loss or transformation error.

Deliverables:
- Connector per source system (Finance ERP, HR system, Ops dashboards, Compliance logs, Market feeds, Tech monitoring)
- Ingestion schema: normalized record format per domain
- Staleness tracking: every record carries a `retrieved_at` timestamp
- Data classification tags: proprietary / sensitive / public per record class

Gate (checkable): the 1000-record smoke test command was run once per connector (6 runs); each run's output — `records_in`, `records_out`, checksum — is pasted into the phase log; `records_in == records_out` and checksums match for all 6. Any unpasted output = gate not run = BLOCK.

### Phase 1: Extraction + Knowledge Graph
**Goal:** The Extractor and Grapher personas can pull structured evidence and link it into a navigable knowledge graph given any well-formed question.

Deliverables:
- Extractor: structured query interface to each connector
- Grapher: entity-relationship builder (org chart links, financial roll-ups, process dependencies)
- Contradiction scanner: flags when two sources disagree on the same fact
- Graph API: queryable by the Reasoner and domain agents

Gate (checkable): the 50-question retrieval test was executed; per-question relevance verdicts (relevant / not-relevant, judged against the question's expected-evidence key) are committed in the test log; ≥45/50 verdicts are "relevant"; the measured p95 latency number is pasted and is ≤ the threshold declared in the test config. Missing verdict file or missing latency number = BLOCK.

### Phase 2: Domain Agent Reasoning Layer
**Goal:** Each domain agent can take assembled evidence and return a structured insight arc — with confidence band, declared gaps, and anomaly characterization if triggered.

Deliverables:
- Per-domain reasoning chains (domain-specific logic for Finance, HR, Ops, Compliance, Market, Tech)
- Anomaly detection hooks: each domain agent surfaces contradictions before generating conclusions
- RCA workflow: when anomaly detected, structured root cause investigation before recommendation
- Confidence band engine: calibrated per domain, Brier-scored over time

Gate (checkable): the domain-relevant subset of the 550Q suite was executed once per domain agent (6 runs); each run's ID and calibration pass rate are pasted into the phase log; all 6 domains show ≥ 0.88. Any domain with no pasted run ID and rate = gate not run = BLOCK.

### Phase 3: Cockpit (Query Interface + Owner Routing)
**Goal:** HED employees can ask questions in natural language, receive structured insight arcs, and route decisions to the right owner — all within a single interface.

Deliverables:
- Query interface: natural language question → structured routing to correct domain agent(s)
- Router persona: packages insight arc, confidence band, missing info, and recommended action for human owner
- Owner routing logic: maps question type to accountable human
- Approval gate UI: any recommended action above a defined stakes threshold requires human approval before execution
- ProofPacket signer: signs completed decisions to immutable audit log

Gate (checkable): 20 live questions from ≥5 distinct named HED employees were answered; each asker scored the answer on R1 (1–10); the 20-row score sheet (question_id, asker name, R1 score) is committed in the phase log; ≥17/20 rows score ≥7. Fewer than 20 rows, or any row without a named asker, = gate not run = BLOCK.

### Phase 4: Calibration + Learning
**Goal:** The system gets better. Confidence bands tighten over time as Brier scores are tracked. Reasoning chains are updated as domain patterns evolve.

Deliverables:
- Brier score tracking per domain agent (forecasting accuracy over time)
- Calibration dashboard: shows confidence drift, accuracy gaps, and recommended chain updates
- Learning loop: approved decisions feed back into the system as calibration data (with human review)
- Anomaly pattern library: recurring anomaly types are documented and fast-pathed

Gate (checkable): the calibration dashboard export covering production days 1–90 is attached to the phase log; per-domain mean calibration error (|confidence_score − realized accuracy|) is listed for all 6 domains; every domain shows < 0.15 and the cross-domain mean is < 0.15. An export covering <90 days, or any missing domain row, = gate not run = BLOCK.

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
