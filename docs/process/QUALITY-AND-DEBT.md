# Quality, Tests, and Tech-Debt — RIG Operating Procedures (2026-06-07)

## State of the shipped code (clean)
- **141 unit tests** green (`python3 -m unittest discover -s tests`); generator regression **36/36**.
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

## The real gaps are UNBUILT SCOPE, not debt (honest inventory)
These are documented-and-deferred, not broken. None is load-bearing for the core thesis
("the packet chain is the only executable path"), which is fully shipped + verified.

1. **DES soft-engine formulas (17 cognitive + 10 nature) use principled equal-weight blends.** The
   card gives verbatim weights for ~3 cognitive engines + the physics gates; the **Master
   Implementation Spec [65]** carries all 40 raw formulas. NOT yet read/ported → those engines
   blend equally over their named features. *Fix:* read Spec [65], replace `_eq(...)` with the
   canonical weights per engine. (The framework, gate logic, RIG-L, short-circuit are all real now.)
2. **DES² 25× amplifier layer** (Master Card §3) — the 5 inner amplifiers (Mechanism Map,
   Source-Per-Claim, Falsification, Anti-Generic, Brier) not built.
3. **Baseline corpora are frozen synthetic.** DES `GENERIC_BASELINE` + energy `baseline_v1.json`
   are honest small-n placeholders. Production needs the §9 corpus (400 baseline sets) + the weekly
   recal cron.
4. **Hermes hooks** (completion_scorer, circuit_breaker, adversarial_review, cron, kanban_event) —
   the integration guide documents HOW to wire them; the hook files aren't created.
5. **Earlier-deferred enforcement/ops surface:** g10 file-boundary + g11 self-verify gates · CI
   process gate (`scripts/ci_process_gate.py` + workflow) · replay · prompt registry · metrics ·
   EVOLVE router (B1-B4 auto-select) + pipelines V1-V4 · PLANFORGE energy-bridge (real count source).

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
