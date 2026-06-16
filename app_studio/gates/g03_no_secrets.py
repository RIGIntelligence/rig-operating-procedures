"""g03_no_secrets — enforced secrets contract (KPI item 9, 04 §2 G09).

Content-bound. Two real assertions over the generated server tree:
  1. .env.example is KEYS-ONLY: every non-comment line has an EMPTY right-hand side
     (a non-empty RHS would be a leaked secret VALUE in source).
  2. No high-entropy secret LITERAL is assigned in any generated .py / config file.
     We scan for the obvious leak shapes: an assignment to a *_KEY / *_SECRET /
     *_TOKEN / *_PASSWORD name with a non-empty quoted string literal, and known
     credential-URL shapes carrying an embedded password.

A planted secret literal makes this gate RED (non-vacuous).
"""
from __future__ import annotations

import re

from ..proof import STATUS_FAIL, STATUS_PASS, STATUS_SKIP, GateResult, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G03.no-secrets"
GATE_VERSION = "1.0.0"

# An assignment to a secret-shaped name with a NON-empty quoted literal.
_SECRET_ASSIGN = re.compile(
    r'(?i)\b([A-Z0-9_]*(?:SECRET|PASSWORD|API[_]?KEY|TOKEN|PRIVATE[_]?KEY))\b'
    r'\s*[:=]\s*["\']([^"\']+)["\']'
)
# Empty/placeholder RHS values that are NOT real secrets (allowed in source).
_ALLOWED_PLACEHOLDERS = {"", "changeme", "your-secret-here", "xxx", "<secret>"}

# A postgres URL carrying a non-trivial embedded password is a leaked credential.
# The generated default DSN uses postgres:postgres@localhost (a well-known local
# dev default) which is allowed; anything else with a password is flagged.
_DB_URL_CRED = re.compile(r'postgres(?:ql)?://([^:@/\s]+):([^@/\s]+)@')
_ALLOWED_DB_CREDS = {("postgres", "postgres")}


def _scan_env_example(text: str) -> list[str]:
    offenses: list[str] = []
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if "=" not in s:
            offenses.append(f".env.example:{i}: malformed line (no '=')")
            continue
        key, _, value = s.partition("=")
        if value.strip() != "":
            offenses.append(f".env.example:{i}: non-empty RHS for {key.strip()} (leaked value)")
        if not key.strip():
            offenses.append(f".env.example:{i}: empty key")
    return offenses


def _scan_source(rel: str, text: str) -> list[str]:
    offenses: list[str] = []
    for m in _SECRET_ASSIGN.finditer(text):
        name, value = m.group(1), m.group(2)
        if value.strip().lower() in _ALLOWED_PLACEHOLDERS:
            continue
        line = text[: m.start()].count("\n") + 1
        offenses.append(f"{rel}:{line}: secret literal assigned to {name}")
    for m in _DB_URL_CRED.finditer(text):
        if (m.group(1), m.group(2)) not in _ALLOWED_DB_CREDS:
            line = text[: m.start()].count("\n") + 1
            offenses.append(f"{rel}:{line}: db URL with embedded credential")
    return offenses


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-secret-lint", notes="not-applicable: no backend server tree",
            )
        offenses: list[str] = []
        env_path = ctx.server_dir / ".env.example"
        if not env_path.exists():
            offenses.append(".env.example: missing (no declared secrets contract)")
        else:
            offenses.extend(_scan_env_example(env_path.read_text(encoding="utf-8")))
        for f in sorted(ctx.server_dir.rglob("*")):
            if not f.is_file() or f.is_symlink():
                continue
            if f.suffix not in (".py", ".toml", ".yaml", ".yml", ".json", ".ini"):
                continue
            rel = f.relative_to(ctx.server_dir).as_posix()
            offenses.extend(_scan_source(rel, f.read_text(encoding="utf-8")))

    status = STATUS_PASS if not offenses else STATUS_FAIL
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=status, blocking=True,
        exit_code=0 if not offenses else len(offenses), bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*offenses),
        tool_name="rig-secret-lint", tool_version=GATE_VERSION,
        notes=("secrets-by-reference clean" if not offenses
               else f"{len(offenses)} leaks: {offenses[:3]}"),
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True)
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype="A1_BACKEND", owner="RIG-internal"))
    print(res.to_dict())
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


if __name__ == "__main__":
    import sys
    sys.exit(main())
