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

- **spec_parser** — keyword + regex extraction of app name, pages, components, integrations (supabase/stripe/auth), theme. 150+ domain keywords, verb-pattern extraction, hybrid boundary matching. No LLM.
- **scaffold_generator** — renders Jinja templates into a real Vite + TS + Tailwind project.
- **route_builder** — builds the router and page wiring from the parsed pages. Archetype detection (dashboard/kanban/auth/settings/datatable/generic) with 60+ resource-type entries. RAG-grounded domain hints wired to every page archetype.
- **component_emitter** — emits per-page components from templates.
- **readme_writer** — writes the generated app's README; optional "essence" quality check.
- **deploy_advisor** — recommends a deploy path (Vercel/static/etc.) from detected integrations.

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

- ✅ **End-to-end deterministic pipeline** — `python -m app_studio build --spec "…" --out ./app` produces a real Vite+TS scaffold (package.json, tsconfig, vite/tailwind config, `src/App.tsx`, pages, components, README, `deploy.md`).
- ✅ **`python -m app_studio parse --spec "…"`** — structured AppSpec (pages, routes, integrations, auth flags) with no side effects.
- ✅ **`--dry-run`** — plan-only, writes nothing.
- ✅ **Regression harness** — 36/36 real tests pass (`python3 -m app_studio.regression.run_all`).
- ✅ **G09 frontend-build gate** (`gates/g09_frontend_build.py`): real `tsc --noEmit` + `vite build` on generated frontend output. Honest `frontend_toolchain_unavailable` when node_modules/npx absent — never a fake pass.
- ✅ **Jinja template library** (8 templates) for the full scaffold — including domain-grounded datatable, kanban, dashboard, settings, auth.
- ✅ **Definition-of-Done contract** + tool allowlist + run envelope.
- ✅ **RAG corpus** — 80+ pattern static floor (20+ domains, 7 archetypes) + live Supabase table. Full-text search via GIN-indexed `tsvector`. Offline-safe: falls back to static corpus when DB unavailable.
- ✅ **Stemming tokenizer** — lightweight suffix stemmer (`_stem`) in retriever.py resolves "drivers"→"driver", "routes"→"route", preventing false domain mismatches from inflected forms.
- ✅ **Accurate domain resolution** — 10 verified domains (healthcare, food_delivery, fleet, lms, hr/hiring, ecommerce, crm, property_management, task_management, analytics). Generic domain cannot override specific matches.
- ✅ **Spec parser — 150+ COMMON_PAGES keywords** with domain coverage: healthcare (appointments, patients, prescriptions), food delivery (orders, menus, deliveries), fleet (drivers, routes, shipments), HR (employees, candidates), LMS (courses, assignments, grades), e-commerce, property management, etc.
- ✅ **Verb-pattern extraction** (`_MANAGE_VERB_RE`) — "manage orders", "track donations", "browse inventory" → concrete page specs.
- ✅ **Hybrid boundary matching** — short keywords (≤5 chars) use `\bkw\b` regex to prevent "form" matching "platform", "task" matching "tasks" etc.
- ✅ **Datatable archetype** — 60+ resource-type keywords promote pages to the rich 220+ line datatable template instead of 29-line generic stubs.
- ✅ **Energy gate (Calibration v2)** — Poisson/NegBinom model on page/integration counts. SHA-verified frozen baseline. Blocks outlier specs statistically.
- ✅ **Critical Process Spotlight (Phase 5)** — identifies 3-5 critical processes per mission, applies tighter energy SLA, hash-bound visual proof.
- ✅ **Domain inference** — `_detect_domain()` scores 8 domain signals (healthcare, food_delivery, fleet, lms, hiring, property, gym, crm). `_complete_domain_pages()` adds standard pages missing from the spec (stem-normalized dedup prevents "patient" / "patients" duplicates).
- ✅ **100% form_fields coverage** — all 34 datatable corpus patterns have `form_fields` typed field definitions for Add/Edit modal scaffolding.
- ✅ **632 tests passing, 0 failures** (1 pre-existing skip: Supabase connectivity in test_recall_vault.py).

## What it doesn't have (remaining gaps)

- ❌ Retriever not yet wired into the live LLM-assisted build path — RAG enhances spec_lift but LLM codegen doesn't yet pull from corpus at generation time.
- ❌ No component *intelligence* — components are template stubs, not designed UI.
- ❌ No live design-system input (no tokens, no brand, no real layout decisions).
- ❌ Standalone runner is deterministic-only; the gated AI judge + hermes-swarm dispatch live in the monorepo runner.
- ❌ No test generation for the produced app, no CI scaffold, no E2E.
- ❌ `essence`/`proof_system` quality gates degrade to no-ops outside the monorepo.
- ❌ No GitHub scraper source yet (static + shadcn only); no vector embeddings for semantic search.

---

## Quickstart

```bash
# Install dependencies
pip install -e .

# Parse only (no files written)
python -m app_studio parse --spec "A task tracker with a Dashboard page and a Tasks page. Uses supabase."

# Build a real scaffold
python -m app_studio build --spec "A task tracker with a Dashboard and Tasks page. Uses supabase." --out ./generated/tasktracker

# Regression harness (run as a module — relative imports require -m)
python3 -m app_studio.regression.run_all

# Full test suite (632 tests)
python3 -m pytest --tb=short -q
```

## RAG Corpus: Build & Status

The corpus pipeline scrapes component libraries and syncs a static pattern floor to Supabase.
All commands require `JIB_DATABASE_URL` set (see `.env.example`); everything degrades gracefully
if the DB is offline.

```bash
# Build all sources (static + recall + shadcn)
python3 -m app_studio.rigapp.cli corpus build

# Build specific sources
python3 -m app_studio.rigapp.cli corpus build --sources static
python3 -m app_studio.rigapp.cli corpus build --sources recall
python3 -m app_studio.rigapp.cli corpus build --sources shadcn

# Check live counts
python3 -m app_studio.rigapp.cli corpus status
```

**Corpus architecture**:
```
spec_text ──▶ spec_parser ──▶ spec_lift (RAG) ──▶ scaffold_generator ──▶ ...
                                    ↑
                        retriever.py (stemmed tokenizer, generic suppression)
                                    ↑
                  Static floor: corpus.py (80+ patterns, always offline-safe)
                  Supabase:     rag_patterns (125+ rows: static + shadcn)
                  Supabase:     recall_vault (docs from ~/.recalldocs/)
```

**Adding corpus patterns**: Edit `app_studio/rag/corpus.py` — each pattern is a dict with
`id`, `domain`, `archetype`, `keywords`, and `hints`. Then regenerate the energy baseline:

```bash
python3 -c "
from app_studio.energy import compute_baseline
import json
b = compute_baseline()
with open('app_studio/energy/baseline_v1.json', 'w') as f:
    json.dump(b, f, indent=2)
print('SHA:', b['content_sha256'])
"
```

Run the full suite afterward: `python3 -m pytest --tb=short -q`

## Layout

```
app_studio/        importable package (pipeline)
  agents/          the 6 deterministic agents + spec_lift (RAG-enhanced)
    spec_parser.py     keyword + regex extraction (150+ COMMON_PAGES, verb patterns)
    route_builder.py   router + archetype detection + RAG hints wiring
    component_emitter.py
    scaffold_generator.py
    readme_writer.py
    deploy_advisor.py
  rag/             corpus.py (80+ static patterns) + retriever.py (stemmed, generic-safe)
  energy/          Poisson/NegBinom energy gate + baseline_v1.json (SHA-locked)
  recall/          parser.py (VaultDoc) + sync.py (recall_vault upsert)
  scrapers/        models.py + writer.py (rag_patterns upsert) + shadcn_scraper.py
  templates/       Jinja (.j2) scaffold templates (8 archetypes)
  contracts/       gev_loop, done_contract, tool_registry
  gates/           g09_frontend_build.py, g12_critical_visual.py
  process/         critical_spotlight.py, visual_proof.py
  db.py            Supabase connection (psycopg2, env: JIB_DATABASE_URL)
runner/            rig_app_studio.py — RIG-mesh glue (monorepo only)
cards/             the 1000x build card
docs/              capability + scraping/data plans
  authored-experience/  Authored Experience doctrine (21 docs)
    README.md            master index + command reference
    00-ROOT-DOCTRINE.md  Prime Directive + Universal Skeleton
    vehicle-cards/       6 output-type doctrines (website/app/process/etc.)
    studio-cards/        3 studio doctrines + operational harnesses (strategy/gtm/linkedin)
    build-cards/         6 build-system doctrines (HED/phronema/perspective-engine/etc.)
    intelligence/        COINVENT theory (conceptual blending math)
.claude/commands/  15 slash commands (/ae, /strategy-run, /gtm-run, /linkedin-run,
                   /build-slice, /phronema-ingest, /perspective-blend, etc.)
tests/             632 tests (all green)
examples/          rig-v1000-mission/ reference mission
```

## Environment

```bash
# Required for Supabase features (RAG corpus, recall vault)
export JIB_DATABASE_URL="postgresql://postgres.<project>:<password>@aws-0-us-east-1.pooler.supabase.com:6543/postgres"

# Copy from example
cp .env.example .env
```

The pipeline runs fully offline without `JIB_DATABASE_URL` — corpus defaults to the 80+ pattern
static floor, Supabase writes are silently skipped.

---

## Handoff — Session State (2026-06-10)

### What was built (overnight session 2026-06-09 → 2026-06-10)

**Phase 36 — Spec Parser v2 (spec_parser.py)**
- 150+ `_COMMON_PAGES` keyword entries covering 15+ app domains
- `_MANAGE_VERB_RE` — verb-pattern extraction: "manage orders", "track donations" → page specs
- Hybrid boundary matching: keywords ≤5 chars use `\bkw\b` regex (prevents "form" → "platform" false match)
- Plural forms for all critical short keywords (grades, routes, menus, etc.)
- Stop-word filter for verb pattern to prevent common-word page generation
- Tests: `tests/test_phase36_spec_parser_v2.py` — 31 tests

**RAG Retriever (retriever.py)**
- `_stem(word)` — lightweight suffix stemmer: handles plurals (drivers→driver), gerunds, derivations
- Generic domain suppression: patterns with `domain="generic"` or `len(keywords) < 2` cannot displace specific domain matches; saved as last-resort fallbacks only

**RAG Corpus Expansion (corpus.py)**
- `healthcare-appointments` keywords updated to patient/doctor/physician/clinic/medical/hospital
- `booking-list` keywords updated to hospitality-specific terms
- Added `food-delivery-orders`, `fleet-vehicles`, `fleet-drivers` datatable patterns

**Route Builder (route_builder.py)**
- `_DATATABLE_KWS` expanded to 60+ resource-type plurals
- Plural noun heuristic: page names ending in 's' with ≥5 chars → datatable archetype

**Phase 37 — Domain Inference (spec_parser.py)**
- `_DOMAIN_SIGNALS` — frozenset keyword maps for 8 domains: healthcare, food_delivery, fleet, lms, hiring, property, gym, crm
- `_DOMAIN_PAGES` — standard page tuples per domain added to scaffold when missing from spec
- `_detect_domain(text)` — scores each domain by signal match count, returns strongest or None
- `_complete_domain_pages(pages, domain)` — adds missing standard pages with stem-normalized dedup (`_norm_name` strips trailing 's')
- Tests: `tests/test_phase37_domain_inference.py` — 28 tests (12 unit + 9 unit + 7 integration)

**100% form_fields Coverage (corpus.py)**
- All 34 datatable patterns now have `form_fields` typed field definitions (was 6/34)
- Powers Add/Edit modal scaffolding across all domains

**Energy Gate**
- `baseline_v1.json` SHA: `87c7c7869f94a36687188bc99a45f878d08714e30bd8f89c757710e9216ec259`

**Total: 632 tests, 0 failures** (1 pre-existing skip: Supabase connectivity in test_recall_vault.py)

### Verified domain resolution

| Domain | Query example | Returns |
|--------|--------------|---------|
| healthcare | "patient portal appointments scheduling" | `appointments` table, patient/doctor/type/date columns |
| food_delivery | "restaurant orders menus drivers" | `orders` table, customer/restaurant/items/driver columns |
| fleet | "trucks drivers routes deliveries" | `drivers` table, fleet columns |
| lms | "courses assignments grades students" | `students` table |
| hiring | "employees candidates job applications" | `candidates` table |
| property_management | "properties tenants leases" | `tenants` table |
| task_management | "task management todo sprints" | `tasks` table |
| ecommerce | "products inventory orders customers" | `products` table |
| crm | "leads deals contacts pipeline" | `contacts` table |

### Next logical improvements

1. **Multi-page RAG**: `retrieve_top_k_hints(k=3)` to return hints for related pages in the same domain, improving scaffold coherence.
2. **Corpus sync to Supabase**: run `python3 -m app_studio.rigapp.cli corpus build --sources static` to sync new patterns to live DB.
3. **Component intelligence**: components are template stubs — wire real design tokens and layout decisions into the emitter.
4. **AI slot execution**: the core is deterministic; wiring an LLM into narrow named slots (copy generation, color token selection) is the next AI-integration tier.

### Branch and GitHub

- Branch: `feat/rig-operating-procedures`
- Remote: `rodgemd1-lgtm/rig-operating-procedures`
- Push: `git push origin feat/rig-operating-procedures`

### Quick verify after any change

```bash
# Regenerate baseline if corpus.py was edited
python3 -c "from app_studio.energy import compute_baseline; import json; b=compute_baseline(); open('app_studio/energy/baseline_v1.json','w').write(json.dumps(b,indent=2)); print('SHA:', b['content_sha256'])"

# Full suite
python3 -m pytest --tb=short -q

# Domain resolution spot check
python3 -c "
from app_studio.rag import retrieve_domain_hints
for label, q, a in [
    ('healthcare', 'patient portal appointments', 'datatable'),
    ('food_delivery', 'restaurant orders drivers', 'datatable'),
    ('fleet', 'trucks drivers routes', 'datatable'),
]:
    h = retrieve_domain_hints(q, archetype=a)
    print(f'{label}: domain={h.get(\"domain\")}, entity={h.get(\"table_entity\")}')
"
```

## Provenance
Extracted 2026-06-02 from `Startup-Intelligence-OS/services/studios/app` (canonical) +
`services/rig_commands/rig_app_studio.py`. The stale `~/Developer/rig-app-studio` copy
was superseded. See `../Startup-Intelligence-OS/docs/assessment/2026-06-02-studio-inventory.md`.
