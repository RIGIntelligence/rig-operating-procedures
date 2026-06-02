# RETROFIT_AUDIT — D3-RIG-APP-STUDIO-V1

## Phase 0 — Inventory

### Studio Identity
| Field | Value |
|-------|-------|
| studio | app |
| lane | D3-RIG-APP-STUDIO-V1 |
| git_path | services/studios/app/ |
| smoke_test | services/studios/app/smoke.py |

---

## Inventory Questions

### Workflows
- [ ] None found — pipeline is direct Python calls
- [ ] No Archon workflow for app generation
- [ ] No approval gate between generation and review

### Scripts
| Script | Purpose | External Side Effects |
|--------|---------|----------------------|
| `studio.py` | Main pipeline orchestrator | File system writes |
| `paperclip_route.py` | FastAPI route registration | HTTP server |
| `smoke.py` | Smoke test only | File system, proof_system |

### Agents
| Agent | Role | Direct Tool Access |
|-------|------|-------------------|
| `spec_parser.py` | Parse natural language specs | None |
| `scaffold_generator.py` | Generate project skeleton | File system |
| `component_emitter.py` | Emit React components | File system |
| `route_builder.py` | Emit routing code | File system |
| `deploy_advisor.py` | Generate deploy docs | File system |
| `readme_writer.py` | Generate README | File system |

### Tools Called Directly
- [ ] `file.write` (all agents)
- [ ] `subprocess.run` (npm/vite in studio.py)
- [ ] No tool allowlist — agents assume they can write anywhere

### Artifacts Produced
- [ ] React app scaffold (src/, package.json, vite.config.ts)
- [ ] Components, pages, routing
- [ ] deploy.md, README.md

### Gates
| Gate | Status |
|------|--------|
| Essence check | Implemented in studio.py |
| Test suite check | Described in smoke.py |
| Paperclip health | Implemented in smoke.py |

### Described But Not Enforced
- [ ] No approval gate between generate and review
- [ ] No run envelope tracking across agents
- [ ] No ProofPacket for studio runs (smoke.py has basic proof but not per-run)

### Tests
- [ ] `smoke.py` — end-to-end smoke (passes)
- [ ] No regression tests for workflow bypass
- [ ] No tests for missing ProofPacket

### Approvals
- [ ] None implemented — "review" is manual

### External Systems
- [ ] File system only
- [ ] Optional: Paperclip HTTP server on localhost:8797

### Has Shipped Before Without Proof
- [ ] Yes — prior app generation runs had no run envelope or ProofPacket

### Raw Tool Calls Bypass Workflows
- [ ] Yes — agents write files directly without workflow gate

### Memory Namespaces
- [ ] None found

### External APIs
- [ ] None (file system only)

---

## Output Schema

```yaml
inventory:
  studio: app
  lane: D3-RIG-APP-STUDIO-V1
  workflows: []
  scripts:
    - studio.py
    - paperclip_route.py
    - smoke.py
  agents:
    - spec_parser.py
    - scaffold_generator.py
    - component_emitter.py
    - route_builder.py
    - deploy_advisor.py
    - readme_writer.py
  tools:
    - file.write
    - subprocess.run (npm/vite)
  external_side_effects:
    - file_system_write
    - optional_http_server
  artifacts:
    - react_app_scaffold
    - components
    - pages
    - routing
    - deploy_md
    - readme_md
  gates:
    - essence_check
    - test_suite_check
    - paperclip_health
  tests:
    - smoke.py (end-to-end)
  approvals: []
  known_failures:
    - no_approval_gate_before_review
    - no_run_envelope_tracking
    - no_per_run_proofpacket
    - agents_write_files_without_workflow_gate
  retrofit_risk: medium
```

---

## Phase 12 Smoke Test Definition

```yaml
smoke_spec: "A minimalist task tracker app with login, dashboard with table of tasks, and a form modal for adding new tasks. Dark theme."
smoke_constraints:
  - Generate draft package only
  - No production deploy
  - Must include: spec, scaffold, components, pages, routing, deploy.md, README.md, ProofPacket
  - Approval packet required before any publish action
```

---

## Retrofit Checklist

- [ ] Phase 0 — Inventory (this file) ✓
- [ ] Phase 1 — Freeze
- [ ] Phase 2 — Add RunEnvelope
- [ ] Phase 3 — Add DoneContract
- [ ] Phase 4 — Add Tool Allowlist
- [ ] Phase 5 — Add Archon Workflow
- [ ] Phase 6 — Add GEV Loop
- [ ] Phase 7 — Add ProofPackets
- [ ] Phase 8 — Add Regression Tests
- [ ] Phase 9 — Add Cockpit Visibility
- [ ] Phase 10 — Add Incident-to-Regression
- [ ] Phase 11 — Run Studio Smoke Test
- [ ] Phase 12 — Promote to Active