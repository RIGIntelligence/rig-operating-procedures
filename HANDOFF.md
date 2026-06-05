# Session Handoff — RIG App Studio

**Date**: 2026-06-04
**Project**: RIG App Studio (full-stack generator pivot)
**Session Goal**: Phase 0 foundation repair → set up IQRSQPI engineering doctrine → run Step Q→R Round 1
**Status**: PARTIAL — Phase 0 done; doctrine set; Q→R Round 1 done but loop NOT DRY

## Completed
- [x] **Phase 0 determinism substrate** — committed `9df5aa8` on branch `phase-0-determinism-substrate` (NOT pushed). Real determinism (`app_studio/determinism.py`), npm off-by-default (offline), doc-timestamp freeze, deploy-seam disarmed, regression de-theatered → 6/6 real tests. 4-lens adversarial panel ran; 2 HIGH vectors (empty-tree false-pass, symlink hash leak) fixed before commit.
- [x] **IQRSQPI engineering doctrine** — `docs/process/IQRSQPI-ENGINEERING.md` (adapted from the canonical website doctrine) + `docs/process/INTENT.md` (Step I locked).
- [x] **Step I — INTENT locked** — 4-archetype deep full-stack generator, visual-always (see code+steps+expertise), KPI = deploys+runs reproducibly + scales. NOT vibe-coding.
- [x] **Step Q→R Round 1** — workflow `wxh74iq67`. Full graded synthesis in `docs/iqrsqpi/01-Q-R-round1.md`.

## In Progress / Next Step (updated 2026-06-04, post session-limit)

**Mike authorized autonomous full build-out ("build it all, don't stop").** Progress since:
- [x] 5 one-way-door decisions made → `docs/iqrsqpi/decisions-log.md`
- [x] Loop-1 mocks generated → `docs/iqrsqpi/prototypes/loop1/` (3 HTML: ide-dense, mission-control, guided-trust — awaiting Mike's reaction = Loop-1 QUESTIONS step)
- [x] Step S spec **AUTHORED** → `docs/iqrsqpi/02-spec/01..07` (7 sections, ~223KB) — **NOT yet red-teamed or assembled** (session limit hit mid-workflow)

- [x] Loop-1 reactions captured (decisions-log D6 + D7): **D6** visual shell = 3 role-lenses (Guided-Trust=customer/exec · Mission-Control=whole-process · IDE-Dense=code-dive) on ONE event stream, flip-switch + dual-pane; **D7** archetype model LOCKED = 4 app-types (API backend [first] · AI product · Automation webapp · Full-stack SaaS) × orthogonal owner flag (RIG-internal | client), AI-native = archetype + reusable capability. Canonical model: `docs/iqrsqpi/02-spec/03-archetypes-MODEL.md`.

- [ ] **RESUME HERE — session limit resets 7:30pm America/Denver:**
  1. Red-team the 7 spec sections + write `docs/iqrsqpi/02-spec/00-MASTER-SPEC.md`. **Fold in:** re-author `03-archetypes.md` against `03-archetypes-MODEL.md` (D7); update `06-visual-shell.md` to the 3-role-lens model (D6).
  2. **P1 — contracts/schema** (per `05-contracts-schema.md` + `07-build-plan.md`): `BackendSpec/ModelSpec/FieldSpec/EndpointSpec` in `app_studio/agents/spec_parser.py`, `done_contract` v2, `app_studio/stack_versions.yaml`. **Proof gate:** frontend-only byte-shape preserved + 6/6 regression still green.
  3. Then P2 A2 backend tier → P3 determinism/DoD proof → P4 A1/A3/A4 → P5 operate lane → P6 cloud adapter → P7 visual shell.

- **CONSTRAINT learned:** token-heavy workflows (15+ agents) exhaust the session budget fast — that's what hit the limit. After reset, pace workflows (fewer agents/phase) or run bounded phases inline. Also: forced output schemas under load fail (StructuredOutput) — prefer files-on-disk + plain-text returns.

## The 5 one-way doors (Round-2 scope) — full detail in docs/iqrsqpi/01-Q-R-round1.md
1. **A1 billing** — ixartz billing is PAID; pick an MIT end-to-end Stripe reference. (research)
2. **Backend language pin** — Python/FastAPI vs TS-native. (Mike decision)
3. **Byte vs behavioral reproducibility** as the binding KPI-1 def, per archetype. (research+decision)
4. **Runtime-AI archetype** — does the "intelligence engine" need a runtime LLM? (Mike decision)
5. **Generate-into-Wasp/Encore vs copy-their-patterns.** (Mike decision, Gate-D)

## Decisions Made
| Decision | Rationale | Reversible? |
|---|---|---|
| Full-stack pivot (Gate-D) | demand-pulled by Downloads card | identity-level, hard |
| Generate/operate split | determinism is the moat | no |
| IQRSQPI = engineering doctrine | Mike's standing rule, all builds | no |
| Build A2 (FastAPI) spine first | it's the load-bearing substrate | yes |
| V1 = spectator + replay (no steering) | steering breaks determinism | yes (Phase-2 gate) |

## Context for Next Session
- **Read first:** `docs/process/IQRSQPI-ENGINEERING.md`, `docs/process/INTENT.md`, `docs/iqrsqpi/01-Q-R-round1.md`.
- **Workflow reliability note:** 5/9 question-personas failed StructuredOutput under research load — for Round 2 split question-gen from research, or relax the schema.
- **Red-team caught fabricated research** (PGS 23-37% → really 13.4%; Compiled-AI overclaim; byte-repro-impossible outdated) — re-audit any number before it enters the Spec.
- **Highest-leverage de-risk (synthesis):** throwaway expertise-rendering prototype (FORK-3 moat, no tool does it well) + one end-to-end A2 run that boots/migrates/load-tests/emits a hash-bound ProofPacket.
- **Risk:** "adopt-as-is ≠ deep" — OSS spines are structure, not single-product depth; each needs a hardening pass.

## Build Health
- Files modified this session: Phase 0 = 6 (committed); doctrine/findings = 4 new docs (uncommitted)
- Tests: 6/6 real regression pass (offline, byte-reproducible)
- Context health at close: ORANGE (deep session — fresh start recommended for Round 2)
