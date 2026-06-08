# RIG Persona OS — persona-layer HANDOFF (2026-06-07 overnight)

**Date:** 2026-06-07 (overnight autonomous run) · **Branch:** `feat/rig-operating-procedures` · **Status:** PARTIAL — persona substrate spine + loop COMPLETE, verified, committed, pushed.
**Lane:** `app_studio/persona/` only. A **parallel/autonomous agent owns** `app_studio/{gates,evolve,process,deviate,checks,contracts}` (Phase 7–9 enforcement/ops surface) on the SAME branch — do not edit its files; verify the tree, not reports (reports drift under concurrency).

## What the persona layer IS (the moat)
A persona is a **sealed signed harness** on the rig-app-studio governance kernel, never a prompt.
Full loop, all governed by ProofPacket:
`ingest → store(grounded) → spawn(sealed) → governed_recall(scoped+grounded) → deliver(gated+ProofPacket)`

## Shipped + verified (70/70 persona tests, regression 36/36 hold, all pushed to github `rop`)
| file | what |
|------|------|
| `schema.py` | PERSONA.yaml harness contract; content-sealed sha256, tamper-evident; `load_harness` only door |
| `registry.py` | signed `persona_registry.yaml`, source precedence, `resolve` fails fast |
| `loader.py` | `spawn()` law: unknown→PersonaNotFound, no/broken harness→HarnessInvalid, tool∉allowlist/borrowed→AuthorityOverreach; ProofPacket per spawn |
| `evidence.py` | EvidenceGraph (L3/L6): source-per-claim, 10-field write gate, namespace firewall (`read_scoped`), provenance path |
| `procedural.py` | **L4 procedural memory** — modeled-on authority's ordered methods from `procedural.yaml` (methodology archetypes, not impersonations) |
| `recall.py` | `governed_recall` — query-type routing + scope firewall + grounded |
| `ingest.py` | provenance-clean ingestion membrane (one-way copy → chunk+hash → store) |
| `delivery.py` | output gate: no delivery without grounded claims + passed gates + sealed ProofPacket |
| `engage.py` | one governed call: recall→method→deliver→sealed ProofPacket (swarm/Hermes entry) |
| `memory.py` | unified 6-layer MemoryStack per persona (L1 working, L2 episodic, L5 org + L3/L4/L6) |
| `__main__.py` | CLI: `python -m app_studio.persona` list/show/spawn |
| `phi_gate.py` | PHI-leak hard-fail scan (HIPAA Safe-Harbor identifiers), fails closed → blocks delivery |
| `experts/coder-generator/` | Layer-C build-team persona (+ procedural.yaml) |
| `experts/healthcare-systems-operator/` | Layer-A HIPAA exemplar (+ procedural.yaml) |
| `experts/chief-of-staff/`, `experts/ghostwriter-voice-twin/` | Layer-B Mike's Enhancement Team (brand-layer-bound, no outward tools) |

**The full governed loop works end-to-end** (`test_persona_e2e`): ingest → store(grounded) → spawn(sealed)
→ governed_recall(scope-firewalled,grounded) → PHI gate → deliver(sealed ProofPacket); both refusal
paths (cross-scope leak, PHI breach) verified RED.

Concurrency note: a parallel agent on the same branch sweeps my files into its commits (e.g. `ffa12b5`
"Phase 11"); my persona work is all on github regardless. Verify the tree, not commit authorship.

## Tests (all non-vacuous — each failure mode goes RED)
`tests/test_persona_{spine,evidence,recall,ingest,multi,delivery,phi,e2e,workforce,procedural}.py` — 70 total. Run:
`python3 -m unittest discover -s tests -p "test_persona_*.py"`

## NEXT SLICES (persona lane, in priority order)
1. **PHI-leak scan gate** — healthcare's declared hard-fail gate as real enforcement (synthetic-breach test). Strong, in-lane.
2. **More Layer-C personas** (test-author, reviewer) + **Layer-B** (Mike's enhancement team) from the spec corpus (`~/Downloads/Recall_export_2026-06-07T15-33-16/`).
3. **6-layer memory stack depth** (L1–L6) — currently L3/L6 enforced; add L4 procedural (modeled-on methodology) binding.
4. **Real backends** behind EvidenceStore/embed_fn (Qdrant/Neo4j/LiteLLM) — adopt-don't-rebuild.
5. **swarms** (CrewAI/LangGraph) under Hermes routing over sealed personas.

## OPEN / BLOCKED
- VSCodium IDE shell (other goal): bundle corrupted by cask auto-update; live GUI demo deferred (governance hook proven in `~/rig-ide` commit `fe636ef`). Not this lane.
- "Tracks" terminal: named, no repo found.
- Push: branch pushed to `rop` remote up-to-date. Workflow-scope push of `.github/workflows/` (parallel agent's file) needs `gh auth refresh -h github.com -s workflow` (Mike, interactive).

## DO-NOT
- Don't edit the parallel agent's files (`gates/evolve/process/deviate/checks/contracts`, root `HANDOFF.md`).
- Don't rewrite shared commits, force-push, or push to `main`.
