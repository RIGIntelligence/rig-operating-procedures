---
title: RIG App Studio — Proprietary Research Process: Evidence-to-Spec Compiler
tags:
  - "RIG App Studio"
  - "rig/research"
  - "Build Cards"
  - "Knowledge Management"
createdAt: Sat Jun 06 2026 12:52:34 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:52:34 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This card defines the Research process for App Studio. Research is not browsing. Research compiles evidence into build constraints, domain models, UX patterns, engineering risks, and DoneContract clauses.


## Name
**ESC — Evidence-to-Spec Compiler**


## Prime law
Research must change the spec. If research does not modify requirements, risks, workflows, tests, or design constraints, it was not research.


## Research layers

### 1. Domain research
- user workflows
- domain vocabulary
- regulatory or privacy concerns
- common operational failures
- industry-standard reports, forms, states, and actions

### 2. Product pattern research
- comparable apps
- onboarding flows
- dashboard patterns
- empty states
- permission models
- notification patterns
- pricing/packaging if relevant

### 3. Technical research
- framework docs
- API docs
- library limitations
- deployment constraints
- database implications
- authentication patterns
- background jobs and queues

### 4. Risk research
- security risks
- data loss risks
- migration risks
- rollback risks
- vendor dependency risks
- accessibility risks
- operational support burden

### 5. Testing research
- how similar systems fail
- what tests catch those failures
- what fixtures are needed
- what user-testing scenarios must be run

## Research packet schema
```yaml
ResearchPacket:
  sources:
  claims:
  domain_model:
  workflow_findings:
  ux_patterns:
  technical_constraints:
  risks:
  test_implications:
  spec_changes:
  confidence:
  open_questions:
```


## Required transformations
Research must produce:

- new or revised user stories
- domain object list
- state machine draft
- UX/workflow constraints
- technical constraints
- test requirements
- risk register
- DoneContract clauses

## Exit criteria
```text
[ ] every meaningful claim has a source or is marked assumption
[ ] domain model exists
[ ] workflow model exists
[ ] technical constraints captured
[ ] test implications captured
[ ] spec changes listed
[ ] unresolved research risks escalated
```



