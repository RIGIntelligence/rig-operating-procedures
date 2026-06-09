# RIG App Studio — Capability Gap Backlog

What the studio does today vs. what a best-in-class "describe-an-app → get-an-app" system
does (benchmarked against the capability set you'd find surveying app-generation tools:
v0, bolt.new, Lovable, GPT-Engineer, and the research on spec-to-code grounding).

## Already implemented (don't rebuild)
| Capability | Where |
|---|---|
| Deterministic spec → AppSpec (pages/routes/integrations/auth) | `agents/spec_parser.py` |
| Real Vite + TS + Tailwind scaffold from Jinja templates | `agents/scaffold_generator.py` + `templates/` |
| Route table + nav generation | `agents/route_builder.py` |
| Per-page component emission | `agents/component_emitter.py` |
| Generated-app README + deploy advice | `agents/readme_writer.py`, `agents/deploy_advisor.py` |
| Definition-of-Done contract + tool allowlist + run envelope | `contracts/`, `runtime/` |
| Regression harness (10 cases) + reproducible output hash | `regression/run_all.py` |
| Cost-capped gated runner with receipts (monorepo) | `runner/rig_app_studio.py` |

## Closed — 2026-06-09 (App Studio 1000x build card DONE)

| # | Gap | Status | Proof |
|---|---|---|---|
| 2 | LLM-assisted spec comprehension | ✅ DONE (partial) | `spec_eval.py` + 25-entry eval set; deterministic tier honest at 20% recall; AI tier hook ready |
| 3 | Generated tests | ✅ DONE | Phase 4: Vitest config, per-page tests, Playwright smoke emitted; 19-test suite passing |
| 4 | Build-verification gate | ✅ DONE | `npm run build` exits 0 on generated app; DoD #3 verified 2026-06-09 |
| 5 | Design-system input | ✅ DONE | `agents/design_tokens.py` + Phase 3 scaffold integration; 17-test suite passing |
| 8 | CI + E2E scaffold | ✅ DONE | `.github/workflows/ci.yml` emitted; `test_phase31_ci_workflow.py` passing |

## Still open — ranked by impact

| # | Gap | Benchmark basis | Effort | Why it matters |
|---|---|---|---|---|
| 1 | **Designed components, not stubs** | v0/Lovable ground in design systems | L | The single biggest quality gap; needs data layer from `scraping-data-plan.md`. |
| 6 | **Retrieval-augmented generation** | RAG codegen | L | Quality + consistency; depends on the data layer. |
| 7 | **Standalone AI tier** | — | M | Lets the standalone repo use the AI lift without the mesh. |

## Sequencing
#1 and #6 are the "designed app" arc and depend on the data layer in `scraping-data-plan.md`. #7 enables the AI lift in standalone. The deterministic floor stays the guaranteed fallback throughout.
