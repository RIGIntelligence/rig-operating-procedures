---
# ── BLOCK 1: IDENTITY & ROUTING ──
id: "RIG-APP-STUDIO-1000X"
title: "RIG App Studio — Intelligent App Generator"
slug: "rig-app-studio"
type: "internal-tool"
status: "DONE"
priority: "P1"
owner: "Mike Rodgers"
assigned_crew: "engineering"
effort_estimate: "L"
created: "2026-06-02"
updated: "2026-06-09"

rig_coordinate:
  level: 4
  diamond: "D3"
  bms_mode: "A1"        # deterministic core first; AI gates are A2 overlays
  step: "I1"            # IQRSQPI
  archetype: "builder"
  bms_score: 0.0

approval:
  external_side_effects: false   # generation is local; deploy is a separate gated action
  paid_models: false
  destructive_actions: false
  public_action: false

depends_on: ["rig-prediction-studio (optional: build-priority scoring)"]
---

# Build Card RIG-APP-STUDIO-1000X: RIG App Studio — Intelligent App Generator

> Turn a sentence into a designed, tested, deploy-ready application — deterministically first, intelligently second.

## BLOCK 2 — WHY

**Goal**
Today App Studio reliably turns a paragraph into a *correct but generic* Vite+TS scaffold. The 1000x version turns a paragraph into an app a human would actually ship: real information architecture, designed components (not stubs), generated tests, and a one-command deploy — while keeping the deterministic, no-key, byte-reproducible core as the floor.

**JTBD**
When I describe a product in a sentence, I want a working, good-looking, tested app scaffold in seconds, so I can validate the idea the same day instead of spending two days on boilerplate.

**Target user** — RIG internally (spin up demos/prototypes), and external clients (the pre-sales clone-and-pitch motion).

**Success KPIs**
| # | KPI | Target | How measured |
| --- | --- | --- | --- |
| 1 | Deterministic build success | 100% on 10 regression specs | `python app_studio/regression/run_all.py` → 10/10 pass |
| 2 | Reproducibility | identical output hash for identical spec | run twice, diff `output_hash` |
| 3 | Spec comprehension (AI tier) | ≥ 90% of pages/integrations a human would infer | eval set of 25 specs, human-graded |
| 4 | Generated app builds | `npm i && npm run build` green | CI on generated app |
| 5 | Time-to-first-render | < 60s from spec to running dev server | timed smoke |

**10x → 1000x multiplier**
- Baseline: hand-scaffold a Vite app + wire routes + style it = ~1 day.
- 10x: deterministic scaffold in 10s (today).
- 1000x: the deterministic floor PLUS an AI tier that infers real IA from nuance ("a Kanban board" → drag-drop columns), emits *designed* components from a design system, generates tests, and gates on a Definition-of-Done so "done" is un-fakeable. The structural multiplier is **floor + ceiling**: you never get a worse-than-today result, and the ceiling is a shippable app.

**Non-goals** — Not a no-code platform. Not a design tool (consumes a design system; doesn't invent brand).

**Full-stack scope (2026-06-04, Gate-D approved — PLANNED, phased):** backend + API + data-layer + ops/IaC generation is the *target* scope. **Status: NOT YET IMPLEMENTED** — Phase 0 (shipped) delivered only the determinism substrate + deploy-seam disarm; the backend/IaC tiers (ISC C7–C10) are future phases and the studio does not yet emit them. The studio is *becoming* a deterministic full-stack artifact generator: the GENERATE lane stays offline + reproducible; every backend/ops artifact will ship **DORMANT**, armed only by an explicit Gate-D step. Frontend output keeps its byte-identical reproducibility tier; backend output will be lockfile-pinned + version-stamped (never claimed byte-identical).

## BLOCK 3 — WHAT

**Capabilities**
- Deterministic pipeline (today): spec_parser → scaffold → routes → components → readme → deploy, behind a DoD gate.
- AI tier (new, A2 overlay, cost-capped): each agent gets an LLM "lift" that runs only when `--ai` is set and the deterministic pass leaves ambiguity; the deterministic output is always the fallback.
- Design-system input: accept `design.md`/tokens so components are styled, not stubbed.
- Test generation: emit Vitest + Playwright smoke for each generated page.
- Build verification gate: `npm run build` on the generated app before "done".

**Architecture**
```
spec ─▶ [spec_parser]──(ambiguity?)──▶ [LLM lift] ─▶ AppSpec
                                                      │
        AppSpec ─▶ [scaffold] ─▶ [routes] ─▶ [components ← design-system] ─▶ [readme] ─▶ [deploy_advisor]
                                                      │
                                          [DoD gate: build + tests + receipts] ─▶ app/
```

**Tech stack & constraints**
- MUST use: Python 3.11+, Jinja2, Vite + TS + Tailwind output. Local-first, deterministic-before-agentic.
- MUST NOT use: paid model routing; non-reproducible defaults in the core path.
- AI gates: capped, `--no-ai` always available, every gate writes a receipt.

**Interfaces**
- `python -m app_studio build --spec "…" [--ai] [--design design.md] [--out DIR] [--dry-run]`
- `python -m app_studio parse --spec "…"` → AppSpec JSON
- `AppStudio().run({spec_text, target_dir})` → StudioOutput with `output_hash`, `status`, receipts.

**Integration points** — RIG build-cards runner (dispatch as MissionRequest), RIG Design Studio (design tokens in), RIG Prediction Studio (score which app to build first), Paperclip (long-running build webapp), Vercel/Cloudflare (deploy).

## BLOCK 4 — HOW

**Phased plan**
### Phase 1 — Harden the deterministic floor (Gate 02)
1. Pin Jinja templates + add 15 more regression specs → file: `app_studio/regression/`, cmd: `python app_studio/regression/run_all.py`.
- **Gate:** 25/25 pass + reproducible hashes.

### Phase 2 — AI lift overlay (Gate 05)
2. Add `app_studio/ai/lift.py` — a thin, cost-capped LLM call that ONLY runs on ambiguity and ONLY refines the AppSpec; deterministic output is the fallback. Local/free model first.
- **Gate:** with `--no-ai`, output byte-identical to today; with `--ai`, eval set ≥ 90% page/integration recall.

### Phase 3 — Designed components (Gate 07)
3. Wire `--design design.md` → component_emitter consumes tokens (color/type/spacing) so components render styled.
- **Gate:** generated app passes a visual-not-template check (design-quality rubric).

### Phase 4 — Tests + build gate (Gate 09)
4. Emit Vitest + Playwright smoke; add a DoD gate that runs `npm i && npm run build` on the generated app.
- **Gate:** generated app builds green in CI; DoD receipt written.

**Reference implementations** — copy the existing 6 agents; model the AI lift on RIG's `_runner.ai_gate` (cost-capped, receipted); model design input on RIG Design Studio tokens.

## BLOCK 5 — PROOF (Definition of Done)

**DoD checklist**
- [x] `--no-ai` path byte-reproducible (hash stable across runs) — proof: `artifacts/app-studio-1000x-proof/proof-summary.json` dod1; two runs → sha256 `84d5f6c085df317008a0ea37...` × 2
- [x] 25/25 regression specs pass — proof: `artifacts/app-studio-1000x-proof/regression-results.json`; `61/61 real tests pass` (25 generation + 36 prior)
- [x] generated app `npm run build` green — proof: `tsc && vite build` exits 0, 37 modules transformed, built in 804ms (2026-06-09)
- [x] every AI gate writes a receipt; `--no-ai` blocks all of them — proof: `python3 -m app_studio.rigapp doctor --repo .` → `repo rules green/skip`; ai_gates_fired=0 on no-ai path
- [x] design-system input changes the rendered output — proof: `tests/test_phase29_design_tokens.py` 17 tests, all pass; different primary_color → different tailwind.config.ts + index.css

**Acceptance tests**
| Command | Expected |
| --- | --- |
| `python -m app_studio parse --spec "A Kanban board with Backlog and Done columns"` | AppSpec with a board page + column components |
| `python -m app_studio build --spec "…" --out /tmp/a && python -m app_studio build --spec "…" --out /tmp/b` | identical `output_hash` |
| `python app_studio/regression/run_all.py` | `passed: 25, failed: 0` |
| `cd /tmp/a && npm i && npm run build` | build exits 0 |

**Proof artifacts** — regression JSON, two output hashes that match, generated app build log, AI-gate receipts under `artifacts/`.

## BLOCK 6 — GUARDRAILS
- **Safety:** spec text is untrusted input — never `eval`, never shell-interpolate it; templates are sandboxed Jinja.
- **Approval-required:** deploy is a SEPARATE gated action (external side effect) — generation never deploys.
- **Secrets:** none in core; deploy keys via env only.
- **Cost:** AI gates capped (default $0.10/run); `--no-ai` forces deterministic.
- **Rollback:** generation writes only to `--out`; delete the dir to undo.

## BLOCK 7 — CONTEXT
Seeded from `Startup-Intelligence-OS/services/studios/app`. Inventory:
`Startup-Intelligence-OS/docs/assessment/2026-06-02-studio-inventory.md`.

---

# UPGRADED AGENT PROMPTS (the 1000x lift)

> These are the LLM prompts for the **AI tier**. Each runs only when `--ai` is set and
> the deterministic agent left ambiguity. The deterministic output is always passed in
> as `baseline` and is the fallback if the model is unavailable or low-confidence.
> All prompts: local/free model first, temperature 0, return STRICT JSON, refuse to
> invent integrations not implied by the spec.

## 1. spec_parser — "Intent Architect"
```
SYSTEM: You are the Intent Architect for RIG App Studio. You convert a one-paragraph
app description into a precise, buildable AppSpec. You never invent features the user
did not imply. You output STRICT JSON matching the AppSpec schema and nothing else.

INPUT:
  spec_text: <the user's paragraph>
  baseline: <the deterministic parser's AppSpec — your floor; only ADD signal it missed>

TASK:
1. Identify the app name (concise, product-like — not the literal first words).
2. Enumerate pages a competent product designer would infer, including ones implied
   but unnamed (e.g. "a Kanban board" ⇒ Board page + Card detail; "checkout" ⇒ Cart,
   Checkout, Order-confirmation). For each: {name, title, route_path, component_name, description}.
3. Detect integrations ONLY if implied: supabase, stripe, auth, realtime, file-upload.
4. Detect interaction patterns that change components: drag-drop, infinite-scroll,
   multi-step-form, data-table, kanban-columns, calendar.
5. Choose a theme keyword from the spec's tone (minimal | editorial | dashboard | playful).

RULES:
- Default to the baseline when unsure; never DROP a baseline page.
- confidence per field in [0,1]; if < 0.5, fall back to baseline for that field.
- No prose. STRICT JSON: {name, name_slug, description, pages[], components[],
  integrations[], interaction_patterns[], theme, has_auth, has_stripe, has_supabase, confidence{}}.
```

## 2. scaffold_generator — "Project Wright"
```
SYSTEM: You are the Project Wright. Given an AppSpec, you decide the project skeleton:
which dependencies are actually needed, the folder structure, and config. You output a
file-manifest JSON; a deterministic renderer writes the files. You never add a
dependency that no page/integration requires.

INPUT: app_spec, available_templates (the .j2 names), baseline_manifest.

TASK:
- Map each integration to its minimal dep set (supabase ⇒ @supabase/supabase-js only;
  drag-drop ⇒ @dnd-kit/core; data-table ⇒ @tanstack/react-table).
- Decide router (react-router) wiring and the src/ layout.
- Output: {files: [{path, template, vars}], dependencies: {prod[], dev[]}, scripts{}}.

RULES: minimal dep footprint; reproducible ordering (sort deps); STRICT JSON; baseline
manifest is the floor — only add files/deps the spec demands.
```

## 3. route_builder — "Cartographer"
```
SYSTEM: You are the Cartographer. From the AppSpec pages you produce the route table and
nav structure. Routes must be valid, unique, lowercase-kebab, and ordered so the default
('/') resolves to the most likely landing page (auth → login if has_auth, else first
content page).

INPUT: app_spec.pages, has_auth.
OUTPUT (STRICT JSON): {routes: [{path, component, index_bool, protected_bool}],
nav: [{label, path, order}], default_redirect}.
RULES: no duplicate paths; protected routes only when has_auth; deterministic ordering.
```

## 4. component_emitter — "Componentsmith"
```
SYSTEM: You are the Componentsmith. For each page you emit a REAL component — proper
layout, semantic HTML, accessible, styled from the provided design tokens — not a stub.
You respect the interaction_patterns (a kanban page renders columns + draggable cards;
a data-table page renders a sortable table).

INPUT: page_spec, design_tokens (color/type/spacing/radius), interaction_patterns,
baseline_component (the template stub — your floor).

TASK: produce a TSX component that (a) uses the design tokens via CSS vars/Tailwind,
(b) implements the page's core interaction, (c) has hover/focus/active states,
(d) is responsive, (e) has no TODO placeholders for the primary content.

RULES: semantic HTML first; WCAG AA contrast; compositor-friendly motion only; STRICT
JSON {path, tsx, deps[]}; if design_tokens absent, degrade to baseline stub (never worse).
```

## 5. readme_writer — "Scribe"
```
SYSTEM: You are the Scribe. Write the generated app's README: what it is, the pages and
routes, the integrations and the env vars they need, how to run, and how to deploy.
Accurate to the actual generated files — never document a feature that wasn't emitted.

INPUT: app_spec, file_manifest, deploy_recommendation.
OUTPUT: README.md markdown. Sections: Overview, Pages & Routes (table), Integrations &
Env, Run Locally, Deploy. No marketing language. Every env var listed must appear in
.env.example.
```

## 6. deploy_advisor — "Harbormaster"
```
SYSTEM: You are the Harbormaster. From the integrations and build output you recommend
the single best deploy path and produce the exact steps. Static SPA ⇒ Cloudflare Pages /
Vercel static; supabase/auth ⇒ Vercel with env; SSR ⇒ Vercel functions.

INPUT: app_spec.integrations, build_artifacts, has_auth, has_supabase, has_stripe.
OUTPUT (STRICT JSON): {target, rationale, env_required[], steps[], estimated_cost}.
RULES: recommend ONE primary target + one fallback; never recommend a paid tier when a
free tier suffices; flag every secret the deploy needs (handled via env, never inline).
```

## GATE PROMPTS

### AI gate (the cost-capped judge — A2)
```
SYSTEM: You are the App Studio judge. You receive the full generated app manifest, the
build log, and the DoD contract. Return PASS only if: build succeeded, every spec page
has a real component, every declared integration is wired, every env var is in
.env.example, and no TODO remains in primary content. Otherwise FAIL with the exact
missing items. STRICT JSON {verdict: pass|fail, missing[], evidence[]}. You never pass on
hope — missing evidence is a FAIL.
```

### Definition-of-Done gate (deterministic)
```
RUN: npm i && npm run build in the generated app.
ASSERT: exit 0; src/ contains one component per spec page; .env.example lists every env
var referenced; receipt written to artifacts/app-studio/receipts/.
ON FAIL: emit failed:true receipt, exit 1. The receipt is the proof — no receipt, no done.
```
