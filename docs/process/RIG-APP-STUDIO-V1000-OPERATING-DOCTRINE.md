# RIG App Studio v1000 Operating Doctrine

This is the executable build doctrine for RIG App Studio. It compresses the
downloaded IQRSQPI, JEPA energy, EVOLVE, Grill-Loop, ProofPacket, UX/workflow,
testing, and process-enforcement documents into one local rule set that can be
checked by a harness.

## Root Law

Every mission advances through this chain:

`Intent -> Question Ledger -> Research -> Spec -> UX Workflow -> Plan -> Test Plan -> EVOLVE Route -> ProofPacket -> DoneContract`

No packet may be skipped. A later packet is not allowed to invent facts that
were not present in an earlier packet. If a packet is missing, the build stops.

## Hard Blocks

- No `IntentPacket.json` -> no mission.
- No `QuestionLedgerPacket.json` with three grill-loop rounds -> no spec.
- No source-backed `ResearchPacket.json` -> no claims.
- No `SpecPacket.json` with acceptance criteria -> no plan.
- No `UXWorkflowPacket.json` -> no Plan/Build path.
- No `PlanPacket.json` -> no EVOLVE execution.
- No `TestPlanPacket.json` -> no proof claim.
- No `EvolveRoutePacket.json` -> no route selection.
- No `ProofPacket.json` with command output and artifact hashes -> no integration.
- No valid `DoneContract.md` -> no done claim.

## Energy Contract

Energy means residual risk or deviation from the mission contract. The JEPA
layer treats every unanswered question, uncited claim, orphan screen, unverifiable
chunk, skipped gate, and unapproved outward action as positive energy.

The mission may advance only when residual energy is below the gate for the
current stage:

- Questions: every open question is answered or explicitly escalated.
- Research: every load-bearing claim has a source and confidence.
- Spec: no forced guesses; all acceptance criteria are observable.
- UX/workflow: every screen traces to a state transition.
- Plan: every chunk is independently verifiable by command.
- Test: every acceptance criterion has at least one check.
- Proof: command output and artifact hashes exist; hash chain verifies.
- Gate-D: outward or irreversible actions require typed approval.

## Triple QR Grill-Loop

The question ledger must run at least three Q/R cycles:

1. First pass: expose missing facts and assumptions.
2. Second pass: challenge the strongest answer.
3. Third pass: close, escalate, or block every remaining open item.

An open question is allowed only if it is explicitly escalated. Silent ambiguity
is a failed gate.

## EVOLVE Route Selection

Use exactly one route per mission:

- `B1`: deterministic repair or small local fix.
- `B2`: additive greenfield module.
- `B3`: brownfield change to existing code or contracts.
- `B4`: migration, refactor, or high-blast structural change.

The selected route must appear in both `PlanPacket.json` and
`EvolveRoutePacket.json`.

## ProofPacket Standard

The ProofPacket is not a report. It is the evidence object. It must include:

- real command outputs or command-output hashes,
- artifact hashes,
- a status,
- a hash-chain entry that self-verifies,
- the mission id it binds to.

Done is computed from evidence. It is never asserted by the agent.

## Gate-D Standard

The following are outward or irreversible actions: deploy, git push, production
migration, external API write, customer communication, payment action,
production data write, destructive delete, and credential movement.

If a mission plans any of those actions, `GateDApproval.json` must exist and must
contain the exact approval phrase bound to the mission id. No `--yes` path exists.

## Local/LAN Rule

RIG work stays local-first. LAN endpoints are preferred for RIG nodes and data
planes when reachable. Tailscale is backup only unless a mission's DoneContract
explicitly approves Tailscale-primary routing.

## Machine Enforcement

This doctrine is enforced by:

- `app_studio/contracts/rig_v1000_rules.json`
- `app_studio/checks/rig_v1000_harness.py`
- `.gsd/workflows/rig-app-studio-v1000.yaml`
- `examples/rig-v1000-mission/`

The smoke command is:

```bash
python3 -m app_studio.checks.rig_v1000_harness examples/rig-v1000-mission
```
