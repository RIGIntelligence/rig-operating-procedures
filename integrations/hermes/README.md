# Hermes integration — wire the RIG OS into your orchestrator

Ready-to-register hook scripts. Each shells to the real `app_studio.deviate.hooks` functions; the two
that gate (circuit_breaker, adversarial_review, kanban_event) exit **non-zero to BLOCK**, so Hermes can
gate on the exit code. `completion_scorer` and `cron` are non-blocking. No code in `~/.hermes/` is
touched by this repo — you register these yourself (your orchestrator config is yours to edit).

| Script | Lifecycle moment | Gates? | Payload |
|---|---|---|---|
| `circuit_breaker.sh` | pre-integration | exit 1 = BLOCK | `{"features"\|"text", "tier", "mode"}` |
| `completion_scorer.sh` | every packet completion | no (scorecard) | `{"text"\|"features", "tier", "mode"}` |
| `adversarial_review.sh` | tier ≥ published | exit 1 = BLOCK | `{...,"generator","verifier","reviewer","tier"}` |
| `kanban_event.sh` | skill-promotion candidate | exit 1 = don't promote | `{"features"\|"text"}` |
| `cron_recalibrate.sh` | weekly | no | (none) |

## Register (pick the path your Hermes uses)

**A. Hooks directory** — if your Hermes runs executables in `~/.hermes/hooks/`:
```bash
ln -sf ~/rig-app-studio/integrations/hermes/circuit_breaker.sh   ~/.hermes/hooks/pre_integration
ln -sf ~/rig-app-studio/integrations/hermes/completion_scorer.sh ~/.hermes/hooks/on_completion
ln -sf ~/rig-app-studio/integrations/hermes/adversarial_review.sh ~/.hermes/hooks/on_publish
ln -sf ~/rig-app-studio/integrations/hermes/kanban_event.sh      ~/.hermes/hooks/on_promote
```

**B. config.yaml** — if your Hermes references hooks by command, add (adjust keys to your schema):
```yaml
hooks:
  pre_integration: "~/rig-app-studio/integrations/hermes/circuit_breaker.sh {payload}"
  on_completion:   "~/rig-app-studio/integrations/hermes/completion_scorer.sh {payload}"
  on_publish:      "~/rig-app-studio/integrations/hermes/adversarial_review.sh {payload}"
  on_promote:      "~/rig-app-studio/integrations/hermes/kanban_event.sh {payload}"
cron:
  - schedule: "0 21 * * 0"   # weekly
    command:  "~/rig-app-studio/integrations/hermes/cron_recalibrate.sh"
```

**C. Cron directly** (recalibration only):
```bash
( crontab -l 2>/dev/null; echo "0 21 * * 0 ~/rig-app-studio/integrations/hermes/cron_recalibrate.sh" ) | crontab -
```

## Contract (why exit codes are the integration point)
The OS verifies bytes, not authors — so a hook's verdict is the same whoever ran it. `circuit_breaker`
blocks integration when any L3 physics gate fails or composite RIG-L is below the tier floor;
`adversarial_review` blocks when the reviewer isn't independent (Generator≠Verifier≠Reviewer) or the
artifact fails the engines. A gate that can't run reports a distinct status — never a fake green.
