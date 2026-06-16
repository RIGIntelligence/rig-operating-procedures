<div align="center">

# RIG Operating Procedures

**A governed process / enforcement OS for AI-built software — with a deterministic spec→app generator at its core.**

Describe an app in a paragraph and get a real, building project back — *byte-identical every time, no API keys, no LLM on the core path* — then run it through a typed packet chain, Calibration-v2 energy gates, and a Gate-D human approval before anything ships.

[![CI](https://github.com/rodgemd1-lgtm/rig-operating-procedures/actions/workflows/ci.yml/badge.svg)](https://github.com/rodgemd1-lgtm/rig-operating-procedures/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)](pyproject.toml)
[![Tests](https://img.shields.io/badge/tests-369%20passing-brightgreen.svg)](tests/)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

</div>

---

## Why this exists

Most "AI builds your app" tools are non-deterministic black boxes: run them twice, get two different
things, and you can't prove what shipped or why. RIG Operating Procedures takes the opposite stance —
**proof over assertion**. The generator is offline and deterministic; AI fills only narrow, named
slots; and nothing outward-facing happens without an explicit typed approval.

It's two layers in one repo:

1. **The generator** (`app_studio`) — a deterministic pipeline that turns a one-paragraph spec into a
   real Vite + TypeScript + Tailwind project. Same input → same `output_hash`, every time.
2. **The process OS** (`rigapp`) — a governed control surface that wraps any build in a typed
   **packet chain**, **energy gates**, **40-engine quality scoring**, and a **Gate-D** human approval
   for anything irreversible.

## Quickstart

Requires **Python ≥ 3.11**.

```bash
git clone https://github.com/rodgemd1-lgtm/rig-operating-procedures.git
cd rig-operating-procedures
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e .
```

Generate a real, building app from one sentence:

```bash
app_studio build \
  --spec "A task tracker with a Dashboard page and a Tasks page. Uses supabase." \
  --out ./generated/tasktracker
```

You get a complete scaffold — `package.json`, `tsconfig`, `vite.config.ts`, `tailwind.config.ts`,
`src/App.tsx`, pages, components, a README and `deploy.md` — plus a JSON receipt with a stable
`output_hash` (run it again and the hash matches). Plan without writing anything via `--dry-run`,
or inspect the parsed spec with `app_studio parse --spec "…"`.

Check the enforcement OS is healthy:

```bash
rigapp doctor      # → {"ok": true, ...}  rules load, packet spine imports, doctrine lints
```

## How it works

**The deterministic generator** — six agents wired through a Studio contract, no LLM on this path:

```
spec_text ─▶ spec_parser ─▶ scaffold_generator ─▶ route_builder ─▶ component_emitter ─▶ readme_writer ─▶ deploy_advisor ─▶ DoD gate ─▶ app/
```

**The governance chain** — every mission advances through a typed packet chain; no packet may be
skipped and no later packet may invent a fact an earlier one didn't establish:

```
Intent ─▶ Question Ledger ─▶ Research ─▶ Spec ─▶ UX Workflow ─▶ Plan ─▶ Test Plan ─▶ EVOLVE Route ─▶ ProofPacket ─▶ DoneContract
```

- **Energy gates (Calibration-v2)** — honest tail-probability cutoffs at Q1–Q4, never a fake sigma.
- **Gate-D** — deploy / publish / send / migrate / destructive actions require a typed
  `APPROVE <missionId>`. Outward artifacts ship **DORMANT**; there is no `--yes` bypass.
- **Deviate engine** — a 40-engine quality gate scores artifacts against a frozen, reproducible
  baseline corpus (built deterministically from real generic-text exemplars).

## CLI reference

| Command | What it does |
|---|---|
| `app_studio build` | Generate a Vite+TS scaffold from a spec |
| `app_studio parse` | Parse a spec into a structured `AppSpec` (no side effects) |
| `app_studio arm` / `disarm` / `arm-status` | Gate-D arm control for operate targets |
| `rigapp doctor` | Enforcement-OS health check |
| `rigapp mission` / `next` / `packet` | Create/inspect a mission; next legal stage; seal/verify packets |
| `rigapp energy` / `critical` / `deviate` | Energy gate · critical-process spotlight · 40-engine quality gate |
| `rigapp enforce` / `verify` / `approve` | Run all gates → one verdict · chain verification · grant a Gate-D approval |

Run any command with `--help` for full options.

## What works (verified)

- ✅ End-to-end deterministic generation — `app_studio build` produces a real, byte-stable Vite+TS app.
- ✅ **369 tests passing** on Python 3.11 and 3.12 (`pytest -q`); `ruff check .` clean.
- ✅ Frozen baseline corpus ships in the wheel, so an installed build is byte-identical to source.
- ✅ G09 frontend-build gate runs real `tsc --noEmit` + `vite build` on generated output, blocking;
  honest `frontend_toolchain_unavailable` when the toolchain is absent — never a fake pass.
- ✅ Gate-D arming + typed approval; no outbound action without it.

## Known limitations (honest)

- The spec parser is keyword/regex, not LLM — it won't infer nuance ("a Kanban board" ≠ drag-drop columns).
- Generated components are template stubs, not designed UI; no live design-system/token input yet.
- The AI judge + Hermes-swarm dispatch in `runner/` are monorepo glue, not standalone (see below).
- No test/E2E generation for the produced app yet.

## Project layout

```
app_studio/        importable package
  agents/          the 6 deterministic generator agents
  templates/       Jinja (.j2) scaffold templates (94 files)
  contracts/       packet contracts, done-contract, tool registry
  deviate/         40-engine quality gate + frozen baseline corpus
  energy/          Calibration-v2 energy gates
  gates/           G-gates (frontend build, file boundary, self-verify, …)
  persona/         persona subsystem
  rigapp/          mission-control CLI
docs/              process doctrine + IQRSQPI reference
examples/          runnable example missions
tests/             369 tests
```

## Contributing

PRs welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). The bar is **proof over assertion**: every
change ships with the command output that shows it works, and every fix gets a test. Security reports:
[SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © 2026 Mike Rodgers / Rodgers Intelligence Group
