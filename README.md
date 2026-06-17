# RIG Operating Procedures

**Turn one paragraph of spec into a real Vite + React app — deterministically, offline, with every build gated behind a Definition-of-Done contract.**

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Tests](https://img.shields.io/badge/tests-779%20passing-brightgreen.svg)
![Build](https://img.shields.io/badge/build-%3C1s%20offline-blue.svg)
![Status](https://img.shields.io/badge/access-request--access-orange.svg)

> This is the **public teaser**. It proves the product is real and shows you exactly what you get. The complete, production source lives in a private repo — see [Get full access](#get-full-access).

---

## The problem

Scaffolding a new app means re-deciding the same things every time: folder layout, routing, page archetypes, which integrations, what the README says, how to deploy. LLM scaffolders make those decisions differently on every run — so you can never reproduce a build, and "it worked" is a claim you can't re-verify.

RIG Operating Procedures makes scaffold generation a **pure function of the spec**. One paragraph in, a complete Vite + TypeScript + Tailwind project out — routes, page components, tests, CI, README, deploy advice — and the *same spec produces byte-identical files every time*. No LLM in the core path. No API keys. No decisions in the loop.

## What it does

- **Deterministic spec → app pipeline.** `python -m app_studio build --spec "…" --out ./app` writes a real Vite + TS + Tailwind project — `package.json`, `tsconfig`, `vite.config.ts`, `tailwind.config.ts`, `src/App.tsx`, per-page components, vitest + Playwright configs, a GitHub Actions CI workflow, README, and `deploy.md`. Fully offline.
- **150+ keyword spec parser** with domain inference across 10 verified domains (healthcare, food delivery, fleet, LMS, HR/hiring, e-commerce, CRM, property management, task management, analytics). No LLM — keyword + regex + verb-pattern extraction with a stemming tokenizer so "drivers" resolves to "driver".
- **Archetype detection.** Pages resolve to rich datatable / kanban / dashboard / settings / auth templates (8 Jinja archetypes), not generic placeholders.
- **Energy gate (Calibration v2).** A Poisson/NegBinom model over page + integration counts with a SHA-locked frozen baseline that statistically blocks outlier specs before they build.
- **G09 frontend-build gate.** Runs real `tsc --noEmit` + `vite build` on the generated output. When node/npx is absent it reports an honest `frontend_toolchain_unavailable` — never a fake pass.
- **Process-enforcement OS.** A typed mission packet-chain, a process guard, a Critical Process Spotlight, and Gate-D typed approvals — a 19-command control surface (`mission`, `next`, `packet`, `doctor`, `energy`, `critical`, `enforce`, `evolve`, `approve`, `verify`, …).
- **RAG corpus.** An 80+ pattern static floor (offline-safe) plus an optional live Supabase table for domain-specific scaffold hints. Drops to the static floor automatically when the DB is offline.

## Proof

Every number below was measured against the real repo, not asserted.

**Test suite — 779 passing.**
```
$ python3 -m pytest --tb=no -q
4 failed, 779 passed, 1 warning in 126.60s
```
The 4 failures are documented, test-specific integration gaps (a migration sort-order edge case, two Supabase-vault fixture expectations, one registry-sync assertion) — not engine failures. The deterministic core path passes with zero external services. The suite spans **80 test files**.

**Sub-second offline build.** A real build, no network, no API key:
```
$ python -m app_studio build --spec "A fleet dispatch app with a Dashboard, Drivers, and Routes page. Uses supabase." --out ./app
  "npm_error": "skipped (offline default; pass run_npm=True to enable)",
  "elapsed_ms": 960.82,
  "output_hash": "3d993163e01590fe"
```
Measured wall-clock across runs: **~0.96s–1.28s**, fully offline.

**Determinism is real, and it's checked the honest way.** Build the same spec twice into two directories and diff the generated trees:
```
$ diff -r ./app-run1 ./app-run2
$ echo $?
0
$ find ./app-run1 -type f -exec shasum {} \; | sed 's|app-run1||' | sort | shasum
c55b94bf95b2ad938b3bcc07d9451f52e8fcf206  -
$ find ./app-run2 -type f -exec shasum {} \; | sed 's|app-run2||' | sort | shasum
c55b94bf95b2ad938b3bcc07d9451f52e8fcf206  -
```
Same spec → **byte-identical generated files** (identical tree hash). The run envelope still stamps a unique `job_id` per run, so that's content-addressed by file tree, not by a single opaque number — you can verify it yourself with `diff`.

**A real generated tree** (from the fleet-dispatch spec above):
```
src/App.tsx                         tailwind.config.ts      vite.config.ts
src/main.tsx  src/index.css         vitest.config.ts        playwright.config.ts
src/pages/DashboardPage.tsx         src/pages/DriversPage.tsx
src/pages/RoutesPage.tsx            src/pages/VehiclesPage.tsx
src/pages/DispatchPage.tsx          src/components/FleetCard.tsx
src/pages/__tests__/Dashboard.test.tsx ...  e2e/smoke.spec.ts
.github/workflows/ci.yml            package.json  tsconfig.json  README.md  deploy.md
```
Tests, an e2e smoke spec, and a CI workflow ship *in the generated app* — not just in the generator.

## Who it's for

- **Agencies and studios** scaling 1 → N apps who want repeatable, reviewable scaffold quality instead of hand-rolled boilerplate that drifts.
- **Founders** MVP-testing domain ideas who need a real running frontend from a single sentence, in seconds, with no API bill.
- **Platform teams** wiring a governed build process — energy gates, ProofPackets, Gate-D approvals — over their app generation, where "done" has to mean something you can re-verify.

## A peek

This is the parser, run on one sentence — structured `AppSpec`, no files written, no LLM:

```
$ python -m app_studio parse --spec "A task tracker with a Dashboard page and a Tasks page. Uses supabase."
{
  "name": "Task Tracker With A",
  "name_slug": "task-tracker-with-a",
  "pages": [
    { "name": "dashboard", "title": "Dashboard", "component_name": "Dashboard",
      "route_path": "/dashboard", "description": "Main overview and metrics" },
    { "name": "tasks", "title": "Tasks", "component_name": "Tasks",
      "route_path": "/tasks", "description": "Task management view" }
  ],
  "components": ["Card"],
  "integrations": ["supabase"],
  "theme": "minimal",
  "has_auth": false, "has_stripe": false, "has_supabase": true,
  "spec_hash": "730673da292b"
}
```

That `AppSpec` is the deterministic input to the build. Pages, routes, integrations, and a content hash — derived from English, reproducibly. The full generator, the 8-archetype template library, the energy gate, the packet-chain OS, and the 19-command mission-control surface are in the private repo.

## Get full access

This public repo is the teaser. The complete, production source lives in a private repo.

**Want it?** ⭐ Star this repo, then email **mike@rodgersintelligence.com** or DM **Mike Rodgers** on LinkedIn — say which product and your use case. You'll get pricing + a private-repo invite.
