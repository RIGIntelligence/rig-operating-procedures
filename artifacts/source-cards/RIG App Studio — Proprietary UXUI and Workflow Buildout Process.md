---
title: RIG App Studio — Proprietary UX/UI and Workflow Buildout Process
tags:
  - "RIG App Studio"
  - "Design Studio"
  - "Web Design"
  - "Build Cards"
createdAt: Sat Jun 06 2026 12:52:39 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:52:39 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This card defines how RIG App Studio designs UX/UI and workflows before implementation. It prevents coding agents from inventing screens without understanding user work.


## Name
**FLOWFRAME — Workflow-First UX/UI Buildout**


## Prime law
Screens do not come first. **Workflows come first.** UI exists to make state transitions obvious, safe, and fast.


## FLOWFRAME stages

### 1. User workflow map
For each core workflow:

```yaml
workflow:
  actor:
  goal:
  trigger:
  start_state:
  steps:
  decision_points:
  failure_states:
  recovery_paths:
  completion_state:
```


### 2. Object/state model
Define the objects users manipulate and the states they move through.

Example:

```text
Draft → Ready → Approved → Published → Monitored → Archived
```


### 3. Screen inventory
Only after workflow/state mapping:

- dashboard
- list/table views
- detail views
- create/edit forms
- review/approval screens
- settings/admin
- audit/log views
- empty/error/loading states

### 4. Interaction contract
For every action:

```yaml
action:
  user_intent:
  precondition:
  validation:
  side_effect:
  success_feedback:
  failure_feedback:
  undo_or_rollback:
  audit_event:
```


### 5. UX quality gates
- user knows where they are
- user knows what changed
- user knows what happens next
- destructive actions are reversible or confirmed
- empty states teach
- errors explain recovery
- approvals are explicit
- audit trail is visible where trust matters

### 6. UI implementation constraints
- component library chosen before code
- design tokens before custom styling
- accessibility states included
- responsive behavior specified
- no one-off UI unless justified

## Workflow-first prompt for Claude/Hermes
```text
Do not design screens yet. First produce the FLOWFRAME workflow model: actors, objects, states, transitions, failure states, recovery paths, and audit events. Only after the workflow is complete may you derive screens and components. If a screen does not map to a workflow step or state transition, remove it.
```


## Definition of UX-ready
```text
[ ] workflows mapped
[ ] states/transitions explicit
[ ] screen inventory derived from workflow
[ ] interaction contracts complete
[ ] empty/error/loading states specified
[ ] accessibility baseline included
[ ] UI constraints ready for implementation
```



