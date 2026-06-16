## What & why

What does this change and why?

## Proof (required)

Paste the command output that shows it works:

```text
$ ruff check .
$ pytest -q
```

## Checklist

- [ ] `ruff check .` is clean
- [ ] `pytest -q` passes
- [ ] Added/updated a test for the change (a fix has a failing-then-passing test)
- [ ] No test writes to a git-tracked file
- [ ] Core `app_studio build` path stays deterministic (no network/LLM on the core path)
- [ ] `CHANGELOG.md` updated under `[Unreleased]`
