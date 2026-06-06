---
title: RIG App Studio — Missing Proprietary Processes Map
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Product Strategy"
  - "RIG Architecture"
createdAt: Sat Jun 06 2026 12:52:40 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:52:40 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This card lists the proprietary processes still needed beyond the ones already named. It acts as the roadmap for completing RIG App Studio as a world-class governed application factory.


## Already identified by the operator
1. Stronger IQRSQPI idea refinement
2. Proprietary Question process
3. Proprietary Research process
4. Proprietary Spec process
5. Proprietary Plan process
6. Testing + user testing process
7. UX/UI + workflow buildout process
8. Claude Code / Hermes directive

## Missing proprietary processes not yet mentioned

### 1. Architecture Decision Process
Needed for ADRs/RFCs, tradeoffs, constraints, and why one architecture was chosen over another.


### 2. Data Modeling and State Machine Process
Needed to define entities, lifecycle states, transitions, invariants, audit events, and data-loss risks.


### 3. Security / Privacy / Threat Modeling Process
Needed before auth, payments, PII, uploads, APIs, integrations, secrets, or multi-tenant data.


### 4. Release and Change Management Process
Needed for feature flags, environments, approvals, versioning, changelogs, rollback, and promotion.


### 5. Observability and Operations Process
Needed for logs, metrics, traces, alerts, dashboards, SLOs, incident response, and runbooks.


### 6. Documentation and Knowledge Transfer Process
Needed for README, architecture notes, API docs, module docs, onboarding docs, and human handoff.


### 7. Accessibility and Inclusive Design Process
Needed for keyboard support, screen readers, contrast, focus states, cognitive load, and WCAG checks.


### 8. Dependency and Vendor Risk Process
Needed for package selection, license risk, maintenance risk, lock-in, fallback options, and update cadence.


### 9. Performance and Scalability Process
Needed for load tests, p95/p99 budgets, database indexing, caching, queueing, and cost controls.


### 10. Migration and Data Backfill Process
Needed for schema changes, expand-contract, dual-write, backfill, parity checks, and rollback rehearsal.


### 11. Prompt / Agent Evaluation Process
Needed for agent prompts, tool schemas, LLM evals, golden datasets, regression traces, and drift testing.


### 12. Product Analytics and Feedback Loop Process
Needed for events, funnels, activation metrics, usage analytics, user feedback, and roadmap updates.


### 13. Tech Debt and Refactor Process
Needed to prevent endless feature accretion; defines when to refactor, how to measure debt, and how to protect behavior.


### 14. Post-Launch Learning Process
Needed to compare predicted vs actual outcomes, update Brier scores, revise DoneContracts, and promote repeated work into deterministic skills.


## Priority order
```text
P1: Architecture Decision, Security/Privacy, Release/Change, Observability
P2: Data Modeling, Accessibility, Documentation, Product Analytics
P3: Dependency Risk, Performance, Migration, Prompt/Agent Eval, Tech Debt, Post-Launch Learning
```


## Integration rule
Each missing process should become:

```text
Process card → packet schema → Claude/Hermes prompt → EVOLVE gate → ProofPacket evidence
```



