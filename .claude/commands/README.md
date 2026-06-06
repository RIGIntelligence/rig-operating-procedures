# RIG Operating Procedures — Process Control Surface

One slash command per major process. Each is a **thin wrapper**: it loads the process's doctrine
artifact, runs the matching `rigapp` stage, enforces the packet chain (via the v1000 harness), and
prints the next legal action. No logic is duplicated here — the commands call the CLI.

| Command | Process | Runs | Status |
|---|---|---|---|
| `/ultraplan` (≙ `/iqrsqpi`) | IQRSQPI v3 control loop | `rigapp run full` (I→Q⇄R≥3→S→CPS→Q→P→I) | stub (CLI lands Phase 2/6) |
| `/evolve` | EVOLVE loop + SLA | `rigapp evolve route` + per-profile gate SLA | stub |
| `/rig-mission` | Re-anchor: status + next | `rigapp mission status` / `rigapp next` | stub |
| `/rig-critical` | Critical Process Spotlight | `rigapp critical identify` / `prove` | Phase 5 |
| `/rig-question` | GLIM grill-ledger | `rigapp question run` | Phase 6 |
| `/rig-research` | ESC evidence-to-spec | `rigapp research run` | Phase 6 |
| `/rig-spec` | SPECTRA | `rigapp spec build` | Phase 6 |
| `/rig-ux` | FLOWFRAME | `rigapp ux build` | Phase 6 |
| `/rig-plan` | PLANFORGE | `rigapp plan build` | Phase 6 |
| `/rig-test` | VERIFY-UX | `rigapp testplan build` | Phase 6 |
| `/rig-energy` | Deviation/40-engine gate (Calib v2) | `rigapp energy score` | Phase 4 |
| `/rig-proof` | Seal ProofPacket | `rigapp proof seal` / `verify` | Phase 3 |
| `/rig-approve` | Gate-D approval | `rigapp approve` | Phase 3 |
| `/rig-doctor` | Health | `rigapp doctor` | Phase 3 |

Build rule: each command is filled in as its `rigapp` stage lands. Reuse existing global `rig-*`
commands/skills where they map. The global design-flavored `/ultraplan` is NOT repointed by this repo.
