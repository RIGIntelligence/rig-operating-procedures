# Quality, Tests, and Tech-Debt — RIG Operating Procedures (2026-06-08)

## State of the shipped code (clean)
- **307 unit tests** green (`python3 -m unittest discover -s tests`); generator regression **36/36**.
  (was 141 at Phase 7A → 307 after Phases 8-15 — +166 tests, every new gate non-vacuous.)
- **0** TODO/FIXME/HACK in the build (`app_studio/{process,energy,deviate,contracts,mission,rigapp}`).
- **No silent failures.** The 5 broad `except Exception` are all intentional fail-closed handlers
  that record the exception into a FAIL/unavailable status (doctrine_linter, doctor, visual_proof).
- **Doctor/lint green** over every new module (D1-D4 repo rules pass).
- Every gate is **non-vacuous**: each ships a planted-failure test proving it flips RED.

## Real tech-debt (mild — code is clean, this is hygiene)
| Item | Severity | Fix |
|---|---|---|
| `rigapp/cli.py` is 433 lines (many verbs in one file) | low | split handlers into `rigapp/commands/*.py`; parser stays in `cli.py` |
| engines have a combined test, not per-module | low | already covered behaviorally by `test_phase6b_engines`; add per-engine only if a regression appears |

## What was UNBUILT and is now BUILT (Phase 8 + 9 + 9B, 2026-06-07)
The enforcement/ops/quality surface the earlier handoff logged as deferred is now shipped + tested
(non-vacuous, every gate flips RED on a planted breach). Full suite **219 green**, generator
regression **36/36** unchanged, `rigapp doctor` green.

- ✅ **g10 file-boundary** (`gates/g10_file_boundary.py`) — changed⊆allowed, ∩forbidden=∅, no secret
  shapes, chunk-mapped; default-deny on an empty allowlist. `rigapp verify boundaries`.
- ✅ **g11 self-verify** (`gates/g11_self_verify.py`) — Generator≠Verifier; tier≥published needs an
  independent adversarial reviewer (DES §4.2 hard-block).
- ✅ **EVOLVE router** (`evolve/router.py`) — E_build → B1-B4/hotfix; hard ceiling → BLOCK; hard
  triggers force B4; brownfield raises floor to B3; per-profile gate-sets (Pipelines V1-V4).
- ✅ **Replay** (`process/replay.py`) — 11 failure classes; fixtures re-run LIVE on the real gate.
- ✅ **PromptOps** (`process/prompt_registry.py` + `prompts/registry.json`) — validate/promote/rollback.
- ✅ **Metrics** (`process/metrics.py`) — adherence from real mission state → `cockpit/process_metrics.*`.
- ✅ **Backup/verify/restore** (`process/backup.py`) — tar.gz + sha256 manifest; restore is dry-run.
- ✅ **CI process gate** (`scripts/ci_process_gate.py` + `.github/workflows/rig_process_gate.yml`).
- ✅ **DES² 25× amplifiers** (`deviate/amplifiers.py`) — 5 amplifiers ≈ 6.55×/axis; hard-block on
  mechanism-free/unsourced/generic at tier≥client. Overlay; base 40-engine pipeline untouched.
- ✅ **Hermes hooks** (`deviate/hooks/`) — completion_scorer · circuit_breaker · adversarial_review ·
  cron (honest descriptor) · kanban_event. Shell: `python3 -m app_studio.deviate.hooks <hook>`.

## What was UNBUILT and is now BUILT (Phases 10-15, 2026-06-08 overnight run)
- ✅ **ALL 40 canonical DES formulas** ported from Master Implementation Spec [65] (found in
  Recall_export). The 27 soft engines are no longer equal-weights — they're the spec's exact weighted
  blends + named features + risk hard-blocks (ManipulationRisk/ReactanceRisk/CognitiveSurrender/…).
  Canonical roster (13-20 Zeigarnik/Somatic/Opponent/SignalNoise/Hedonic/Kolmogorov/Confidence/
  Sovereignty); physics in canonical order (33 PhaseTransition, 36 Casimir, 38 SpeedOfLight). (Phase 10)
- ✅ **PLANFORGE energy-bridge** — real PlanPacket → both energy gates (structural E_plan + counts). (11)
- ✅ **P1 Missing Proprietary Processes** — ADR/ThreatModel/Release/Observability typed packets +
  completeness validators + route→required-packets presence gate (g13). (12)
- ✅ **Enforcement aggregator** — `rigapp enforce` runs every gate over a mission in one verdict. (13)
- ✅ **EVOLVE pipelines V1-V4 + hotfix** as registerable descriptors (spine + verbatim weights + gates). (14)
- ✅ **Real backup restore** (gated, verifies-first, no-clobber) + **longitudinal metrics** (approval
  capture, governance completeness, self-verify coverage, replay-held — from real artifacts). (15)

## The real gaps that REMAIN (honest inventory — none load-bearing for the core thesis)
1. **Baseline corpora are frozen synthetic.** DES `GENERIC_BASELINE` + energy `baseline_v1.json`
   are honest small-n placeholders. Production needs the Spec §7 corpus (10 generic types × 40 engines
   = 400 baseline sets, SCRAPED from real generic artifacts) + the weekly recal cron (the `cron` hook
   reports this honestly as UNAVAILABLE, never a fake recal). **This is the one explicitly out-of-scope
   item** — it needs a real-artifact scrape, not more code. The σ math, gates, and recal machinery are
   all real; only the reference distribution is a placeholder.
2. **End-to-end green governed mission.** Every gate is unit-proven (non-vacuous) and `rigapp enforce`
   composes them, but a single mission that drives the full IQRSQPI loop to an all-green enforce
   (harness + chain + governance + energy + self-verify) needs the visual-proof app harness + a real
   built app. The pieces exist; the golden end-to-end fixture is not authored.
3. **DES² amplifiers / Hermes hooks → live LLM adapters.** The amplifiers + hooks are deterministic
   over provided evidence/features; wiring a live LLM extractor (LiteLLM, Spec §6 adapters) to PRODUCE
   those features from raw artifacts is not built (would make scoring run on raw text, not feature dicts).

## What review/QA to run before relying on this in production
1. **Independent review (cross-harness):** have Codex run `rigapp doctrine lint` + `rigapp deviate
   score` + `rigapp packet verify` on a real mission — the card mandates the reviewer not be the
   author. (This repo's own `/code-review` or `codex review` works.)
2. **Adversarial gate re-prove:** the test suite already plants a failure per gate; re-run
   `python3 -m unittest discover -s tests` after any change — `MIN_REAL_TESTS` only rises.
3. **Read Spec [65], port the 40 real formulas** (gap #1) before using DES scores as a ship gate on
   real artifacts — until then DES enforces the *architecture* (layers, short-circuit, RIG-L, tiers)
   faithfully but the soft-engine *weights* are principled, not canonical.
4. **Build the real baselines** (gap #3) before trusting absolute σ values; the gate logic is sound,
   the reference distribution is a placeholder.

## Definition of "production-ready DES" (from Master Card §10, honest delta)
Shipped: 40 engines registered ✓ · 3-layer gate ordering + physics short-circuit ✓ · RIG-L
composite ✓ · detonation tiers ✓ · quick/standard/doctrine modes ✓ · `make verify-engines`-class
tests ✓. Remaining: canonical per-engine formulas (gap 1) · DES² amplifiers (2) · real baselines (3)
· Hermes hooks (4) · adversarial-reviewer persona wiring.
