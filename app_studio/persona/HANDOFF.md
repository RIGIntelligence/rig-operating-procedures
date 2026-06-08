# RIG Persona OS — persona-layer HANDOFF (2026-06-07 overnight)

**Date:** 2026-06-07 (overnight autonomous run) · **Branch:** `feat/rig-operating-procedures` · **Status:** PARTIAL — persona substrate spine + loop COMPLETE, verified, committed, pushed.
**Lane:** `app_studio/persona/` only. A **parallel/autonomous agent owns** `app_studio/{gates,evolve,process,deviate,checks,contracts}` (Phase 7–9 enforcement/ops surface) on the SAME branch — do not edit its files; verify the tree, not reports (reports drift under concurrency).

## What the persona layer IS (the moat)
A persona is a **sealed signed harness** on the rig-app-studio governance kernel, never a prompt.
Full loop, all governed by ProofPacket:
`ingest → store(grounded) → spawn(sealed) → governed_recall(scoped+grounded) → deliver(gated+ProofPacket)`

## Shipped + verified this session (37/37 persona tests, regression 36/36 hold)
| file | what | commit |
|------|------|--------|
| `schema.py` | PERSONA.yaml harness contract; content-sealed sha256, tamper-evident; `load_harness` only door | `b9b5e7b`* |
| `registry.py` | signed `persona_registry.yaml`, source precedence, `resolve` fails fast | `b9b5e7b`* |
| `loader.py` | `spawn()` law: unknown→PersonaNotFound, no/broken harness→HarnessInvalid, tool∉allowlist/borrowed→AuthorityOverreach; ProofPacket per spawn | `b9b5e7b`* |
| `evidence.py` | EvidenceGraph: source-per-claim, 10-field write gate, namespace firewall (`read_scoped`), provenance path | `7e3d340` |
| `recall.py` | `governed_recall` — query-type routing + scope firewall + grounded | `6f3ddce` |
| `ingest.py` | provenance-clean ingestion membrane (one-way copy → chunk+hash → store) | `a42bdd5` |
| `delivery.py` | output gate: no delivery without grounded claims + passed gates + sealed ProofPacket | (this session) |
| `experts/coder-generator/` | Layer-C build-team persona (real harness) | `b9b5e7b`* |
| `experts/healthcare-systems-operator/` | Layer-A HIPAA exemplar; multi-persona firewall proven | `c3e1562` |

\* swept into the parallel agent's commit `b9b5e7b` (I authored the persona files; it bundled them).

## Tests (all non-vacuous — each failure mode goes RED)
`tests/test_persona_{spine,evidence,recall,ingest,multi,delivery}.py` — 37 total. Run:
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
