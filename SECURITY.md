# Security Policy

## Supported versions

The latest release on the `main` branch is supported.

## Reporting a vulnerability

Please **do not** open a public issue for security reports.

Email **mike@rodgersintelligence.com** with:

- a description of the issue and its impact,
- the exact steps / command to reproduce,
- the affected version or commit.

You'll get an acknowledgement within 3 business days and a remediation timeline after triage.

## Scope notes

- The core `app_studio build` pipeline runs **offline with no API keys** — it makes no network
  or LLM calls. Secrets are only relevant to the optional deploy/integration advisors.
- Generated apps and outward/irreversible operations ship **DORMANT** and require an explicit
  typed Gate-D approval to arm (`rigapp approve`); there is no `--yes` bypass.
- Secrets are read by reference (env / `.env`, git-ignored) and are never committed. `.env` and
  key material are excluded via `.gitignore`.
