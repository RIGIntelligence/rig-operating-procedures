# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- **Deterministic corpus path**: `CORPUS_PATH` was CWD-relative and broke from any other working
  directory or an installed wheel. It now resolves package-relative + absolute, with an optional
  `RIG_CORPUS_PATH` override.
- **Test pollution**: the Hermes cron test rewrote the git-tracked baseline corpus, dirtying the
  tree and making the corpus-determinism test flaky under full-suite ordering. The recal is now
  sandboxed to a temp file; the tracked baseline is never written by the test suite.
- Hermes integration scripts honor `${PYTHON:-python3}` so they run on the installed interpreter
  (the package requires ≥ 3.11) instead of an arbitrary system `python3`.
- Removed a hardcoded absolute path that leaked a local username in `runner/`.

### Added
- Continuous integration (GitHub Actions): ruff lint, pytest on Python 3.11 + 3.12, wheel build,
  and a check that the frozen corpus actually ships in the wheel.
- Optional dependency extras: `gates` (fastapi + alembic), `browser` (playwright), `dev`, `all`.
- `LICENSE` (MIT), `CONTRIBUTING.md`, `SECURITY.md`, issue/PR templates.
- Ruff + pytest configuration in `pyproject.toml`.

### Changed
- Declared the previously-undeclared **PyYAML** runtime dependency (the persona subsystem imports
  it; a fresh install used to break).
- Package data now ships the deviate baselines and persona data so an installed wheel generates
  byte-identically to a source checkout.
- Relicensed from Proprietary to **MIT**; distribution renamed `rig-app-studio` →
  `rig-operating-procedures` (import package remains `app_studio`; the `rigapp` CLI is unchanged).
