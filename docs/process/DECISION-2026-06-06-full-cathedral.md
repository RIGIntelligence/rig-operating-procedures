# Decision — Build the full RIG Operating Procedures OS (override the same-day triage)

**Date:** 2026-06-06 · **Decider:** Mike (operator), explicit · **Status:** active · **Reversible:** yes (phased, gated)

## Decision
Build the **full** RIG Operating Procedures process/enforcement OS on top of the existing
`rig-app-studio` generator: typed packet contracts, mission state, process guard, **Calibration-v2
energy gates** (ported from `rig-deviator` / `rig-deviate-engines`), a **per-process slash-command
control surface**, and the **Critical Process Spotlight** with visual proof.

This **overrides** the stance in [`RIG-PROCESS-ADOPTION-TRIAGE.md`](./RIG-PROCESS-ADOPTION-TRIAGE.md)
("minimal artifacts + doctrine — do not build the process cathedral"). That triage is hereby marked
superseded for the energy/engine/enforcement scope.

## Why the triage was overridden (what changed)
The triage judged the **markdown cards** and reasonably flagged the energy/40-engine/sigma layer as
theater. Two of its three objections are now answerable:
1. **"40 engines = metaphors with no formulas / cargo-cult."** The repos `rodgemd1-lgtm/rig-deviator`
   and `rig-deviate-engines` contain **real engine code, a working scorer, and non-vacuous tests** —
   the objection was about the prose, not the code.
2. **"±20σ/±30σ sigma bands = arbitrary."** The new **JEPA Energy Gate Calibration v2** card replaces
   MAD-Z/sigma with **statistically honest scoring** (Poisson/NegBinom upper-tail probability, Qn,
   honest hard cutoffs, equal weights + max-score, frozen versioned baseline). The arbitrary-sigma
   objection is resolved by construction.
3. **"588-cell lattice = decorative, no algorithm."** **Retained as out-of-scope** — no algorithm
   exists in any card or repo. Build only if a spec is provided. (Honest, not triage-imposition.)

## Discipline carried over from the triage (we keep the good parts)
- **Extend, don't rebuild.** ~70% already exists (`rig_v1000_rules.json` + `rig_v1000_harness.py` +
  the v1000 operating doctrine + `planforge/energy.py`). The new work extends that pack; it does not
  fork a parallel packet system.
- **No theater.** Energy uses Calibration v2 honest stats. Every gate is adversarially red-proven
  (plant a failure → confirm RED → keep as a standing regression). Engines with no formula even in the
  repos are flagged, never faked.

## Scope
Build per the locked Goal Card (`.northstar/goal.json`) and the program plan, phased and gated.
**Out of scope:** remote upload/deploy/external sends; global rollout to other repos; repointing the
global `/ultraplan`; rolling-window energy recalibration (frozen baseline only); 588-cell lattice.
