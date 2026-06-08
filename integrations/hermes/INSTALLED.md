# What's wired (Claude + Hermes) — 2026-06-08

Done by `put this in place for claude and hermes now`. All reversible.

## Claude Code (global)
- 5 OS slash commands copied to `~/.claude/commands/`: `/rig-enforce` `/rig-process`
  `/rig-score-text` `/rig-outcome` `/rig-evolve-pipeline`. Work in ANY session.
- `rigapp` was already installed globally; `AGENTS.md` already auto-loads the boot protocol in-repo.

## Hermes
- **Gateway scorer hook** → `~/.hermes/hooks/rig-op-scorer/` (HOOK.yaml + handler.py, mirrored here in
  `gateway-hook/`). On `agent:end` it DES-scores the response (deterministic) → `scores.jsonl`, flags
  generic output (RIG-L < 3). Observer, non-blocking, auto-loaded by the gateway. Verified on synthetic
  contexts (strong → RIG-L 6.59 pass).
- **Weekly recalibration cron** → created via `hermes cron create "0 21 * * 0" --name "RIG OP — weekly
  DES recalibration" --script rig-op-des-recal.sh --no-agent --workdir ~/rig-app-studio` (job
  `911cc7e976ee`; wrapper at `~/.hermes/scripts/rig-op-des-recal.sh` → `cron_recalibrate.sh`). Verified
  Hermes triggers it. Backups: `~/.hermes/{config.yaml,cron/jobs.json}.bak.rig-op-*`.

## Optional (you run if you want tool-level gating)
The shell scripts in this dir (circuit_breaker / adversarial_review / kanban_event) gate by EXIT CODE
for explicit mission-lifecycle use. Hermes's `hooks:` block is tool-level (pre_tool_call/post_tool_call);
register there only if you want a per-tool gate — see README.md.

## Reverse
- Claude: `rm ~/.claude/commands/rig-{enforce,process,score-text,outcome,evolve-pipeline}.md`
- Hermes hook: `rm -rf ~/.hermes/hooks/rig-op-scorer`
- Hermes cron: `hermes cron remove 911cc7e976ee`
