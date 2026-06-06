---
title: RIG App Studio — Process Enforcement Layer Build Card: Make the RIG Way the Only Executable Path
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Claude Code"
  - "Hermes"
  - "Doctrine Enforcement"
  - "DevOps"
createdAt: Sat Jun 06 2026 13:09:44 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 13:09:44 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This is the implementation build card for making RIG App Studio processes impossible to bypass. It turns the proprietary process stack into enforced infrastructure: mission state, process guard, next legal action, agent boot protocol, doctrine linter, approval packets, replay/regression, PromptOps, and process metrics.


## Prime thesis
RIG should not rely on agents remembering the process. RIG should make the process the only executable path.

```text
User asks for app
→ mission created
→ mission state loaded
→ process guard computes next legal action
→ packet engine runs
→ energy gate passes
→ ProofPacket sealed
→ EVOLVE / GEV can proceed
```

If any required packet, gate, approval, or proof is missing, the system blocks action. This is the difference between a doctrine and an operating system.



---


# 0. Install order
Build in this order:

```text
1. Mission State Protocol
2. Process Guard
3. Next Legal Action Engine
4. Agent Boot Protocol
5. Command Permission Matrix
6. File Boundary Enforcement
7. Doctrine Linter
8. Approval Protocol
9. CI / Workflow Gates
10. Replay + Regression Protocol
11. PromptOps Protocol
12. Backup / Doctor / Restore Commands
13. Process Metrics Dashboard
```

Do not build UI first. Do not build app features first. Enforcement comes before convenience.



---


# 1. Mission State Protocol

## Goal
Create the single source of truth for every app build mission.


## File
```text
missions/{mission_id}/mission.yaml
```


## Schema
```yaml
mission_id:
name:
created_at:
created_by:
current_stage:
risk_profile: B1 | B2 | B3 | B4 | hotfix
required_next_packet:
packets_completed:
  - IntentPacket
  - QuestionPacket
open_questions:
energy_scores:
  E_question:
  E_research:
  E_spec:
  E_plan:
  E_ux:
  E_test:
  E_build:
  E_mission:
evolve_profile:
approval_state: none | required | approved | rejected
proofpacket_ids:
blocked_reason:
next_allowed_actions:
blocked_actions:
last_verified_hash:
```


## Commands
```bash
rigapp mission create
rigapp mission status
rigapp mission state
rigapp mission next
```


## Definition of Done
```text
[ ] mission.yaml created for every mission
[ ] every CLI command reads mission.yaml before acting
[ ] state updates are append-only or versioned
[ ] mission status shows current stage + next legal action
```



---


# 2. Process Guard

## Goal
Prevent illegal stage jumps.


## File
```text
cli/rig_app_studio/services/process_guard.py
```


## Rules
```text
If no IntentPacket → cannot run Question/Research/Spec/Plan/Build
If no QuestionPacket → cannot run Research/Spec/Plan/Build
If no ResearchPacket → cannot run Spec/Plan/Build
If no SpecPacket → cannot run UX/Plan/Build
If no UXWorkflowPacket → cannot run Plan/Build
If no PlanPacket → cannot run EVOLVE/Build
If no DoneContract → cannot implement
If no VerificationPacket → cannot mark done
If no ProofPacket → cannot integrate
```


## Function shape
```python
def assert_allowed_action(mission_state, requested_action) -> GuardResult:
    ...
```


## Definition of Done
```text
[ ] illegal actions are blocked
[ ] error explains missing packet/gate
[ ] tests cover all blocked stage jumps
[ ] every command calls Process Guard before action
```



---


# 3. Next Legal Action Engine

## Goal
Agents should not decide what to do next. The system computes it.


## File
```text
cli/rig_app_studio/services/next_action.py
```


## Output
```yaml
next_allowed_actions:
  - action: run_glim
    command: rigapp question run
    reason: QuestionPacket missing
blocked_actions:
  - action: implement_code
    reason: PlanPacket missing
```


## Command
```bash
rigapp next
```


## Definition of Done
```text
[ ] rigapp next prints next legal action
[ ] next action changes after each packet is completed
[ ] blocked actions are visible
[ ] Claude/Hermes prompts require checking rigapp next before acting
```



---


# 4. Agent Boot Protocol

## Goal
Force Claude Code, Hermes, and UltraCode sessions to load process state before doing work.


## Required boot sequence
```text
1. Load AGENTS.md
2. Load App Studio Prime Directive
3. Run rigapp doctor
4. Load mission.yaml
5. Load packet chain summary
6. Load latest ProofPacket
7. Run rigapp next
8. State allowed and blocked actions
9. Proceed only with next legal action
```


## Files
```text
prompts/claude_code/boot_protocol.md
prompts/hermes/boot_protocol.md
AGENTS.md
```


## Boot prompt
```text
Before acting, summarize: mission_id, current_stage, required_next_packet, open_questions, energy scores, next allowed action, blocked actions, and proof status. If you cannot load these, stop.
```


## Definition of Done
```text
[ ] boot prompt exists
[ ] AGENTS.md requires boot protocol
[ ] Claude/Hermes cannot proceed without mission state summary
[ ] context compaction instructions preserve mission state + next action
```



---


# 5. Command Permission Matrix

## Goal
Define allowed and forbidden commands by stage.


## File
```text
policies/command_permissions.yaml
```


## Example
```yaml
stages:
  idea:
    allowed: [rigapp idea new, rigapp mission status]
    forbidden: [edit_source, deploy, migrate_db]
  question:
    allowed: [rigapp question run, rigapp mission status]
    forbidden: [edit_source, deploy, migrate_db]
  plan:
    allowed: [rigapp plan build, rigapp testplan build]
    forbidden: [deploy, migrate_db]
  build:
    allowed: [edit_allowed_files, run_tests, rigapp verify run]
    forbidden: [deploy_without_proof, edit_forbidden_files]
```


## Definition of Done
```text
[ ] permission matrix exists
[ ] Process Guard checks it
[ ] forbidden commands fail closed
[ ] B3/B4 actions require approval packet
```



---


# 6. File Boundary Enforcement

## Goal
Make PLANFORGE file boundaries real.


## Command
```bash
rigapp verify boundaries --mission M123 --chunk C04
```


## Checks
```text
[ ] only files_allowed changed
[ ] files_forbidden untouched
[ ] no secrets committed
[ ] no hidden generated files
[ ] no migration files without B4 approval
[ ] changed files map to a PlanPacket chunk
```


## Definition of Done
```text
[ ] verifier reads PlanPacket chunks
[ ] git diff checked against allowed/forbidden lists
[ ] boundary violations block ProofPacket sealing
```



---


# 7. Doctrine Linter

## Goal
Catch low-quality packets and process violations.


## Command
```bash
rigapp lint doctrine
```


## Lint rules
```text
FAIL if PlanPacket chunk has no rollback_point
FAIL if SpecPacket workflow has no failure state
FAIL if UXWorkflowPacket has orphan screen
FAIL if TestPlanPacket has no regression test
FAIL if DoneContract has unverifiable acceptance criterion
FAIL if ProofPacket missing command output
FAIL if QuestionPacket has unresolved critical question
FAIL if ResearchPacket has unsourced material claim
FAIL if Generator == Verifier
```


## Definition of Done
```text
[ ] doctrine linter implemented
[ ] each lint rule has test fixture
[ ] linter runs before ProofPacket seal
[ ] linter output is stored in proof/test-results
```



---


# 8. Approval Protocol

## Goal
Turn approval into typed packets, not chat.


## Packet
```yaml
ApprovalPacket:
  approval_id:
  mission_id:
  requested_action:
  risk_profile:
  reason_approval_required:
  evidence_refs:
  approver:
  decision: approved | rejected | needs_changes
  timestamp:
  expires_at:
  notes:
```


## Approval-required actions
```text
B3/B4 implementation
external side effect
deployment
schema migration
public API break
secret or credential change
paid API / enrichment
public publishing
production data access
```


## Commands
```bash
rigapp approval request
rigapp approval decide
rigapp approval status
```


## Definition of Done
```text
[ ] ApprovalPacket schema exists
[ ] B3/B4 actions blocked without approval
[ ] approval decision is hash-linked to ProofPacket
[ ] rejected approval prevents action
```



---


# 9. CI / Workflow Gates

## Goal
Make Git/CI enforce RIG packets.


## Gate checks
```text
[ ] mission.yaml exists
[ ] DoneContract exists
[ ] PlanPacket exists
[ ] every changed file maps to PlanPacket chunk
[ ] tests listed in PlanPacket were run
[ ] VerificationPacket exists
[ ] ProofPacket sealed
[ ] hash chain valid
[ ] no generator verified itself
```


## Files
```text
.github/workflows/rig_process_gate.yml
scripts/ci_process_gate.py
```


## Definition of Done
```text
[ ] CI fails when packet chain incomplete
[ ] CI fails when changed file lacks chunk mapping
[ ] CI fails when proof hash chain invalid
```



---


# 10. Replay + Regression Protocol

## Goal
Every failure becomes a future test.


## Failure loop
```text
bad run
→ classify failure
→ create replay fixture
→ add regression test
→ update doctrine or energy weight
→ replay against future agents
```


## Failure classes
```text
missing_packet
stage_jump
boundary_violation
unsourced_claim
bad_spec
big_bang_plan
failed_test
user_confusion
approval_bypass
proof_gap
energy_prediction_drift
```


## Commands
```bash
rigapp replay create
rigapp replay run
rigapp replay list
```


## Definition of Done
```text
[ ] failed run can create replay fixture
[ ] replay tests run in CI
[ ] repeated failure updates lint rule or energy weight
```



---


# 11. PromptOps Protocol

## Goal
Version, test, and roll back prompts like code.


## Structure
```text
prompts/
├── registry.yaml
├── claude_code/
├── hermes/
├── evaluator/
├── verifier/
└── versions/
```


## Prompt metadata
```yaml
prompt_id:
version:
stage:
allowed_tools:
forbidden_behaviors:
eval_cases:
last_known_good:
owner:
```


## Commands
```bash
rigapp prompt validate
rigapp prompt test
rigapp prompt promote
rigapp prompt rollback
```


## Definition of Done
```text
[ ] prompt registry exists
[ ] prompt changes require eval cases
[ ] prompt rollback works
[ ] agent boot protocol loads only registered prompts
```



---


# 12. Backup / Doctor / Restore Commands

## Goal
Protect the local operating system.


## Commands
```bash
rigapp doctor
rigapp backup create
rigapp backup verify
rigapp restore dry-run
```


## Doctor checks
```text
[ ] Python env active
[ ] dependencies installed
[ ] doctrine files present
[ ] packet schemas valid
[ ] proof hash chain valid
[ ] git state known
[ ] prompts present
[ ] tests runnable
[ ] mission state readable
```


## Definition of Done
```text
[ ] doctor blocks unhealthy sessions
[ ] backup captures missions/proof/packets/prompts/doctrine
[ ] restore dry-run validates backup
```



---


# 13. Process Metrics Dashboard

## Goal
Measure whether the RIG process is actually being followed.


## Metrics
```text
% missions with full packet chain
% builds with PlanPacket before code
% chunks independently verified
% ProofPackets sealed
% B3/B4 approvals captured
% failed runs converted to replay tests
% prompt changes tested before promotion
% energy prediction drift
```


## MVP output
```text
cockpit/process_metrics.md
cockpit/process_metrics.json
```


## Definition of Done
```text
[ ] metrics generated from mission/proof data
[ ] dashboard shows process adherence
[ ] drift metrics visible
[ ] top process violations listed
```



---


# Claude Code + UltraCode implementation prompt
Paste into Claude Code:

```text
You are implementing the RIG App Studio Process Enforcement Layer. Your job is to make the RIG process the only executable path.

Build in this order:
1 Mission State Protocol
2 Process Guard
3 Next Legal Action Engine
4 Agent Boot Protocol
5 Command Permission Matrix
6 File Boundary Enforcement
7 Doctrine Linter
8 Approval Protocol
9 CI / Workflow Gates
10 Replay + Regression Protocol
11 PromptOps Protocol
12 Backup / Doctor / Restore Commands
13 Process Metrics Dashboard

Rules:
- Do not build product features.
- Do not build UI before enforcement.
- Every command must read mission.yaml and call Process Guard.
- No raw dicts; all process outputs are typed packets.
- If an action is not allowed, fail closed with the missing requirement.
- If Generator == Verifier, fail.
- If changed files do not map to PlanPacket chunks, fail.
- If B3/B4 lacks ApprovalPacket, fail.
- If ProofPacket hash chain is invalid, fail.

At the start of each phase, write PHASE_PLAN.md.
At the end of each phase, run tests and write PHASE_PROOF.md.
Only proceed when the phase Definition of Done is satisfied.
```



---


# Master Definition of Done
```text
[ ] every mission has mission.yaml
[ ] every command is guarded
[ ] rigapp next computes allowed action
[ ] agents boot from mission state
[ ] command permissions enforced
[ ] file boundaries enforced
[ ] doctrine linter blocks bad packets
[ ] approvals are typed packets
[ ] CI validates packet/proof chain
[ ] failures become replay tests
[ ] prompts are versioned/tested
[ ] doctor/backup/restore work
[ ] process metrics dashboard exists
```

When this card is implemented, RIG App Studio stops being a set of process cards and becomes an enforced local operating system.



