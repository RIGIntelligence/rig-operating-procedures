---
title: RIG App Studio — Proprietary Question Process: Grill-Ledger Interrogation Method
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Product Strategy"
  - "Doctrine Enforcement"
createdAt: Sat Jun 06 2026 12:52:33 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:52:33 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This card defines the proprietary Question process used before any App Studio spec or plan is produced. The goal is to force Claude Code and Hermes to expose ambiguity, risk, assumptions, and missing domain knowledge before code exists.


## Name
**GLIM — Grill-Ledger Interrogation Method**


## Prime law
A good question process does not produce questions. It produces **build risk reduction**.


## The GLIM loop
Every app idea must run through at least three layers of questioning:


### Layer 1 — User / business truth
Ask:

- Who exactly is the user?
- What painful workflow exists today?
- What job are they hiring this app to do?
- What must become faster, cheaper, safer, clearer, or more profitable?
- What happens if we do not build it?
- What is explicitly out of scope?

### Layer 2 — System / workflow truth
Ask:

- What are the objects, states, and transitions?
- What are the user roles and permissions?
- What is the happy path?
- What are the failure paths?
- What data is created, updated, deleted, or exported?
- What integrations are needed?
- What must be auditable?

### Layer 3 — Senior engineer / DevOps truth
Ask:

- What can break?
- What is the blast radius?
- What is hard to roll back?
- What secrets or regulated data could be involved?
- What must be tested first?
- What existing contracts could be affected?
- What would make this a B3/B4 instead of B2?

### Layer 4 — Global / domain expert challenge
Ask:

- What would an expert in this domain object to?
- What do similar apps get wrong?
- What prior art should be studied?
- What hidden compliance, accessibility, security, or operational issue exists?
- What second-order effect appears after users adopt this?

## The unanswered-question ledger
Every question is tracked as:

```yaml
question_id:
  question:
  why_it_matters:
  source_needed:
  owner:
  status: open | answered | escalated | invalidated
  answer:
  confidence:
  impact_if_wrong:
```


## Exit criteria
The Question stage passes only when:

```text
[ ] all critical questions answered or escalated
[ ] no unknown user role remains
[ ] no unknown data object remains
[ ] no unknown permission model remains
[ ] no unknown deployment risk remains
[ ] no hidden B3/B4 risk remains
```



