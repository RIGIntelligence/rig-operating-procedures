# RIG App Studio

> **Now also: RIG Operating Procedures** — a governed process/enforcement OS layered over the
> generator (typed packet chain, mission state, process guard, Calibration-v2 energy gates,
> per-process slash commands, Critical Process Spotlight). See `AGENTS.md` and `docs/process/`.

**Deterministic spec → application generator.** Give it one paragraph describing an
app; it parses that into a structured spec, scaffolds a real Vite + TypeScript
project, emits routes and components, writes a README and deploy advice, and gates
the whole thing behind a Definition-of-Done contract. No LLM call is required for the
core path — it runs offline, with no API keys, and produces byte-identical output for
the same input.

Extracted from the `Startup-Intelligence-OS` monorepo (`services/studios/app`) into a
standalone repo so it can evolve and ship on its own.

---

## What it is

A pipeline of six deterministic agents wired through a Studio contract:

```
spec_text ─▶ spec_parser ─▶ scaffold_generator ─▶ route_builder ─▶ component_emitter ─▶ readme_writer ─▶ deploy_advisor ─▶ DoD gate ─▶ app/
```

- **spec_parser** — keyword + regex extraction of app name, pages, components, integrations (supabase/stripe/auth), theme. No LLM. (327 LOC)
- **scaffold_generator** — renders Jinja templates into a real Vite + TS + Tailwind project. (231 LOC)
- **route_builder** — builds the router and page wiring from the parsed pages. (241 LOC)
- **component_emitter** — emits per-page components from templates. (123 LOC)
- **readme_writer** — writes the generated app's README; optional "essence" quality check. (130 LOC)
- **deploy_advisor** — recommends a deploy path (Vercel/static/etc.) from detected integrations. (229 LOC)

Backed by: **contracts** (`gev_loop.yaml`, `done_contract.example.yaml`, `tool_registry.py`),
a **runtime envelope** (`run_envelope.yaml`), a **workflow** (`main.yaml`), a **regression
harness** (`regression/run_all.py`, 36 cases), a **retrofit audit**, and a **tool allowlist**.

## v1000 process enforcement pack

The process doctrine is now executable before a build claims it followed the RIG way:

```bash
python3 -m app_studio.checks.rig_v1000_harness examples/rig-v1000-mission
python3 -m unittest tests.test_rig_v1000_harness
```

Artifacts:

- `docs/process/RIG-APP-STUDIO-V1000-OPERATING-DOCTRINE.md`
- `app_studio/contracts/rig_v1000_rules.json`
- `app_studio/checks/rig_v1000_harness.py`
- `.gsd/workflows/rig-app-studio-v1000.yaml`
- `examples/rig-v1000-mission/`

## What it currently has (verified working)

- ✅ End-to-end deterministic pipeline — `python -m app_studio build --spec "…" --out ./app` produces a real Vite+TS scaffold (package.json, tsconfig, vite/tailwind config, `src/App.tsx`, pages, components, README, `deploy.md`).
- ✅ `python -m app_studio parse --spec "…"` — structured AppSpec (pages, routes, integrations, auth flags) with no side effects.
- ✅ `--dry-run` — plan-only, writes nothing.
- ✅ Regression harness: **36/36 real tests pass, 0 stubs** (`python3 -m app_studio.regression.run_all` — must run as a module; the bare-script invocation breaks on relative imports).
- ✅ G09 frontend-build gate (`gates/g09_frontend_build.py`): real `tsc --noEmit` + `vite build` on generated frontend output, blocking; honest `frontend_toolchain_unavailable` (exit 77/79 class) when node_modules/npx absent — never a fake pass. Caught a real generator compile bug (`./pages/AuthPage` name scramble) on live output. Non-vacuity proven (planted TS error → RED).
- ✅ Jinja template library (8 templates) for the full scaffold.
- ✅ Definition-of-Done contract + tool allowlist + run envelope (gate semantics).
- ✅ RIG-mesh dispatch runner (`runner/rig_app_studio.py`) — cost-capped ($0.10), `--no-ai`, `--dry-run`, JSON receipts — for use **inside** the RIG monorepo.

## What it doesn't have (gaps → see `docs/` + the build card)

- ❌ No LLM-assisted spec understanding — parser is keyword/regex only, so it misses nuance ("a Kanban board" → it won't infer drag-drop columns).
- ❌ No component *intelligence* — components are template stubs, not designed UI.
- ❌ No live design-system input (no tokens, no brand, no real layout decisions).
- ❌ Standalone runner is deterministic-only; the gated AI judge + hermes-swarm dispatch live in the monorepo runner.
- ❌ No test generation for the produced app, no CI scaffold, no E2E.
- ❌ No data/scraping layer to learn from real component/template corpora (see `docs/scraping-data-plan.md`).
- ❌ `essence`/`proof_system` quality gates degrade to no-ops outside the monorepo.

---

## Quickstart

```bash
# parse only
python -m app_studio parse --spec "A task tracker with a Dashboard page and a Tasks page. Uses supabase."

# build a real scaffold
python -m app_studio build --spec "A task tracker with a Dashboard and Tasks page. Uses supabase." --out ./generated/tasktracker

# regression (run as a module — relative imports require -m)
python3 -m app_studio.regression.run_all
```

## Layout

```
app_studio/        importable package (pipeline)
  agents/          the 6 deterministic agents
  templates/       Jinja (.j2) scaffold templates
  contracts/       gev_loop, done_contract, tool_registry
  runtime/         run_envelope.yaml
  workflows/       main.yaml
  regression/      run_all.py (+ 36 cases)
  cli.py           standalone CLI
runner/            rig_app_studio.py — RIG-mesh glue (monorepo only)
cards/             the 1000x build card
docs/              capability + scraping/data plans
```

## Provenance
Extracted 2026-06-02 from `Startup-Intelligence-OS/services/studios/app` (canonical) +
`services/rig_commands/rig_app_studio.py`. The stale `~/Developer/rig-app-studio` copy
was superseded. See `../Startup-Intelligence-OS/docs/assessment/2026-06-02-studio-inventory.md`.
