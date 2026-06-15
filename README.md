# RIG Operating Procedures

**Turn one paragraph of spec into a real Vite + React app — deterministically, offline, with every build gated behind a Definition-of-Done contract.** Same input, byte-identical output. No LLM in the core path, no API keys, no decisions in the loop.

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg) ![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg) ![Tests](https://img.shields.io/badge/tests-779%20passing-brightgreen.svg) ![Status](https://img.shields.io/badge/status-beta-orange.svg)

## The problem

Scaffolding a new app means re-deciding the same things every time — folder layout, routing, page archetypes, which integrations, what the README says, how to deploy. LLM scaffolders make those decisions differently on every run, so you can never reproduce a build or trust that "it worked" twice.

RIG Operating Procedures makes scaffold generation a **pure function of the spec**. One paragraph in; a complete Vite + TypeScript + Tailwind project out — routes, page components, README, deploy advice — byte-identical for the same input. The whole pipeline runs offline with no API keys, and the output is gated behind a Definition-of-Done contract and a statistical energy gate, so a passing build is something you can re-verify, not just claim.

## Who it's for

- **Agencies and studios** scaling from 1 → N apps who want repeatable, reviewable scaffold quality instead of hand-rolled boilerplate.
- **Founders** MVP-testing domain ideas who need a real running frontend from a sentence, in seconds.
- **Platform teams** wiring a governed, packet-chain build process (energy gates, ProofPackets, Gate-D approvals) over their app generation.

## What you get

- **Deterministic spec → app pipeline** — `python -m app_studio build --spec "…" --out ./app` produces a real Vite+TS scaffold (package.json, tsconfig, vite/tailwind config, `src/App.tsx`, pages, components, README, `deploy.md`) in under a second, fully offline.
- **150+ keyword spec parser** with domain inference across 10 verified domains (healthcare, food delivery, fleet, LMS, HR/hiring, e-commerce, CRM, property management, task management, analytics).
- **Archetype detection** — pages resolve to rich datatable / kanban / dashboard / settings / auth templates (8 Jinja archetypes), not generic stubs.
- **RAG corpus** — 80+ pattern static floor (offline-safe) plus an optional live Supabase table for domain-specific scaffold hints.
- **Energy gate (Calibration v2)** — a Poisson/NegBinom model over page/integration counts with a SHA-locked frozen baseline that statistically blocks outlier specs.
- **Process-enforcement OS** — a typed packet chain, mission state, process guard, Critical Process Spotlight, and a per-process slash-command control surface (`rigapp mission|next|run|doctor|energy|critical|evolve`).
- **G09 frontend-build gate** — runs real `tsc --noEmit` + `vite build` on generated output; reports an honest `frontend_toolchain_unavailable` when node/npx is absent rather than a fake pass.
- **779 passing tests** (see [Tests](#tests) for the 4 documented integration failures).

## Quickstart

```bash
# Clone, then from the repo root:
pip install -e .

# Parse a spec — structured AppSpec, no files written
python -m app_studio parse --spec "A task tracker with a Dashboard page and a Tasks page. Uses supabase."

# Build a real Vite + TS scaffold (offline, no API key)
python -m app_studio build \
  --spec "A task tracker with a Dashboard and Tasks page. Uses supabase." \
  --out ./generated/tasktracker

# Run the deterministic regression harness (36 cases)
python3 -m app_studio.regression.run_all
```

The core build path runs fully offline. Optional AI features (the README "essence" quality
check and some Calibration energy slots) call the Claude API when explicitly enabled and
cost roughly $0.10/run; everything in the [What you get](#what-you-get) list above runs with
zero LLM calls and no API keys.

---

## What it is

A pipeline of six deterministic agents wired through a Studio contract:

```
spec_text ─▶ spec_parser ─▶ scaffold_generator ─▶ route_builder ─▶ component_emitter ─▶ readme_writer ─▶ deploy_advisor ─▶ DoD gate ─▶ app/
```

- **spec_parser** — keyword + regex extraction of app name, pages, components, integrations (supabase/stripe/auth), theme. 150+ domain keywords, verb-pattern extraction, hybrid boundary matching. No LLM.
- **scaffold_generator** — renders Jinja templates into a real Vite + TS + Tailwind project.
- **route_builder** — builds the router and page wiring. Archetype detection (dashboard/kanban/auth/settings/datatable/generic) with 60+ resource-type entries; RAG-grounded domain hints wired to every page archetype.
- **component_emitter** — emits per-page components from templates.
- **readme_writer** — writes the generated app's README; optional "essence" quality check.
- **deploy_advisor** — recommends a deploy path (Vercel/static/etc.) from detected integrations.

Backed by: **contracts** (`gev_loop.yaml`, `done_contract.example.yaml`, `tool_registry.py`),
a **runtime envelope** (`run_envelope.yaml`), a **workflow** (`main.yaml`), a **regression
harness** (`regression/run_all.py`, 36 cases), a **retrofit audit**, and a **tool allowlist**.

## What it currently has (verified working)

- ✅ **End-to-end deterministic pipeline** — `python -m app_studio build` produces a real Vite+TS scaffold (package.json, tsconfig, vite/tailwind config, `src/App.tsx`, pages, components, README, `deploy.md`).
- ✅ **`python -m app_studio parse`** — structured AppSpec (pages, routes, integrations, auth flags) with no side effects.
- ✅ **`--dry-run`** — plan-only, writes nothing.
- ✅ **Regression harness** — 36/36 deterministic cases pass (`python3 -m app_studio.regression.run_all`).
- ✅ **G09 frontend-build gate** (`gates/g09_frontend_build.py`): real `tsc --noEmit` + `vite build` on generated output. Honest `frontend_toolchain_unavailable` when node_modules/npx absent — never a fake pass.
- ✅ **Jinja template library** (8 templates) including domain-grounded datatable, kanban, dashboard, settings, auth.
- ✅ **Definition-of-Done contract** + tool allowlist + run envelope.
- ✅ **RAG corpus** — 80+ pattern static floor (20+ domains, 7 archetypes) + optional live Supabase table with GIN-indexed full-text search. Offline-safe: falls back to the static corpus when the DB is unavailable.
- ✅ **Stemming tokenizer** — lightweight suffix stemmer resolves "drivers"→"driver", "routes"→"route", preventing false domain mismatches from inflected forms.
- ✅ **Accurate domain resolution** — 10 verified domains; generic domain cannot override specific matches.
- ✅ **Verb-pattern extraction** — "manage orders", "track donations", "browse inventory" → concrete page specs.
- ✅ **Hybrid boundary matching** — short keywords (≤5 chars) use `\bkw\b` regex so "form" doesn't match "platform".
- ✅ **Datatable archetype** — 60+ resource-type keywords promote pages to the rich datatable template instead of generic stubs.
- ✅ **Energy gate (Calibration v2)** — Poisson/NegBinom model on page/integration counts; SHA-verified frozen baseline; blocks outlier specs statistically.
- ✅ **Critical Process Spotlight (Phase 5)** — identifies 3–5 critical processes per mission, applies a tighter energy SLA, hash-bound visual proof.
- ✅ **100% form_fields coverage** — all 34 datatable corpus patterns have typed field definitions for Add/Edit modal scaffolding.

## v1000 process enforcement pack

The process doctrine is executable before a build claims it followed the RIG way:

```bash
python3 -m app_studio.checks.rig_v1000_harness examples/rig-v1000-mission
python3 -m unittest tests.test_rig_v1000_harness
```

Artifacts: `docs/process/RIG-APP-STUDIO-V1000-OPERATING-DOCTRINE.md`,
`app_studio/contracts/rig_v1000_rules.json`, `app_studio/checks/rig_v1000_harness.py`,
`.gsd/workflows/rig-app-studio-v1000.yaml`, `examples/rig-v1000-mission/`.

## Tests

```bash
python3 -m pytest --tb=short -q
```

As of the current revision: **779 passed, 4 failed**. The four failures are documented,
test-specific integration gaps — not engine failures:

- `test_migrate_runner.py::TestGrandfatherRunsAfterStatusColumn` — migration sort-order edge case.
- `test_recall_vault.py::TestVaultSnippetGen` (×2) — expect specific Supabase vault docs to be present.
- `test_rig_ops_surface.py::TestRegistry::test_authors_match_fullstack_authoring_set` — registry sync gap (a `sentinel` author not yet in the authoring set).

The deterministic core path and the 36-case regression harness pass with no external services.

## RAG corpus: build & status

The corpus pipeline scrapes component libraries and syncs a static pattern floor to Supabase.
All Supabase commands require `JIB_DATABASE_URL` (see `.env.example`); everything degrades
gracefully if the DB is offline.

```bash
python3 -m app_studio.rigapp.cli corpus build                 # static + recall + shadcn
python3 -m app_studio.rigapp.cli corpus build --sources static
python3 -m app_studio.rigapp.cli corpus status                # live counts
```

```
spec_text ──▶ spec_parser ──▶ spec_lift (RAG) ──▶ scaffold_generator ──▶ ...
                                    ↑
                        retriever.py (stemmed tokenizer, generic suppression)
                                    ↑
                  Static floor: corpus.py (80+ patterns, always offline-safe)
                  Supabase:     rag_patterns (125+ rows: static + shadcn)
                  Supabase:     recall_vault (docs)
```

The pipeline runs fully offline without `JIB_DATABASE_URL` — the corpus defaults to the 80+
pattern static floor and Supabase writes are silently skipped.

## Layout

```
app_studio/        importable package (pipeline)
  agents/          the 6 deterministic agents + spec_lift (RAG-enhanced)
  rag/             corpus.py (80+ static patterns) + retriever.py (stemmed, generic-safe)
  energy/          Poisson/NegBinom energy gate + baseline_v1.json (SHA-locked)
  recall/          parser.py (VaultDoc) + sync.py (recall_vault upsert)
  scrapers/        models.py + writer.py (rag_patterns upsert) + shadcn_scraper.py
  templates/       Jinja (.j2) scaffold templates (8 archetypes)
  contracts/       gev_loop, done_contract, tool_registry
  gates/           g09_frontend_build.py, g12_critical_visual.py
  process/         critical_spotlight.py, visual_proof.py
  db.py            Supabase connection (psycopg2, env: JIB_DATABASE_URL)
rig_ops/           process-enforcement surface (mission, registry, sentinel)
runner/            rig_app_studio.py — RIG-mesh glue (monorepo only)
cards/             the 1000x build card
docs/              capability + process doctrine + authored-experience
.claude/commands/  slash commands (/ae, /strategy-run, /gtm-run, /build-slice, …)
tests/             test suite
examples/          rig-v1000-mission/ reference mission
```

## Environment

```bash
# Optional — only needed for Supabase features (RAG corpus, recall vault)
export JIB_DATABASE_URL="postgresql://postgres.<project>:<password>@<host>:6543/postgres"
cp .env.example .env
```

## Adding corpus patterns

Edit `app_studio/rag/corpus.py` — each pattern is a dict with `id`, `domain`, `archetype`,
`keywords`, and `hints`. Then regenerate the energy baseline and re-run the suite:

```bash
python3 -c "from app_studio.energy import compute_baseline; import json; \
b=compute_baseline(); open('app_studio/energy/baseline_v1.json','w').write(json.dumps(b,indent=2)); \
print('SHA:', b['content_sha256'])"
python3 -m pytest --tb=short -q
```

## Roadmap — not yet production-proven

- Wire the retriever into a live LLM-assisted build path (RAG currently enhances spec_lift, not generation-time codegen).
- Component *intelligence* — components are template stubs today; real design tokens, brand, and layout decisions in the emitter.
- Test generation, CI scaffold, and E2E for the *produced* app.
- A GitHub scraper source and vector embeddings for semantic corpus search (static + shadcn only today).
- AI slot execution — wiring an LLM into narrow named slots (copy generation, color-token selection).

## License

MIT — see [LICENSE](LICENSE).
