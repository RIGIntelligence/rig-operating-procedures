# Contributing

Thanks for your interest in RIG Operating Procedures. This project values **proof over
assertion**: every change ships with the command output that shows it works.

## Development setup

Requires **Python ≥ 3.11**.

```bash
git clone https://github.com/rodgemd1-lgtm/rig-operating-procedures.git
cd rig-operating-procedures
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"        # core + test/lint toolchain
# optional extras:
#   pip install -e ".[gates]"    # fastapi + alembic for the live build gates
#   pip install -e ".[browser]"  # playwright for visual-proof capture
#   pip install -e ".[all]"      # everything
```

## Before you open a PR

Run the same checks CI runs — they must be green:

```bash
ruff check .       # lint
pytest -q          # full test suite (369 tests)
python -m build    # package builds; wheel ships the frozen corpus + templates
```

## Ground rules

- **Tests never write to tracked files.** If a test needs to exercise something that writes
  the corpus, sandbox it with the `RIG_CORPUS_PATH` env var (see `tests/test_phase25_hermes_hooks.py`).
- **The generator core stays deterministic.** No network or LLM calls on the core
  `app_studio build` path — it must produce byte-identical output for the same input.
- **Add a test for every fix.** A regression without a failing-then-passing test isn't done.
- **Conventional commits**: `type(scope): summary` (`feat`, `fix`, `style`, `docs`, `test`, `chore`).

## Reporting bugs / requesting features

Use the issue templates under `.github/ISSUE_TEMPLATE/`. Include the exact command you ran and
its full output.
