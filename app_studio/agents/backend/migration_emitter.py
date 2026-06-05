"""migration_emitter.py — deterministic Alembic initial migration. EXPAND-ONLY.

Zone Z0 driving a Z1 template (migration.py.j2). Produces a single initial revision
``server/alembic/versions/0001_init.py`` from the model diff (empty schema -> current
schema). Tables and columns are emitted in sorted order; the migration is CREATE-only
(no DROP — expand→backfill→contract discipline, ISC-3). The revision id is
CONTENT-DERIVED from the BackendSpec (canonical_stamp-style), never wall-clock, so the
migration is byte-identical across runs. Also emits alembic.ini + alembic/env.py.

Lane: D3-RIG-APP-STUDIO-V1 (P2).
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import TYPE_CHECKING

from ._render import get_env, render, write_file
from ._types import sa_column_type
from ..backend_spec import backend_to_dict

if TYPE_CHECKING:
    from ..backend_spec import BackendSpec, ModelSpec, FieldSpec

_SERVER = "server"


def _revision_id(backend: "BackendSpec") -> str:
    """Stable revision id derived from the canonical BackendSpec — NOT wall-clock.

    Prefixed '0001_' so the file sorts as the initial migration; the suffix binds
    the revision to the exact schema it creates, so a schema change yields a new id
    while an unchanged schema replays byte-identically.
    """
    import json

    canon = json.dumps(backend_to_dict(backend), sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canon.encode("utf-8")).hexdigest()[:12]
    return f"0001_init_{digest}"


def _timestamp_columns() -> list[str]:
    """The two managed timestamp columns rendered as sa.Column(...) arg strings."""
    return [
        '"created_at", sa.DateTime(timezone=True), nullable=False',
        '"updated_at", sa.DateTime(timezone=True), nullable=False',
    ]


def _column_arg(field: "FieldSpec") -> str:
    """Render one FieldSpec as the argument string to sa.Column(...).

    A field carrying a SQL default literal (FieldSpec.default, e.g. a UUID PK's
    ``gen_random_uuid()``) emits ``server_default=sa.text(...)`` so the database
    populates it on INSERT — the DB-side guarantee paired with the ORM-side
    default_factory (data_model_emitter). Without it a primary-key INSERT violates
    NOT NULL and the app cannot complete a CRUD round-trip.
    """
    parts = [f'"{field.name}"', sa_column_type(field)]
    if field.primary_key:
        parts.append("primary_key=True")
    if field.unique and not field.primary_key:
        parts.append("unique=True")
    if field.index and not field.primary_key:
        parts.append("index=True")
    parts.append(f"nullable={field.nullable}")
    if field.default:
        parts.append(f'server_default=sa.text("{field.default}")')
    return ", ".join(parts)


def _table_context(model: "ModelSpec") -> dict:
    columns = [_column_arg(f) for f in model.fields]
    if model.timestamps:
        columns.extend(_timestamp_columns())
    return {"name": model.table_name, "columns": columns}


def emit(backend: "BackendSpec", target_dir: Path) -> list[str]:
    """Render the initial migration + alembic config. Returns sorted rel paths."""
    target_dir = Path(target_dir)
    env = get_env()
    written: list[str] = []

    # Tables ordered by table_name -> deterministic CREATE order, no FK cycles assumed.
    tables = [_table_context(m) for m in sorted(backend.models, key=lambda m: m.table_name)]
    revision = _revision_id(backend)

    migration_ctx = {
        "revision": revision,
        "down_revision": "None",   # rendered literally as Python None (initial migration)
        "tables": tables,
    }
    mig_rel = f"{_SERVER}/alembic/versions/0001_init.py"
    write_file(target_dir / mig_rel, render(env, "migration.py.j2", migration_ctx))
    written.append(mig_rel)

    env_rel = f"{_SERVER}/alembic/env.py"
    write_file(target_dir / env_rel, render(env, "alembic_env.py.j2", {}))
    written.append(env_rel)

    # alembic.ini — static, deterministic; DSN comes from env (set in env.py).
    ini_rel = f"{_SERVER}/alembic.ini"
    ini_body = (
        "[alembic]\n"
        "script_location = alembic\n"
        "prepend_sys_path = .\n"
        "\n"
        "[loggers]\nkeys = root\n\n"
        "[handlers]\nkeys = console\n\n"
        "[formatters]\nkeys = generic\n\n"
        "[logger_root]\nlevel = WARN\nhandlers = console\nqualname =\n\n"
        "[handler_console]\nclass = StreamHandler\nargs = (sys.stderr,)\n"
        "level = NOTSET\nformatter = generic\n\n"
        "[formatter_generic]\nformat = %(levelname)-5.5s [%(name)s] %(message)s\n"
    )
    write_file(target_dir / ini_rel, ini_body)
    written.append(ini_rel)

    return sorted(written)


__all__ = ["emit"]
