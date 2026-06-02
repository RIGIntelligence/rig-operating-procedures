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

## Missing / partial — ranked by impact (highest first)

| # | Gap | Benchmark basis | Effort | Why it matters |
|---|---|---|---|---|
| 1 | **Designed components, not stubs** — emitter outputs template stubs; no grounding in a real component corpus or design tokens. | v0/Lovable ground in design systems | L | The single biggest quality gap between "scaffold" and "shippable." Needs the data layer (`scraping-data-plan.md`). |
| 2 | **LLM-assisted spec comprehension** — parser is keyword/regex; misses nuance ("Kanban" ⇒ drag-drop columns). | All modern tools infer IA from nuance | M | Captures intent the regex parser drops; the "Intent Architect" prompt is written in the build card. |
| 3 | **Generated tests** — no Vitest/Playwright emitted for the produced app. | Production scaffolds ship tests | M | "Done" should include a passing test, not just a build. |
| 4 | **Build-verification gate** — DoD doesn't actually run `npm i && npm run build` on the output. | Un-fakeable done | S | Catches broken scaffolds before they're called done. |
| 5 | **Design-system input** — no `--design` tokens path; output isn't brand-aware. | Token-driven generation | M | Lets one studio match many brands; pairs with #1. |
| 6 | **Retrieval-augmented generation** — no corpus retrieval to model components after real examples. | RAG codegen | L | Quality + consistency; depends on the data layer. |
| 7 | **Standalone AI tier** — gated AI judge + swarm live only in the monorepo runner. | — | M | Lets the standalone repo use the AI lift without the mesh. |
| 8 | **CI + E2E scaffold for the generated app** — no GitHub Actions / Playwright config emitted. | Production-ready output | S | Closes the loop from generate → verify → deploy. |

## Sequencing
#4 (build gate) and #2 (spec comprehension) are quick, high-value — do first. #1, #5, #6
are the "designed app" arc and depend on the data layer in `scraping-data-plan.md`. #3,
#8 round out "shippable." The deterministic floor stays the guaranteed fallback throughout.
