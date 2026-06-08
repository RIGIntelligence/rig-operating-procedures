# CI process gate — activation

`rig_process_gate.workflow.yml` is the GitHub Actions workflow for the RIG process gate
(runs the unit suite + non-vacuity, the generator regression, `rigapp doctor`, and the
per-mission `scripts/ci_process_gate.py`).

It lives here, not in `.github/workflows/`, because the agent's OAuth token lacks the GitHub
`workflow` scope to create files under `.github/workflows/`. To activate it, a maintainer with a
`workflow`-scoped credential copies it into place:

```bash
mkdir -p .github/workflows
git mv ci/rig_process_gate.workflow.yml .github/workflows/rig_process_gate.yml
git commit -m "ci: activate RIG process gate workflow" && git push
```

The gate logic itself (`scripts/ci_process_gate.py`) is fully runnable now, locally and in CI.
