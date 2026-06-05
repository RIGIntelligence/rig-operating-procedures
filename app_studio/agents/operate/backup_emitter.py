"""backup_emitter.py — the DB backup/restore runbook + RPO/RTO doc (P5 OPERATE lane).

Zone Z0 (control) → Z1 templates. Emits the data-durability mechanism into the DORMANT
ops bundle (04 §9 → the ``G13.backup`` gate asserts these are present):

  backup/backup.sh           — pg_dump (custom format) + sha256 manifest, env-only creds
  backup/restore.sh          — pg_restore (verifies the manifest first), env-only creds
  backup/BACKUP_RPO_RTO.md   — declares the backup cadence (RPO) + restore target (RTO)
                               + the disaster-recovery drill that proves them

DORMANT by construction: taking a backup is an offline, inward operation; it arms nothing
and deploys nothing. SECRET-FREE: every credential is read from the environment at run
time (DATABASE_URL / PG* + PGPASSWORD) — no secret value is ever baked into the bytes.
DETERMINISTIC + OFFLINE: same spec → byte-identical backup bundle. No AI client imported.

Lane: D3-RIG-APP-STUDIO-V1 (P5 — dormant operate lane, deferred-gap closure).
"""
from __future__ import annotations

from pathlib import Path

from ._render import get_env, render, write_file
from ._ctx import OperateCtx

# Relative paths inside the artifact (the G13.backup gate binds to these exact names).
BACKUP_DIR = "backup"
BACKUP_SCRIPT_REL = f"{BACKUP_DIR}/backup.sh"
RESTORE_SCRIPT_REL = f"{BACKUP_DIR}/restore.sh"
RPO_RTO_DOC_REL = f"{BACKUP_DIR}/BACKUP_RPO_RTO.md"


def emit(ctx: OperateCtx, target_dir: Path) -> list[tuple[str, str]]:
    """Render the backup runbook into target_dir. Returns [(rel_path, kind)] records.

    All artifacts are DORMANT (inward); the manifest writer stamps arm_state. The two
    shell scripts are emitted executable-by-intent (chmod is a deploy concern; the bytes
    carry the shebang).
    """
    env = get_env()
    bctx = ctx.backup_ctx()
    write_file(Path(target_dir) / BACKUP_SCRIPT_REL, render(env, "backup/backup.sh.j2", bctx))
    write_file(Path(target_dir) / RESTORE_SCRIPT_REL, render(env, "backup/restore.sh.j2", bctx))
    write_file(Path(target_dir) / RPO_RTO_DOC_REL, render(env, "backup/BACKUP_RPO_RTO.md.j2", bctx))
    return [
        (BACKUP_SCRIPT_REL, "backup"),
        (RESTORE_SCRIPT_REL, "backup"),
        (RPO_RTO_DOC_REL, "backup_doc"),
    ]


__all__ = ["emit", "BACKUP_SCRIPT_REL", "RESTORE_SCRIPT_REL", "RPO_RTO_DOC_REL", "BACKUP_DIR"]
