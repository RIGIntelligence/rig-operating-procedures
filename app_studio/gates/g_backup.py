"""g_backup — the DB backup / RPO-RTO presence gate (04 §9 → spec gate id ``G13.backup``).

Folds the 01-Q-R miss *"DB backup/restore + RPO/RTO."* A generated app that cannot restore
its data is not production-grade. The OPERATE lane emits the durability mechanism
(``backup/backup.sh`` + ``backup/restore.sh`` + ``backup/BACKUP_RPO_RTO.md``); this gate is
the standing guard that the mechanism is PRESENT and COHERENT in the emitted bytes.

WHAT IT ASSERTS (content-bound — actual file bytes, not narration):
  1. The backup runbook exists for any backend-bearing build:
       - ``backup/backup.sh``  invokes ``pg_dump`` (the backup command — 04 §9 step 1)
       - ``backup/restore.sh`` invokes ``pg_restore`` (the RTO restore path — 04 §9 step 3)
       - ``backup/BACKUP_RPO_RTO.md`` DECLARES both an ``RPO`` and an ``RTO`` objective
         (the RPO cadence is structural — 04 §9 step 6).
  2. SECRET-FREE: neither script bakes a credential VALUE — credentials are read from the
     environment (DATABASE_URL / PG* / PGPASSWORD). A planted ``PGPASSWORD=<literal>`` or an
     inline ``postgres://user:pass@`` URL with a real password turns the gate RED.

NON-VACUITY (asserted in regression): deleting backup.sh, or stripping the ``pg_dump``
invocation, or removing the RPO/RTO declarations, or planting an inline credential, each
flips the gate RED. ``bound_to`` = artifact hash. ``blocking`` True for a DB-bearing app
(no durability mechanism ⇒ not done). NOT-APPLICABLE honest SKIP for a frontend-only build
(no DB to back up) — a DISTINCT non-pass status, never a fake pass.

Lane: D3-RIG-APP-STUDIO-V1 (deferred-gap closure).
"""
from __future__ import annotations

import re
from pathlib import Path

from ..proof import GateResult, STATUS_PASS, STATUS_FAIL, STATUS_SKIP, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G13.backup"
GATE_VERSION = "1.0.0"

_BACKUP_SH = "backup/backup.sh"
_RESTORE_SH = "backup/restore.sh"
_RPO_RTO_DOC = "backup/BACKUP_RPO_RTO.md"

# An inline credential value is forbidden. We allow the ENV-VAR names (PGPASSWORD,
# DATABASE_URL) but not an assignment to a literal value, and not a password embedded in a
# postgres:// URL. These patterns catch a baked secret without false-positiving on env refs.
_INLINE_PGPASSWORD = re.compile(r"PGPASSWORD\s*=\s*['\"]?[^\s'\"$:{}][^\s'\"]*", re.IGNORECASE)
_INLINE_URL_CRED = re.compile(r"postgres(?:ql)?://[^/\s:]+:[^@\s/]+@", re.IGNORECASE)


def _has_inline_secret(text: str) -> list[str]:
    """Return inline-credential offenses (a baked secret VALUE, not an env reference).

    Scans EXECUTABLE lines only — a comment line (``#…``) is documentation (e.g. a usage
    example ``PGPASSWORD=…``) and can never bake a runtime secret, so it is exempt. The
    check targets real assignments/URLs that would put a credential value into the bytes.
    """
    offenses: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#") or not line:
            continue
        for m in _INLINE_PGPASSWORD.finditer(line):
            # Allow `PGPASSWORD=$PGPASSWORD` / `PGPASSWORD="${PGPASSWORD}"` / `: "${PGPASSWORD:?}"`
            frag = m.group(0)
            if "$" in frag:
                continue
            offenses.append(f"inline PGPASSWORD literal: {frag[:40]}")
        for m in _INLINE_URL_CRED.finditer(line):
            frag = m.group(0)
            if "$" in frag:  # a templated URL with an env-var password is fine
                continue
            offenses.append(f"inline credential in postgres URL: {frag[:40]}")
    return offenses


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-backup-lint",
                notes="not-applicable: no backend/DB tree to back up — HONEST SKIP (not a pass)",
            )

        td = ctx.target_dir
        backup = td / _BACKUP_SH
        restore = td / _RESTORE_SH
        doc = td / _RPO_RTO_DOC

        offenses: list[str] = []
        if not backup.exists():
            offenses.append(f"missing {_BACKUP_SH} (no backup mechanism)")
        if not restore.exists():
            offenses.append(f"missing {_RESTORE_SH} (no restore/RTO path)")
        if not doc.exists():
            offenses.append(f"missing {_RPO_RTO_DOC} (RPO/RTO not declared)")

        if backup.exists():
            btext = backup.read_text(encoding="utf-8")
            if "pg_dump" not in btext:
                offenses.append(f"{_BACKUP_SH} does not invoke pg_dump (backup command absent)")
            offenses.extend(f"{_BACKUP_SH}: {o}" for o in _has_inline_secret(btext))
        if restore.exists():
            rtext = restore.read_text(encoding="utf-8")
            if "pg_restore" not in rtext:
                offenses.append(f"{_RESTORE_SH} does not invoke pg_restore (restore path absent)")
            offenses.extend(f"{_RESTORE_SH}: {o}" for o in _has_inline_secret(rtext))
        if doc.exists():
            dtext = doc.read_text(encoding="utf-8")
            if "RPO" not in dtext:
                offenses.append(f"{_RPO_RTO_DOC} does not declare an RPO objective")
            if "RTO" not in dtext:
                offenses.append(f"{_RPO_RTO_DOC} does not declare an RTO objective")

    status = STATUS_PASS if not offenses else STATUS_FAIL
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=status, blocking=True,
        exit_code=0 if not offenses else len(offenses), bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*offenses),
        tool_name="rig-backup-lint", tool_version=GATE_VERSION,
        notes=("backup/restore runbook present (pg_dump + pg_restore) + RPO/RTO declared, "
               "secret-free" if not offenses
               else f"{len(offenses)} backup offense(s): {offenses[:3]}"),
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser(description="DB backup / RPO-RTO presence gate")
    p.add_argument("--artifact", required=True)
    p.add_argument("--archetype", default="A1_BACKEND")
    p.add_argument("--owner", default="RIG-internal")
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype=a.archetype, owner=a.owner))
    print(res.to_dict())
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


__all__ = ["run", "GATE_ID", "GATE_VERSION", "_has_inline_secret"]


if __name__ == "__main__":
    import sys
    sys.exit(main())
