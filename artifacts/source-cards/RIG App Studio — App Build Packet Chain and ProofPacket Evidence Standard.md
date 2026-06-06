---
title: RIG App Studio — App Build Packet Chain and ProofPacket Evidence Standard
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Doctrine Enforcement"
  - "RIG Architecture"
createdAt: Sat Jun 06 2026 12:52:42 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 12:52:42 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This card defines the packet chain that connects all proprietary App Studio processes into one auditable system.


## Prime law
Every process must emit a packet. Every packet must feed either a later packet, an EVOLVE gate, or a ProofPacket. No invisible reasoning.


## Packet chain
```text
IdeaCapture
→ IntentPacket
→ QuestionPacket
→ ResearchPacket
→ SpecPacket
→ UXWorkflowPacket
→ PlanPacket
→ TestPlanPacket
→ DoneContract
→ EVOLVE RunPacket
→ GEV EvaluationPacket
→ VerificationPacket
→ ProofPacket
→ IntegrationPacket
→ LearningPacket
```


## Packet requirements
Every packet contains:

```yaml
packet_id:
mission_id:
created_by:
created_at:
inputs:
outputs:
assumptions:
risks:
open_questions:
sources:
confidence:
gate_status:
next_packet:
proof_refs:
audit_hash:
```


## Evidence standards by packet

### IntentPacket
Evidence: user wound, JTBD, success definition, non-goals.


### QuestionPacket
Evidence: question ledger with answered/escalated status.


### ResearchPacket
Evidence: sources, claims, constraints, spec changes.


### SpecPacket
Evidence: domain model, workflow model, system contract, test implications.


### UXWorkflowPacket
Evidence: user workflow maps, states, screens, interaction contracts.


### PlanPacket
Evidence: dependency graph, chunks, tests, docs, rollback points.


### TestPlanPacket
Evidence: layered test strategy and user testing scripts.


### DoneContract
Evidence: acceptance criteria, verification commands, required artifacts.


### VerificationPacket
Evidence: command outputs, screenshots, traces, test reports.


### ProofPacket
Evidence: sealed final packet with hashes, signer, timestamps, source links.


## Claude/Hermes instruction
Agents must never say “done” unless the correct packet exists and is linked into the chain. If a packet is missing, the next action is to produce the missing packet — not to code around it.


## Definition of packet-chain complete
```text
[ ] every process emitted a packet
[ ] all packet hashes linked
[ ] all claims have sources or assumption flags
[ ] all tests mapped to DoneContract
[ ] ProofPacket sealed
[ ] LearningPacket created post-run
```



