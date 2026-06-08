# RIG Operating Procedures — Command Reference

One enforcement core (`rigapp` CLI + `app_studio` library); the slash commands and Hermes hooks wrap
it. Install once: `cd ~/rig-app-studio && pip install -e .`. Every verb is `python3 -m app_studio.rigapp <verb>`
(or `rigapp <verb>` after install). Exit 0 = pass · 1 = a gate failed · 2 = refused (bad input / guard denied).

## Mission lifecycle
| Verb | Does |
|---|---|
| `mission new --dir D --id ID --objective T` | create a mission (writes `mission.json`) |
| `mission status --dir D` | derived state: sealed stages, next action, chain ok |
| `next --dir D` | the single next legal action |
| `packet seal --dir D --file P.json` | guard-checked, append-only, hash-chained seal |
| `packet verify --dir D` | verify_chain + v1000 harness |
| `run full --dir D [--serve URL]` | drive the IQRSQPI v3 loop to a (visually) verified seal |

## Enforcement (the executable path)
| Verb | Does |
|---|---|
| `enforce --dir D` | **run EVERY applicable gate over a mission → one verdict** (chain·harness·doctrine·self_verify·governance·energy_plan) |
| `doctrine lint --dir D` | doctrine linter (D1-D8 chain legality) |
| `verify boundaries --spec S.json` | g10 file-boundary (changed⊆allowed, no secrets, chunk-mapped) |
| `process check --route R --packet P...` | g13 P1 governance (presence + completeness) |
| `process required --route R` | governance packets a route requires |
| `approve --dir D --phrase "APPROVE <id>"` | Gate-D typed approval |
| `doctor [--repo .]` | enforcement-OS health check |

## EVOLVE (build-time)
| Verb | Does |
|---|---|
| `evolve route --signals S.json` | resolve B1-B4/hotfix profile + gate-set from build energy |
| `evolve pipeline --profile P` | the V1-V4/hotfix descriptor (spine + weights + gates) |

## Energy & quality
| Verb | Does |
|---|---|
| `energy score --count k=N ...` | Calibration-v2 count gate vs the frozen baseline |
| `energy plan --plan P.json` | PLANFORGE bridge: a real PlanPacket → structural E_plan + counts |
| `energy baseline` | show the frozen versioned baseline |
| `deviate engines` | the canonical 40-engine roster by layer |
| `deviate score --features M.json --tier T --mode M` | DES over a feature map |
| `deviate score-text --file F [--mode] [--tier]` | **DES over raw TEXT** (deterministic extraction) |
| `deviate amplify --evidence E.json --tier T` | DES² 5-amplifier overlay |
| `deviate hook <name> [--payload P.json]` | run a Hermes hook (completion_scorer/circuit_breaker/…) |
| `critical identify` / `critical prove` | Critical Process Spotlight (identify + visual-proof seal) |

## Ops
| Verb | Does |
|---|---|
| `replay create\|list\|run` | failure→regression fixtures (live re-run on the real gate) |
| `prompt validate\|promote\|rollback` | PromptOps registry |
| `metrics [--mission D...] [--longitudinal]` | adherence dashboard / longitudinal rates |
| `backup create\|verify\|restore [--force]` | OS-state backup; restore is dry-run unless `--force` |

## The one mental model
`I1 Intent → Q⇄R grill(≥3) → S Spec → CPS(3-5 critical) → Q energy → P Proof → I2`. A unit of work is a
*mission* — typed packets sealed in order, hash-chained, gated. Nothing "done" without a sealed
ProofPacket. Two quality domains, never substituted: `energy` (skewed counts, Poisson/NegBinom) and
`deviate` (bounded quality, 40-engine Robust-MAD-Z vs a real generic corpus). Outward actions need a
typed `APPROVE <missionId>` (Gate-D). A gate that can't run reports a DISTINCT unavailable status —
never a fake green.

## Worked example: the golden mission
```bash
python3 -c "from app_studio.process.iqrsqpi import run_loop; run_loop('examples/golden-mission')"
python3 -m app_studio.rigapp enforce --dir examples/golden-mission   # every gate PASS
```
