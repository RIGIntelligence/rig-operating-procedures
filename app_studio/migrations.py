"""migrations.py — fill-the-brain: the forward-only SQL migration runner.

Applies migrations/000*.sql in version order, idempotently, tracking applied
versions in a `schema_migrations` ledger table. This is the ONLY automated path
that touches the schema, and it follows the project's hard data-safety contract:

  - FORWARD-ONLY. Files are applied in lexical (version) order; never reversed.
    Down-migrations are documented in each .sql as manual, Gate-D-only notes.
  - IDEMPOTENT. A version already recorded in schema_migrations is skipped, so
    re-running migrate is a clean no-op. Each .sql is itself expand-only and
    re-runnable (CREATE ... IF NOT EXISTS / ADD COLUMN IF NOT EXISTS), so the
    ledger and the SQL both guard against double-apply.
  - TRANSACTION PER FILE. Each migration applies inside one transaction: the SQL
    statements + the schema_migrations record commit together, or roll back
    together. A failed file leaves the ledger unchanged (the version stays
    pending) so a re-run retries it cleanly.
  - OFFLINE = NO-OP. With no connection (db.get_conn() → None) migrate applies
    NOTHING and exits 0 — the same offline-safe posture as the rest of the corpus
    tooling. The caller decides whether to connect; this module never reaches for
    a live DB on its own beyond the injected/get_conn() seam.

ABSOLUTE: importing or running `status` applies nothing — it only reads the
ledger and reports applied vs pending. Applying real migrations to the live DB is
a Gate-D step done explicitly with `rigapp db migrate` and a typed approval; this
module provides the mechanism, not the authorization.

THE GRANDFATHER (data-safety invariant): migration 0007 promotes the pre-existing
('staged'-by-default) corpus to 'promoted' ONCE at migrate time, so introducing
the status column never hides the legacy corpus from the promoted-only retriever.
Applying all migrations must NOT reduce the count of rows visible to retrieval.
"""
from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

logger = logging.getLogger(__name__)

# migrations/ lives at the repo root, alongside app_studio/.
_MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"

# Matches a migration filename's leading numeric version, e.g. 0007 in
# "0007_grandfather_existing.sql". Files without this shape are ignored.
_VERSION_RE = re.compile(r"^(\d{4})_.*\.sql$")

NowFn = Callable[[], str]


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ── discovery ────────────────────────────────────────────────────────────────

def discover(migrations_dir: Optional[Path] = None) -> list[tuple[str, Path]]:
    """All migration files as (version, path), sorted ascending by version.

    Only files matching NNNN_<name>.sql are considered. The version is the 4-digit
    prefix; ordering is lexical on that prefix, which is also numeric order.
    """
    d = migrations_dir or _MIGRATIONS_DIR
    out: list[tuple[str, Path]] = []
    if not d.is_dir():
        return out
    for path in d.iterdir():
        m = _VERSION_RE.match(path.name)
        if m:
            out.append((m.group(1), path))
    out.sort(key=lambda vp: vp[0])
    return out


# ── ledger I/O (schema_migrations) ───────────────────────────────────────────

def _ensure_ledger(conn) -> None:
    """Create the schema_migrations ledger if absent. Expand-only, idempotent.

    A real psycopg2 conn executes the DDL; the hermetic fake treats CREATE TABLE
    as a no-op (it models the ledger via its INSERT/SELECT seam).
    """
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations ("
        "  version TEXT PRIMARY KEY,"
        "  applied_at TIMESTAMPTZ NOT NULL DEFAULT now()"
        ")"
    )


def applied_versions(conn) -> list[str]:
    """The versions recorded as applied, ascending. [] when unavailable."""
    if conn is None:
        return []
    try:
        cur = conn.cursor()
        cur.execute("SELECT version FROM schema_migrations ORDER BY version ASC")
        rows = cur.fetchall() or []
    except Exception as exc:  # ledger missing / DB hiccup — report nothing applied
        logger.debug("migrations.applied_versions: %s", exc)
        return []
    return [str(r[0]) for r in rows if r and r[0] is not None]


def _record_applied(conn, version: str, *, now_fn: NowFn = _now_iso) -> None:
    """Record one version as applied (idempotent via ON CONFLICT DO NOTHING)."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO schema_migrations (version, applied_at) VALUES (%s, %s) "
        "ON CONFLICT (version) DO NOTHING",
        (version, now_fn()),
    )


# ── status (read-only — applies NOTHING) ─────────────────────────────────────

def status(conn, migrations_dir: Optional[Path] = None) -> dict[str, Any]:
    """Report applied vs pending migrations WITHOUT applying anything.

    Returns {"applied": [versions], "pending": [versions], "all": [versions],
             "offline": bool}. Read-only: it never inserts a ledger row and never
    executes a migration's SQL.
    """
    all_versions = [v for v, _ in discover(migrations_dir)]
    if conn is None:
        return {"applied": [], "pending": list(all_versions),
                "all": all_versions, "offline": True}
    done = set(applied_versions(conn))
    applied = [v for v in all_versions if v in done]
    pending = [v for v in all_versions if v not in done]
    return {"applied": applied, "pending": pending,
            "all": all_versions, "offline": False}


# ── apply ────────────────────────────────────────────────────────────────────

def _apply_sql(conn, sql: str) -> None:
    """Execute a migration file's SQL as ONE statement batch.

    psycopg2 executes a multi-statement string in one round trip. The hermetic
    fake recognizes only the specific statements this pipeline cares about
    (e.g. the grandfather UPDATE) and treats DDL it does not model as no-ops —
    faithful, because DDL does not change row VISIBILITY, only the grandfather
    UPDATE does, and that one the fake models exactly.
    """
    cur = conn.cursor()
    cur.execute(sql)


def migrate(
    conn,
    *,
    migrations_dir: Optional[Path] = None,
    now_fn: NowFn = _now_iso,
) -> dict[str, Any]:
    """Apply all pending migrations in order, idempotently, transaction-per-file.

    Returns {"applied": [versions applied THIS run], "already": [versions skipped
    as already-applied], "offline": bool, "exit_code": int}.

    OFFLINE (conn is None) → applies nothing, exit_code 0, offline=True.
    """
    if conn is None:
        return {"applied": [], "already": [], "offline": True, "exit_code": 0}

    files = discover(migrations_dir)
    _ensure_ledger(conn)
    try:
        conn.commit()
    except Exception:
        pass

    done = set(applied_versions(conn))
    applied: list[str] = []
    already: list[str] = []

    for version, path in files:
        if version in done:
            already.append(version)
            continue
        try:
            sql = path.read_text(encoding="utf-8")
            # Transaction per file: SQL + ledger record commit together.
            _apply_sql(conn, sql)
            _record_applied(conn, version, now_fn=now_fn)
            conn.commit()
            applied.append(version)
            done.add(version)
        except Exception as exc:
            # Roll the partial file back; leave the version PENDING for a re-run.
            try:
                conn.rollback()
            except Exception:
                pass
            logger.error("migrations.migrate: %s failed: %s", path.name, exc)
            return {"applied": applied, "already": already, "offline": False,
                    "exit_code": 1, "error": f"{path.name}: {exc}"}

    return {"applied": applied, "already": already, "offline": False, "exit_code": 0}


__all__ = [
    "discover",
    "applied_versions",
    "status",
    "migrate",
]
