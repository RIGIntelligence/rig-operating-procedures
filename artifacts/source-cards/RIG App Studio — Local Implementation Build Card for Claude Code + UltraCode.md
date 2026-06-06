---
title: RIG App Studio — Local Implementation Build Card for Claude Code + UltraCode
tags:
  - "RIG App Studio"
  - "Build Cards"
  - "Claude Code"
  - "Hermes"
  - "DevOps"
  - "UltraCode"
createdAt: Sat Jun 06 2026 13:03:09 GMT-0600 (Mountain Daylight Time)
updatedAt: Sat Jun 06 2026 13:03:09 GMT-0600 (Mountain Daylight Time)
---


**Purpose:** This is the master local build card for putting the complete RIG App Studio process stack on the operator’s computer using Claude Code, UltraCode, and workflow automation. It specifies **what to build, in what order**, so the system becomes usable instead of remaining doctrine.


## Prime directive
Claude Code and UltraCode must not start by building random app features. They must first install the **RIG App Studio operating layer**:

```text
Doctrine → Packets → CLI → Workflow Runner → ProofPackets → Process Stack → EVOLVE Router → Testing → Cockpit → First App Mission
```

The goal is to make the computer enforce how RIG builds:

```text
IQRSQPI v3
→ GLIM
→ ESC
→ SPECTRA
→ PLANFORGE
→ FLOWFRAME
→ VERIFY-UX
→ EVOLVE
→ GEV
→ ProofPacket
→ LearningPacket
```


## Target local repository
Create or use:

```text
~/rig-app-studio/
```

Recommended structure:

```text
rig-app-studio/
├── AGENTS.md
├── README.md
├── Makefile
├── pyproject.toml
├── package.json
├── .env.example
├── .gitignore
│
├── doctrine/
│   ├── rig-operating-procedures.md
│   ├── app-studio-prime-directive.md
│   ├── iqrsqpi-v3.md
│   ├── glim-question-process.md
│   ├── esc-research-process.md
│   ├── spectra-spec-process.md
│   ├── planforge-plan-process.md
│   ├── flowframe-ux-process.md
│   ├── verify-ux-testing-process.md
│   ├── evolve-build-loop.md
│   └── jepa-energy-layer.md
│
├── contracts/
│   └── v1/
│       ├── base_packet.py
│       ├── intent_packet.py
│       ├── question_packet.py
│       ├── research_packet.py
│       ├── spec_packet.py
│       ├── ux_workflow_packet.py
│       ├── plan_packet.py
│       ├── test_plan_packet.py
│       ├── done_contract.py
│       ├── evolve_run_packet.py
│       ├── gev_evaluation_packet.py
│       ├── verification_packet.py
│       ├── proof_packet.py
│       ├── integration_packet.py
│       └── learning_packet.py
│
├── cli/
│   └── rig_app_studio/
│       ├── main.py
│       ├── commands/
│       │   ├── init.py
│       │   ├── idea.py
│       │   ├── question.py
│       │   ├── research.py
│       │   ├── spec.py
│       │   ├── ux.py
│       │   ├── plan.py
│       │   ├── testplan.py
│       │   ├── evolve.py
│       │   ├── verify.py
│       │   ├── proof.py
│       │   └── run.py
│       └── services/
│           ├── packet_store.py
│           ├── proof_store.py
│           ├── energy.py
│           ├── router.py
│           └── workflow_runner.py
│
├── workflows/
│   ├── app_build.yaml
│   ├── greenfield_b2.yaml
│   ├── brownfield_b3.yaml
│   ├── hotfix.yaml
│   └── migration_b4.yaml
│
├── prompts/
│   ├── claude_code/
│   │   ├── prime_directive.md
│   │   ├── planforge_prompt.md
│   │   ├── flowframe_prompt.md
│   │   └── evolve_prompt.md
│   └── hermes/
│       ├── conductor_prompt.md
│       ├── routing_prompt.md
│       └── proof_prompt.md
│
├── missions/
│   └── .gitkeep
│
├── proof/
│   ├── packets/
│   ├── hashes/
│   ├── test-results/
│   ├── screenshots/
│   └── traces/
│
├── tests/
│   ├── unit/
│   ├── contract/
│   ├── workflow/
│   ├── replay/
│   └── e2e/
│
├── scripts/
│   ├── verify_all.sh
│   ├── run_contract_tests.sh
│   ├── run_workflow_tests.sh
│   ├── seal_proof_packet.py
│   ├── hash_chain_check.py
│   └── bootstrap_mission.py
│
└── cockpit/
    └── README.md
```



---


# Phase 0 — Preflight and repo creation

## Goal
Create the local repo, install base tooling, and make the environment reproducible.


## Claude Code / UltraCode task
```text
Create ~/rig-app-studio as a governed local repository. Initialize git. Add Python packaging, Node package file if needed, Makefile, README, .env.example, and AGENTS.md. Do not build product features yet.
```


## Commands
```bash
mkdir -p ~/rig-app-studio
cd ~/rig-app-studio
git init
python3 -m venv .venv
source .venv/bin/activate
pip install pydantic typer rich pytest pytest-cov pyyaml
```


## Done
```text
[ ] repo exists
[ ] git initialized
[ ] virtualenv works
[ ] README explains local App Studio purpose
[ ] AGENTS.md contains the prime directive
```



---


# Phase 1 — Install doctrine files

## Goal
Put the process stack into local markdown files so Claude Code and Hermes can load them as working doctrine.


## Build order
1. `rig-operating-procedures.md`
2. `app-studio-prime-directive.md`
3. `iqrsqpi-v3.md`
4. `glim-question-process.md`
5. `esc-research-process.md`
6. `spectra-spec-process.md`
7. `planforge-plan-process.md`
8. `flowframe-ux-process.md`
9. `verify-ux-testing-process.md`
10. `evolve-build-loop.md`
11. `jepa-energy-layer.md`

## Claude Code / UltraCode task
```text
Create doctrine markdown files from the RIG App Studio build cards. Each file must include: purpose, prime law, required packets, gates, exit criteria, and how it affects the next stage. Add an index in doctrine/README.md.
```


## Done
```text
[ ] all doctrine files exist
[ ] each doctrine has exit criteria
[ ] doctrine/README.md links them in process order
[ ] AGENTS.md instructs agents to load doctrine before coding
```



---


# Phase 2 — Build packet contracts first

## Goal
Make the process enforceable through typed packet schemas.


## Rule
No CLI command may return raw dictionaries. Every process returns a Pydantic packet.


## Build order
1. `BasePacket`
2. `SourceRef`, `Claim`, `Risk`, `GateStatus`
3. `IntentPacket`
4. `QuestionPacket`
5. `ResearchPacket`
6. `SpecPacket`
7. `UXWorkflowPacket`
8. `PlanPacket`
9. `TestPlanPacket`
10. `DoneContract`
11. `EvolveRunPacket`
12. `GEVEvaluationPacket`
13. `VerificationPacket`
14. `ProofPacket`
15. `IntegrationPacket`
16. `LearningPacket`

## Base packet fields
```python
class BasePacket(BaseModel):
    packet_id: str
    mission_id: str
    packet_type: str
    created_at: datetime
    created_by: str
    inputs: dict[str, Any]
    outputs: dict[str, Any]
    assumptions: list[str]
    risks: list[str]
    open_questions: list[str]
    sources: list[SourceRef]
    claims: list[Claim]
    confidence: float
    gate_status: Literal["PASS", "FAIL", "ESCALATE", "APPROVAL_REQUIRED"]
    next_packet: str | None
    proof_refs: list[str]
    audit_hash: str
```


## Claude Code / UltraCode task
```text
Implement all packet schemas under contracts/v1. Add schema tests for valid and invalid packets. Add hash generation helpers but do not yet build the full CLI.
```


## Done
```text
[ ] all packet classes compile
[ ] invalid packets fail validation
[ ] pytest tests/contract passes
[ ] packet hash helper exists
```



---


# Phase 3 — Build ProofPacket and hash-chain storage

## Goal
Create append-only local proof infrastructure before building workflows.


## Local storage
Use filesystem first:

```text
proof/packets/{mission_id}/{packet_id}.json
proof/hashes/hash_chain.jsonl
```

Later upgrade to SQLite/Postgres append-only.


## Hard rules
- No packet can be modified after sealing.
- New version = new packet.
- Hash chain must verify from genesis to latest.

## Claude Code / UltraCode task
```text
Implement proof_store.py with seal_packet(), load_packet(), verify_hash_chain(), and write_proofpacket(). Add tests proving tampering breaks verification.
```


## Done
```text
[ ] packets can be sealed
[ ] hash chain verifies
[ ] tamper test fails correctly
[ ] ProofPacket schema includes signer, timestamp, source refs, gate results, artifact hashes
```



---


# Phase 4 — Build the CLI skeleton

## Goal
Make the system usable from the terminal.


## Required commands
```bash
rigapp init
rigapp idea new
rigapp question run
rigapp research run
rigapp spec build
rigapp ux build
rigapp plan build
rigapp testplan build
rigapp donecontract build
rigapp evolve route
rigapp verify run
rigapp proof seal
rigapp mission status
rigapp run full
```


## Claude Code / UltraCode task
```text
Build a Typer CLI with the required commands. Commands may initially create stub packets, but every command must read the prior packet, validate it, create the next packet, and seal it when appropriate.
```


## Done
```text
[ ] rigapp --help works
[ ] each command exists
[ ] commands create typed packets
[ ] mission status shows packet chain
```



---


# Phase 5 — Implement the process engines

## Goal
Turn the proprietary processes into executable local logic.


## Engines to implement
```text
GLIMEngine      → QuestionPacket
ESCEngine       → ResearchPacket
SPECTRAEngine   → SpecPacket
FLOWFRAMEEngine → UXWorkflowPacket
PLANFORGEEngine → PlanPacket
VERIFYUXEngine  → TestPlanPacket
```


## Minimum viable implementation
Each engine should:

1. Load the prior packet.
2. Apply deterministic checks.
3. Generate a structured packet template.
4. Identify open questions.
5. Compute residual energy.
6. Return PASS / ESCALATE.

## Claude Code / UltraCode task
```text
Implement deterministic MVP versions of GLIM, ESC, SPECTRA, FLOWFRAME, PLANFORGE, and VERIFY-UX. Do not call LLMs yet. Use templates and validators first.
```


## Done
```text
[ ] each engine emits correct packet type
[ ] each engine computes residual energy
[ ] missing required fields cause ESCALATE
[ ] tests cover happy and failure paths
```



---


# Phase 6 — Implement JEPA energy layer

## Goal
Create one scoring layer that all process engines use.


## File
```text
cli/rig_app_studio/services/energy.py
```


## Required functions
```python
def e_question(packet) -> float: ...
def e_research(packet) -> float: ...
def e_spec(packet) -> float: ...
def e_plan(packet) -> float: ...
def e_ux(packet) -> float: ...
def e_test(packet) -> float: ...
def e_build(packet) -> float: ...
def e_mission(packets: list[BasePacket]) -> float: ...
def classify_build_profile(e_build: float, signals: dict) -> Literal["B1", "B2", "B3", "B4"]: ...
```


## PredictionPacket
Add:

```python
class PredictionPacket(BasePacket):
    stage: str
    candidate_action: str
    predicted_energy_after: float
    predicted_blast_radius: float
    predicted_failure_modes: list[str]
    chosen: bool
```


## Claude Code / UltraCode task
```text
Implement the energy scoring layer and PredictionPacket. Start with deterministic heuristics. Every process engine must call the energy layer and store the score in its output.
```


## Done
```text
[ ] all E_* functions tested
[ ] mission energy computed
[ ] build profile B1/B2/B3/B4 classified
[ ] PredictionPacket exists
```



---


# Phase 7 — Build PLANFORGE fully

## Goal
Prevent coding agents from building too much at once.


## PlanPacket must include
```yaml
mission_id:
risk_profile:
build_strategy:
dependency_graph:
phases:
chunks:
  - chunk_id:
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
forbidden_shortcuts:
```


## Anti-big-bang gate
A chunk fails if:

- it spans unrelated layers
- it touches too many files
- it lacks tests
- it lacks rollback
- it cannot be independently verified
- it requires the coding agent to infer product behavior

## Claude Code / UltraCode task
```text
Implement PLANFORGE so it converts SpecPacket + UXWorkflowPacket + TestPlanPacket into small independently verifiable chunks. Add E_plan = max(E_chunk). If any chunk is above threshold, split it automatically or mark ESCALATE.
```


## Done
```text
[ ] PlanPacket has chunks
[ ] every chunk has test/doc/rollback/proof fields
[ ] E_plan uses max chunk risk
[ ] unsafe chunks split or escalated
```



---


# Phase 8 — Build EVOLVE router and pipeline selection

## Goal
Route each mission into the right build pipeline.


## Pipelines
```text
B1 trivial
B2 greenfield feature
B3 brownfield change
B4 migration/refactor/high-blast
hotfix
```


## Workflow YAML files
```text
workflows/greenfield_b2.yaml
workflows/brownfield_b3.yaml
workflows/hotfix.yaml
workflows/migration_b4.yaml
```


## Claude Code / UltraCode task
```text
Implement router.py to classify the mission from E_build, packet signals, and risk flags. Generate a selected workflow file reference. Add tests for B1/B2/B3/B4 classification.
```


## Done
```text
[ ] EVOLVE route command works
[ ] B2/B3/B4 tests pass
[ ] high-blast signals force B4
[ ] hotfix can be manually selected with incident flag
```



---


# Phase 9 — Implement workflow runner

## Goal
Run the process chain locally in order.


## MVP runner behavior
The runner should:

1. Load mission state.
2. Determine next required packet.
3. Run the correct engine.
4. Validate packet.
5. Seal proof if required.
6. Stop on FAIL / ESCALATE / APPROVAL_REQUIRED.

## Claude Code / UltraCode task
```text
Implement workflow_runner.py and rigapp run full. It should run from idea to PlanPacket and stop before coding unless explicitly approved.
```


## Done
```text
[ ] rigapp run full works on sample idea
[ ] runner stops on missing packet
[ ] runner stops on escalation
[ ] packet chain visible in mission status
```



---


# Phase 10 — Add Claude Code and Hermes prompts

## Goal
Make Claude Code and Hermes obey the process.


## Files
```text
prompts/claude_code/prime_directive.md
prompts/claude_code/planforge_prompt.md
prompts/claude_code/evolve_prompt.md
prompts/hermes/conductor_prompt.md
prompts/hermes/routing_prompt.md
```


## Required prompt rule
```text
Do not code until PlanPacket exists and is approved.
If missing information appears, reopen QuestionPacket.
If any chunk exceeds energy threshold, split or escalate.
```


## Claude Code / UltraCode task
```text
Write the prompts and update AGENTS.md so Claude Code sessions load them before implementation. Include the energy-native operating prompt.
```


## Done
```text
[ ] AGENTS.md references doctrine and prompts
[ ] Claude Code prime directive exists
[ ] Hermes conductor prompt exists
[ ] prompts enforce no-code-before-plan
```



---


# Phase 11 — Add testing system

## Goal
Test the process itself before building apps.


## Test suites
```text
tests/contract/       # packet schemas
tests/unit/           # engines and energy functions
tests/workflow/       # process order
tests/replay/         # bad mission traces
tests/e2e/            # CLI full run
```


## Commands
```bash
make test
make test-contracts
make test-workflow
make verify
```


## Claude Code / UltraCode task
```text
Add test suites for packet validation, energy scoring, process order, proof hash chain, and a full idea→plan run. Add Makefile targets.
```


## Done
```text
[ ] make test passes
[ ] make verify passes
[ ] bad packet tests fail correctly
[ ] full CLI run test passes
```



---


# Phase 12 — Build lightweight cockpit

## Goal
Create a local dashboard or textual cockpit showing mission state.


## MVP cockpit options
Start with static HTML or markdown status, then upgrade later.


## Required views
- active missions
- packet chain per mission
- energy scores
- current gate status
- proof hash chain status
- selected EVOLVE profile
- open questions
- next required action

## Claude Code / UltraCode task
```text
Build a lightweight cockpit generator that renders mission status to cockpit/index.html or cockpit/status.md. Do not build a full web app yet unless all prior phases are green.
```


## Done
```text
[ ] cockpit status generated
[ ] shows packet chain
[ ] shows energy scores
[ ] shows next required action
```



---


# Phase 13 — First real app mission

## Goal
Run the full local process on one small app idea.


## Recommended first mission
A tiny internal app, not a customer-facing product:

```text
RIG Mission Tracker — local app to create missions, view packet chains, and open ProofPacket folders.
```


## Required process
```bash
rigapp idea new
rigapp run full
rigapp mission status
rigapp evolve route
```

Do not write product code until:

```text
IntentPacket → QuestionPacket → ResearchPacket → SpecPacket → UXWorkflowPacket
→ PlanPacket → TestPlanPacket → DoneContract
```

exist and pass gates.


## Done
```text
[ ] first mission packet chain complete
[ ] EVOLVE route selected
[ ] PlanPacket chunked
[ ] ProofPacket sealed
[ ] Claude Code can start chunk 1 only
```



---


# Claude Code / UltraCode execution prompt
Paste this into Claude Code with UltraCode:

```text
You are implementing RIG App Studio locally. Your job is not to build an app yet. Your job is to build the governed App Studio operating layer that enforces how RIG builds apps.

Repository target: ~/rig-app-studio

Follow the phases in this build card exactly:
0 Preflight
1 Doctrine files
2 Packet contracts
3 ProofPacket hash-chain storage
4 CLI skeleton
5 Process engines
6 JEPA energy layer
7 PLANFORGE
8 EVOLVE router
9 Workflow runner
10 Claude/Hermes prompts
11 Testing system
12 Lightweight cockpit
13 First real app mission

Rules:
- Do not skip phases.
- Do not build product features before the process stack works.
- Do not return raw dicts; use Pydantic packets.
- Do not claim done without tests and proof.
- Every command must either create a packet, validate a packet, seal proof, or show mission state.
- If ambiguity appears, create an open question instead of guessing.
- If a chunk is too large, split it.
- If B3/B4 risk appears, escalate.
- Keep commits small and reversible.

At the start of each phase, write PHASE_PLAN.md.
At the end of each phase, run tests and write PHASE_PROOF.md.
Only proceed when the phase Definition of Done is satisfied.
```



---


# Master Definition of Done
```text
[ ] local repo created and versioned
[ ] doctrine files installed
[ ] packet contracts implemented and tested
[ ] ProofPacket hash chain working
[ ] CLI commands working
[ ] proprietary process engines working
[ ] JEPA energy layer working
[ ] PLANFORGE chunks builds safely
[ ] EVOLVE router selects B1/B2/B3/B4
[ ] workflow runner executes idea→plan
[ ] Claude/Hermes prompts installed
[ ] tests and verify commands pass
[ ] cockpit status generated
[ ] first app mission reaches approved PlanPacket
```

Only after this system exists should Claude Code start building actual application code.



