"""migrate.py — apply all rig_ops SQL migrations in order (idempotent)."""
from __future__ import annotations

from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parent / "migrations"


def apply_all(conn) -> list[str]:
    """Run every migrations/*.sql in filename order. Idempotent. Returns the files applied."""
    applied = []
    cur = conn.cursor()
    for f in sorted(MIGRATIONS.glob("*.sql")):
        cur.execute(f.read_text())
        conn.commit()
        applied.append(f.name)
    cur.close()
    return applied
