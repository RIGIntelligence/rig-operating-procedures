---
title: RIG App Studio — Proprietary Testing and User Testing Process
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Software Development"
  - "DevOps"
createdAt: Sat Jun 06 2026 12:52:37 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:52:37 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This card defines the testing and user-testing process for RIG-built applications. It creates layered proof that the app works technically, behaviorally, and experientially.


## Name
**VERIFY-UX — Verification, Evaluation, Regression, Interaction, Feedback, Yield + User Experience Testing**


## Prime law
If it is not tested at the level it can fail, it is not tested.


## Testing layers

### Layer 1 — Static and contract tests
- type checks
- lint
- schema validation
- API contract tests
- prompt/tool schema tests
- forbidden file/secret scans

### Layer 2 — Unit tests
- pure functions
- domain rules
- validators
- reducers
- routing logic

### Layer 3 — Integration tests
- database
- API routes
- auth/session
- queues/jobs
- external API mocks

### Layer 4 — Workflow tests
- full user path
- failure path
- permission denial
- retry/recovery
- audit trail

### Layer 5 — E2E tests
- Playwright flows
- browser states
- mobile viewport
- keyboard navigation
- accessibility baseline

### Layer 6 — Regression tests
- historical failures
- bug reproduction tests
- bad trace replay
- hotfix permanent tests

### Layer 7 — User testing
User testing is not “ask if they like it.” It tests whether the workflow produces the intended outcome.

User-test script:

```yaml
scenario:
  user_role:
  task_to_complete:
  success_condition:
  time_limit:
  confusion_points:
  errors_observed:
  language_used_by_user:
  missing_expectations:
  improvement_actions:
```


## User testing tiers
- **Internal dogfood** — builder tries real task.
- **Proxy user test** — someone familiar with domain but not build.
- **Target user test** — real representative user.
- **Adversarial user test** — intentionally confused, wrong data, edge cases.
- **Accessibility user test** — keyboard, screen reader, low vision, cognitive load.

## Test ProofPacket requirements
- command output
- screenshots/video for UX flows
- failed tests and fixes
- user-test notes
- changed requirements
- remaining risks

## Definition of tested
```text
[ ] static/contract/unit/integration/workflow/e2e/regression complete
[ ] user testing run at correct tier
[ ] observed confusion converted to tickets or spec changes
[ ] accessibility baseline passed
[ ] ProofPacket sealed
```



