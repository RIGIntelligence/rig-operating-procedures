# Lane B — Local Worker launchd descriptor

`com.rig.agentforge.localworker.plist` is an **emitted descriptor**, not an
installed job. This repo **never** loads it. Installing it is a manual, human,
**Gate-D** action.

## What it is

The Lane B scheduler for the corpus job runner. It runs the deterministic
`scrape → stage → promote` engine (`app_studio/corpus/job_runner.py`) on a cadence
to index the **private local clones** into the corpus. Lane B exists because
restricted/private content is processed **where it lives** and never syncs to
hosted Supabase. `rig-secrets` and `RIG-Vault` are hard-excluded before any read.

It honors `corpus_sources.kill_switch` and `cost_cap` exactly like Lane A, and
writes `scrape_runs` rows with **read-back** counts.

## What it is NOT

- It is **not loaded** by any script, hook, or CI in this repo.
- It does **not** self-activate. `RunAtLoad` is `false`.
- It contains **no secrets**. The DSN is provided by reference via an env file
  (`RIG_ENV_FILE`), created by the installer outside the repo with `chmod 600`.

## Install (human, Gate-D — do NOT run unattended)

These steps are documented for the operator; **none of them run automatically**.

1. Fill the `REPLACE_ME` placeholders in the plist with the real repo path,
   interpreter, log paths, and env-file path.
2. Create the referenced env file (`~/.config/rig/localworker.env`, `chmod 600`)
   holding `JIB_DATABASE_URL=...` — never inline the DSN in the plist.
3. Copy the descriptor into the LaunchAgents directory:
   ```sh
   cp com.rig.agentforge.localworker.plist ~/Library/LaunchAgents/
   ```
4. Load it (Gate-D — this is the activation step, performed only after typed
   `APPROVE <missionId>`):
   ```sh
   launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.rig.agentforge.localworker.plist
   ```
5. Verify it is registered (no run yet — `RunAtLoad` is false):
   ```sh
   launchctl print gui/$(id -u)/com.rig.agentforge.localworker
   ```

## Uninstall

```sh
launchctl bootout gui/$(id -u)/com.rig.agentforge.localworker
rm ~/Library/LaunchAgents/com.rig.agentforge.localworker.plist
```

## Kill switch

To stop Lane B without uninstalling: set
`corpus_sources.kill_switch = TRUE` for the worker's source(s). The runner polls
it mid-run and halts, writing `status='killed'`. Re-enable by setting it back to
`FALSE`. The launchd job can keep its schedule; a kill-switched source is a cheap
no-op tick.
