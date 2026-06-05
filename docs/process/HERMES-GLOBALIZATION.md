# RIG Build Doctrines — Hermes Globalization Manifest

**Date:** 2026-06-05
**Status:** Globalized for Hermes. This manifest documents the
installation so the repo (source of truth for the doctrine content)
stays in sync with the Hermes install (where the doctrines are
loadable as skills).

## Source of truth

The 9 doctrine markdown files live in this repo at
`docs/process/`:

- `ADVERSARIAL-VERIFICATION.md`
- `DETERMINISTIC-BEFORE-AGENTIC.md`
- `GATE-D.md`
- `INTENT.md` (project-specific — RIG App Studio intent)
- `IQRSQPI-ENGINEERING.md`
- `PHASE-DISCIPLINE.md`
- `PROOF-OR-IT-DIDNT-HAPPEN.md`
- `REPRODUCIBILITY-AND-PINNING.md`
- `RIG-BUILD-METHOD.md` (umbrella)

These are the canonical doctrine content. Edit them in this repo and
the globalized forms in `~/.hermes/` need to be re-installed.

## Globalized form (Hermes install)

The doctrines are now **8 loadable SKILL.md files** at:

```
~/.hermes/skills/rig/
├── rig-build-doctrines/SKILL.md         # umbrella (loads the 7 below)
├── rig-iqrsqpi-engineering/SKILL.md     # the build-track spine
├── rig-proof-gates/SKILL.md             # PROOF-OR-IT-DIDNT-HAPPEN
├── rig-adversarial-verification/SKILL.md # plant-failure
├── rig-deterministic-generator/SKILL.md # Z0 no-AI zone
├── rig-gate-d/SKILL.md                  # outward action approval
├── rig-reproducibility/SKILL.md         # tiers, pins, digests
└── rig-phase-discipline/SKILL.md        # dependency order, decisions log
```

The doctrine markdown is also installed (symlinked) at:

```
~/.hermes/doctrines/rig-build/process/*.md
~/.hermes/doctrines/rig-build/doctrines/*.md   # symlinks → process/
~/.hermes/doctrines/rig-build/README.md         # installation record
```

A short global rule auto-fires on any RIG build / engineering /
full-stack prompt:

```
~/.hermes/rules/rig-build-doctrine.md
```

The rule points to the umbrella + each doctrine by exact path. It
fires on trigger phrases like "build", "ship", "deploy", "RIG build",
"engineering method", etc. Pair with the existing `rig-iqrsqpi`
skill (design track) for GTM / strategy / positioning work.

## What the global rule does NOT do

- It does **not** auto-modify this repo or any other repo.
- It does **not** install per-profile — only the default Hermes
  profile is wired. Other profiles (e.g. `~/.hermes/profiles/<x>/`)
  need their own install run.
- It does **not** sync to fleet nodes. Use the rig-sync-48gb.sh
  pattern (or equivalent) to propagate.

## Verification

Per the doctrines themselves, the install passed:

- `rig-proof-gates` — 8/8 skills have valid frontmatter, sizes 7.3 –
  13.4 KB, descriptions ≤ 1024 chars
- `rig-adversarial-verification` — 5/5 plant-failure tests caught
  (non-vacuous validator)
- `rig-reproducibility` — no real secrets / API keys / loose pins /
  wall-clock stamps in any skill body
- `rig-deterministic-generator` — skills are pure static markdown
- `rig-gate-d` — zero outward actions during install
- `rig-phase-discipline` — built in dependency order:
  umbrella → spine → foundational (proof+adversarial) → operational
  (deterministic+gate-d+reproducibility+phase-discipline)

## Re-install procedure

If the doctrine markdown in `docs/process/` is updated:

1. Copy the updated .md to `~/.hermes/doctrines/rig-build/process/`
2. Refresh the symlinks in `~/.hermes/doctrines/rig-build/doctrines/`
3. If the change is structural (new doctrine, new umbrella):
   - Add a new `rig-<doctrine>/SKILL.md` to `~/.hermes/skills/rig/`
   - Update `~/.hermes/rules/rig-build-doctrine.md`
   - Update the umbrella `rig-build-doctrines/SKILL.md`
4. Verify with the rig-proof-gates + rig-adversarial-verification
   pattern (paste-the-command-and-exit-code)

## Related

- `docs/process/RIG-BUILD-METHOD.md` — the umbrella doctrine
- `docs/process/IQRSQPI-ENGINEERING.md` — the spine
- `~/.hermes/jake/GATES.md` — Jake PAI 13-gate app compiler
  (orthogonal; this manifest is the doctrine layer, Jake's gates are
  the readiness gauntlet)
- `~/.hermes/skills/rig-vibecode-framework/SKILL.md` — MANDATORY
  RIG-repo operating framework (lives below the doctrine layer)
- `~/.hermes/skills/rig-operator-doctrine/SKILL.md` — master RIG
  operator doctrine (lives above the build-doctrine layer)
- `~/.claude/rules/rig-build-doctrine.md` — Claude Code global rule
  (same content, different framework)
