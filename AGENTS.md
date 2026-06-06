# AGENTS.md — RIG Operating Procedures

This repo is **RIG Operating Procedures**: a governed app generator + process/enforcement OS. The RIG
packet chain is the only executable path. Any agent (Claude Code, Hermes, Codex, Aider) works here under
the boot protocol below.

## Boot protocol (run before acting)
1. Read the locked Goal Card: `northstar status` (or `.northstar/goal.json`). Obey it; it overrides
   local task momentum.
2. Load doctrine: `docs/process/RIG-APP-STUDIO-V1000-OPERATING-DOCTRINE.md` (root law + hard blocks),
   `docs/process/IQRSQPI-V3.md` (the control loop), and the decision record
   `docs/process/DECISION-2026-06-06-full-cathedral.md`.
3. If working a mission: load its `mission.yaml`, run `rigapp next` (once Phase 2 lands), and **state
   the allowed + blocked actions before any tool call.** Acting on a blocked action is a violation.
4. Verify before claiming done: `northstar verify -- <test cmd>`; never report a green you didn't run.

## Hard rules
- **No packet skipped; no fact invented** a prior packet didn't establish (v1000 harness enforces).
- **Triple Q/R grill-loop ≥3 cycles** before Spec; ledger DRY or explicitly escalated.
- **Energy gates are Calibration-v2 honest** (tail-probability / hard cutoffs), never fake sigma.
- **Proof, not assertion**; every gate adversarially red-proven (goes RED on a planted failure).
- **Gate-D**: deploy / remote upload / external send / migration / secret move / payment / destructive
  delete require a typed approval bound to the mission id. No `--yes` path.
- **Local/LAN first** for RIG nodes; Tailscale is backup only unless the DoneContract approves it.

## Control surface
Each major process has a slash command in `.claude/commands/` that loads its doctrine and runs its
`rigapp` stage: `/ultraplan` (IQRSQPI v3), `/evolve` (EVOLVE loop + SLA), `/rig-critical`, and one per
engine. Re-anchor any time with `/rig-mission`.
