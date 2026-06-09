# RIG App Studio 1000x — Completion Plan (PRP)

**Date:** 2026-06-09
**Repo:** `~/rig-operating-procedures` · branch `feat/rig-operating-procedures` · origin `rodgemd1-lgtm/rig-operating-procedures`
**Build card:** `cards/app-studio.card.md` (RIG-APP-STUDIO-1000X) — this plan closes its Definition of Done.
**Backlog source:** `docs/capability-gap-backlog.md`
**Executor:** Sonnet 4.6 session. One-pass confidence: 8/10.

---

## THE GOAL (North-Star)

> A sentence in → a designed, **tested**, build-verified app out — deterministic floor, AI ceiling.
> Mike measures success by the build card's DoD checklist and KPIs, not by lines of code.

**THE METRIC** = the 5 DoD boxes in `cards/app-studio.card.md` BLOCK 5 all check, with command-output proof.

---

## CURRENT STATE (verified 2026-06-09 — do NOT rebuild any of this)

All green as of HEAD `2fd4777`, tree clean, pushed:
- `python3 -m unittest discover -s tests` → **378/378 OK**
- `python3 -m app_studio.regression.run_all` → **36/36 real pass** (process-gate regression)
- Generated scaffold passes `npx tsc --noEmit` EXIT:0 (verified in commit `2fd4777`)

Already built (don't duplicate):
| Component | Where |
|---|---|
| Deterministic spec→AppSpec parser | `app_studio/agents/spec_parser.py` (`AppSpec`, `PageSpec`) |
| Full scaffold generator (Vite+TS+Tailwind) | `app_studio/agents/scaffold_generator.py` |
| **Design system library (1583-line template)** | `app_studio/templates/design_system.tsx.j2` → emits `src/components/ui/index.tsx` |
| Token-rich tailwind config template | `app_studio/templates/tailwind.config.ts.j2` |
| Component templates (Card/Form/Table/Modal/etc) | `app_studio/templates/component.tsx.j2` (960 lines) |
| **AI slot executor (real Anthropic SDK)** | `app_studio/agents/ai_executor.py` — sha256 cache at `~/.rig/slot_cache/`, atomic writes, property validation, parallel exec, `SlotExecutionReport` |
| AI slot contracts (compile-time AI holes) | `app_studio/agents/ai_slot.py` (`AISlotSpec`, `SlotContract`) |
| Frontend build gate (tsc + vite, honest statuses) | `app_studio/gates/g09_frontend_build.py` — PASS/FAIL/TSC_UNAVAILABLE(exit 79, never a pass)/SKIP |
| CLI (`build`, `parse`, `arm`, `disarm`, `arm-status`) | `app_studio/cli.py` (`main` at :95) |
| Determinism substrate + output_hash | `app_studio/determinism.py`, `app_studio/studio.py` (`AppStudio` at :250) |
| Smoke harness | `app_studio/smoke.py` |
| The "Intent Architect" + 6 agent AI prompts | `cards/app-studio.card.md` bottom half — **written, not wired** |

## THE GAP (what this plan builds)

Build-card DoD checklist, current truth:
- [x] `--no-ai` path byte-reproducible — done (determinism substrate + output_hash)
- [ ] **25/25 generation-regression specs** — regression harness covers process gates, not 25 app-generation specs
- [~] **generated app `npm run build` green** — g09 exists but is not wired into the build flow as a DoD step; no CI proof artifact
- [ ] **every AI gate writes a receipt; `--no-ai` blocks all of them** — `ai_executor.py` exists but there is no `--ai`/`--no-ai` CLI surface, no spec-parser lift, no receipts in the build flow
- [ ] **design-system input changes rendered output** — no `--design` flag; tokens are hardcoded defaults (`primary_color` fallback `#6366f1` in `scaffold_generator.py:202`)

Plus KPI #3: a 25-spec eval set for spec comprehension (≥90% page/integration recall).

---

## STANDING CONSTRAINTS (non-negotiable, from the repo's own doctrine)

1. **Deterministic before agentic** — the no-AI path stays byte-reproducible; AI only ADDS, never replaces the floor. Baseline AppSpec is always the fallback.
2. **No fake greens** — `TSC_UNAVAILABLE` ≠ pass; a gate that can't run reports honestly (g09 pattern). Never count a skip as proof.
3. **Receipts** — every AI call writes a receipt JSON (model, cost estimate, cache hit, slot/field, confidence) under the output dir's `artifacts/`.
4. **Cost cap** — default $0.10/run; `--no-ai` forces fully deterministic.
5. **Spec text is untrusted** — never eval/shell-interpolate it; Jinja stays sandboxed.
6. **Generation never deploys** — deploy remains a separate Gate-D action.
7. **Per phase:** build → run the FULL gauntlet (below) → commit (conventional message) → next phase. Push at the end (feature branch, no force).
8. After ANY template/agent change: regenerate a scaffold and prove `npx tsc --noEmit` EXIT:0 before committing (the dogfood lesson behind g09).

**The validation gauntlet (run after every phase):**
```bash
cd ~/rig-operating-procedures
python3 -m unittest discover -s tests            # must stay OK (378+, growing)
python3 -m app_studio.regression.run_all          # must stay all-real-pass
python3 -m app_studio.rigapp doctor --repo .      # doctor: True
```

---

## PHASES (dependency order; each independently shippable)

### Phase 1 — Build-verification in the DoD path (S — quick, highest leverage; backlog #4)

g09 exists; wire it so a generated app is never called done unverified.

1. Add to `app_studio/cli.py` `build` subcommand: `--verify-build` flag (default off — generation stays offline-by-construction) that, after generation, runs g09 logic (`tsc --noEmit` + `vite build`) against the output dir when the toolchain is present; writes `artifacts/build_verification.json` receipt into the output dir with status PASS/FAIL/TSC_UNAVAILABLE.
2. In `app_studio/studio.py` `AppStudio.run`: accept `verify_build: bool` in the request dict; surface the gate result in `StudioOutput` (`build_verified: "PASS"|"FAIL"|"TSC_UNAVAILABLE"|"NOT_RUN"`).
3. Tests: unit test the wiring with a stubbed runner (no npm in unit tests); one integration test guarded by toolchain detection (skip-with-honest-status if no node).

**Gate:** gauntlet green + `python3 -m app_studio.cli build --spec "a todo app" --out /tmp/p1 --verify-build` produces the receipt; on this machine (node present) status PASS.
**Commit:** `feat(studio): --verify-build wires g09 into the generation DoD path`

### Phase 2 — AI lift overlay: the Intent Architect (M; backlog #2; card Phase 2)

The prompt is already written in `cards/app-studio.card.md` §"1. spec_parser — Intent Architect". Wire it.

1. New `app_studio/agents/spec_lift.py`:
   - `lift_spec(spec_text: str, baseline: AppSpec, *, cost_cap_usd: float = 0.10) -> tuple[AppSpec, dict]` (returns lifted spec + receipt dict).
   - Uses the Anthropic SDK via the same pattern as `ai_executor.py` (reuse its client/caching/atomic-write idioms; sha256 cache keyed on `prompt + model + spec_text`).
   - Model: `claude-sonnet-4-6`, temperature 0, STRICT JSON out; parse defensively.
   - **Floor rules (hard):** never drop a baseline page; per-field confidence < 0.5 → keep baseline field; model unavailable/exception/over-cap → return baseline unchanged with receipt `{status: "fallback", reason}`. This is what makes `--no-ai` ≡ today's output.
2. CLI: add `--ai` to `build` and `parse` (default off). `--no-ai` is the absence of `--ai`; assert in tests that without `--ai` no network/SDK call can happen (e.g., lazy import + a guard flag).
3. Receipts: write `artifacts/ai_receipts/spec_lift.json` in the output dir.
4. Tests: fallback-on-no-key, never-drop-baseline-page property, confidence-floor behavior, cache hit path, `--no-ai` blocks (monkeypatch the SDK to raise if touched).

**Gate:** gauntlet green + without `--ai`, output hash byte-identical to pre-phase (prove with two runs + diff); with `--ai` and no API key, identical too (honest fallback receipt written).
**Commit:** `feat(ai): Intent Architect spec lift — receipted, cost-capped, baseline-floor`

### Phase 3 — Design-system input: `--design design.md` (M; backlog #5; card Phase 3)

1. New `app_studio/agents/design_tokens.py`: deterministic parser for a `design.md` / tokens file → `DesignTokens` dataclass (colors: primary/success/warning/danger/info + surface; type scale base + font families; radius; spacing base; theme keyword). Accept two formats: a fenced ```json tokens block, and simple `key: value` markdown lists. No LLM — deterministic.
2. CLI: `--design PATH` on `build`. Thread tokens through `scaffold_generator.generate` context: replace the hardcoded `primary_color` default and feed `tailwind.config.ts.j2` color scales + font stack from tokens. Missing file → hard error (not silent default); no flag → today's defaults (byte-stable).
3. Tests: tokens parse both formats; same spec + different tokens ⇒ different `tailwind.config.ts` content but identical file manifest; no `--design` ⇒ output hash unchanged vs. pre-phase.

**Gate:** gauntlet green + DoD item "design-system input changes the rendered output" demonstrably true: build the same spec twice with two token files, diff shows the color/type deltas, then `npx tsc --noEmit` EXIT:0 on one of them.
**Commit:** `feat(design): --design tokens input — brand-aware generation, deterministic`

### Phase 4 — Generated tests: Vitest + Playwright smoke (M; backlog #3; card Phase 4)

1. New templates: `vitest.config.ts.j2`, `src/test/setup.ts.j2`, `page.test.tsx.j2` (one render-without-crash + heading-visible test per generated page), `playwright.config.ts.j2`, `e2e/smoke.spec.ts.j2` (each route loads, `h1` visible — model on `~/.claude/rules/ecc/web/testing.md` deterministic-wait shape).
2. `scaffold_generator.py`: emit them; `package.json.j2`: add `"test"`, `"test:e2e"` scripts + vitest/@testing-library/react/playwright devDeps (pinned exact versions — REPRODUCIBILITY-AND-PINNING.md, no `^`/`~`).
3. Extend Phase 1's `--verify-build` to also run `npm run test` (vitest, not Playwright — e2e needs a browser install; report it as its own honest status like g09 does).
4. Tests: emitted file set includes test files for every page; generated vitest tests pass on a real scaffold (toolchain-guarded integration test).

**Gate:** gauntlet green + `cd /tmp/p4 && npm i && npm run build && npm run test` all EXIT:0 on a freshly generated app.
**Commit:** `feat(tests): generated Vitest + Playwright smoke — shippable means tested`

### Phase 5 — CI scaffold for the generated app (S; backlog #8)

1. Template `github-workflow-ci.yml.j2` → emitted at `.github/workflows/ci.yml` in the output: npm ci → tsc → build → vitest (Playwright job optional, commented with enable instructions). Pinned action SHAs preferred over tags.
2. Emit only when a new `--ci` flag is set OR always (decide: **always** — it's inert until pushed; generation still never deploys).
3. Test: file emitted, valid YAML (parse with `yaml.safe_load` in the test).

**Gate:** gauntlet green + generated `ci.yml` parses and references only scripts that exist in the generated `package.json`.
**Commit:** `feat(ci): generated apps ship their own CI workflow`

### Phase 6 — Generation regression to 25 specs + spec-comprehension eval set (M; card Phase 1 + KPI #3)

1. New `app_studio/regression/generation_specs.py` (or extend `run_all.py`): **25 named spec strings** spanning archetypes — todo, kanban (drag-drop inference), e-commerce (cart/checkout/confirmation inference), dashboard, blog, booking, chat, auth-gated SaaS, file-upload, realtime, multi-step form, data-table, calendar, landing page, docs site, + 10 more varied. For each: generate to a temp dir, assert (a) non-empty manifest, (b) stable `output_hash` across two runs, (c) expected page-count floor.
2. New `app_studio/eval/spec_eval.py` + `app_studio/eval/eval_set.json`: the 25 specs with human-expected pages/integrations (write the expectations yourself — they're the deterministic-parser floor plus obvious inferences); scorer reports page/integration recall for the deterministic parser and (when `--ai` + key present) the lifted parser. This is the KPI-#3 instrument; the ≥90% target is measured with the AI tier, recorded honestly either way.
3. Headline stays honest per the existing run_all convention: real counts, no stub inflation.

**Gate:** `python3 -m app_studio.regression.run_all` reports the generation suite 25/25 real-pass alongside the existing 36; eval scorer runs and writes `artifacts/spec_eval_report.json`.
**Commit:** `feat(regression): 25-spec generation suite + spec-comprehension eval set (KPI #3 instrument)`

### Phase 7 — Close the card: proof + docs

1. Run the full acceptance table from `cards/app-studio.card.md` BLOCK 5 verbatim; capture outputs to `artifacts/app-studio-1000x-proof/` (regression JSON, two matching hashes, build log, AI receipts or honest-fallback receipts).
2. Check every DoD box in the card with a one-line proof pointer each; update `status:`/`updated:` in the card frontmatter; update `docs/capability-gap-backlog.md` (mark #2 #3 #4 #5 #8 done; #1 partial — design system shipped, corpus-grounding still open; #6 #7 noted as the remaining data-layer arc).
3. Update `HANDOFF.md` (structured-handoff format) and push the branch.

**Gate:** every DoD box checked with evidence; gauntlet green; pushed.
**Commit:** `docs(1000x): build card DoD closed — proof artifacts + backlog reconciled`

---

## EXPLICITLY OUT OF SCOPE (do not drift into these)

- **Backlog #1/#6 corpus-grounded RAG components** — depends on the data layer in `docs/scraping-data-plan.md`; a separate mission.
- **Backend/IaC tiers (ISC C7–C10)** — card says NOT YET IMPLEMENTED, future phases; don't start them.
- **Deploy automation** — Gate-D territory, separate action.
- **New repos, new frameworks, Theia, persona work** — different projects.

## EFFORT BUDGET (L5)

| Phase | Budget | Rank |
|---|---|---|
| 1 build-verify wiring | ~30 min | 1 (protected) |
| 2 AI lift | ~90 min | 2 (protected) |
| 3 design tokens | ~60 min | 3 |
| 4 generated tests | ~90 min | 4 |
| 5 CI scaffold | ~20 min | 5 |
| 6 regression+eval | ~75 min | 6 |
| 7 proof+docs | ~30 min | 7 |

If any phase exceeds 2× its budget: stop, report, ask Mike (L6 two-strikes applies to npm/toolchain fights).

## DONE-TEST (session close)

```bash
cd ~/rig-operating-procedures
python3 -m unittest discover -s tests                          # OK (≥378)
python3 -m app_studio.regression.run_all                        # all real-pass incl. 25 generation specs
python3 -m app_studio.cli build --spec "A Kanban board with Backlog and Done columns" \
        --out /tmp/done --verify-build                          # PASS receipt
cd /tmp/done && npm i && npm run build && npm run test          # all EXIT:0
```
All five DoD boxes in `cards/app-studio.card.md` checked with proof pointers. Branch pushed.
