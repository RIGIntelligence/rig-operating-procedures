---
title: RIG App Studio — Proprietary Plan Process: Chunked Build Plan for Claude Code and Hermes
tags:
  - "RIG App Studio"
  - "topic/claude"
  - "Hermes"
  - "Technology/AI Coding Agents"
  - "Build Cards"
createdAt: Sat Jun 06 2026 12:52:36 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:52:36 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This is the world-class planning process that prevents coding agents from trying to build the whole app at once. It decomposes the approved spec into small, verified management chunks that maximize build success and produce documented, maintainable code.


## Name
**PLANFORGE — Progressive Layered Agentic Node Plan**


## Prime law
A plan is not a task list. A plan is a **risk-reducing execution graph**.


## Required output
A PlanPacket that Claude Code and Hermes must follow exactly:

```yaml
PlanPacket:
  mission_id:
  risk_profile: B1 | B2 | B3 | B4
  build_strategy:
  dependency_graph:
  phases:
  chunks:
  tests_per_chunk:
  docs_per_chunk:
  rollback_points:
  proof_requirements:
  forbidden_shortcuts:
```


## Planning sequence

### 1. Architecture slice
Break the app into layers:

- domain model
- database/schema
- API/services
- UI/workflows
- auth/permissions
- background jobs
- observability
- tests
- docs

### 2. Dependency graph
No chunk may depend on code that has not been built and verified. The plan must show:

```text
foundation → contracts → data → services → UI shell → workflows → tests → docs → release
```


### 3. Management chunks
Each chunk must be small enough for one focused coding-agent pass.

Chunk schema:

```yaml
chunk_id:
  objective:
  files_allowed:
  files_forbidden:
  inputs:
  outputs:
  tests_to_add:
  docs_to_update:
  verification_command:
  rollback_point:
  proof_artifacts:
  done_definition:
```


### 4. Test-first rule
Every implementation chunk must specify tests before code:

- what fails before implementation
- what passes after implementation
- what regression is protected

### 5. Documentation rule
Each chunk must produce or update:

- code comments where complexity exists
- README or module doc
- API contract note
- decision note if architectural

### 6. Anti-big-bang gate
The plan fails if:

- a chunk touches too many layers at once
- a chunk lacks tests
- a chunk lacks rollback
- a chunk cannot be independently verified
- the coding agent must infer product behavior

## World-class planning prompt for Claude/Hermes
```text
You are planning a RIG App Studio build. Do not write code. Convert the approved SpecPacket into a PLANFORGE PlanPacket.

Rules:
1. Break the work into the smallest independently verifiable chunks.
2. Each chunk must have allowed files, forbidden files, tests, docs, rollback point, and proof artifacts.
3. No chunk may span unrelated layers unless explicitly justified.
4. Tests must be planned before implementation.
5. If the spec leaves product behavior ambiguous, stop and reopen the Question ledger.
6. If a chunk has high blast radius, split it or escalate B3/B4.
7. Output only the PlanPacket and a human-readable build sequence.
```


## Definition of plan-ready
```text
[ ] dependency graph complete
[ ] all chunks independently verifiable
[ ] every chunk has tests/docs/proof
[ ] no big-bang chunk remains
[ ] risk profile and EVOLVE pipeline selected
[ ] Hermes can dispatch without agent improvisation
```



