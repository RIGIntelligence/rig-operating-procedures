"""data_model_emitter.py — render one SQLModel table per ModelSpec. DETERMINISTIC.

Zone Z0 (control) driving a Z1 template (model.py.j2). For each ModelSpec it emits
``server/app/models/{module}.py`` plus a ``models/__init__.py`` that imports them in
sorted order. No AI, no wall-clock — same BackendSpec → byte-identical model files.

Lane: D3-RIG-APP-STUDIO-V1 (P2).
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from ._render import get_env, render, write_file
from ._types import py_annotation, sa_column_type, needs_decimal, module_name_for

if TYPE_CHECKING:
    from ..backend_spec import BackendSpec, ModelSpec, FieldSpec

_SERVER = "server"


# Map a server-side SQL default literal (FieldSpec.default) to the Python-side
# application default the ORM uses on INSERT. A column carrying a generator (e.g. a
# UUID PK with "gen_random_uuid()") MUST get an application-side default_factory or
# every ORM insert violates NOT NULL on the primary key — the app can never complete
# a CRUD round-trip. Closed map (deterministic, no AI): an unrecognized literal is
# rendered as a sa.text() server_default in the migration only (see migration_emitter).
_PY_DEFAULT_FACTORY: dict[str, str] = {
    "gen_random_uuid()": "uuid.uuid4",
    "uuid_generate_v4()": "uuid.uuid4",
}


def _py_default_factory(field: "FieldSpec") -> str | None:
    """Return the Python default_factory callable name for a field's SQL default,
    or None if there is no application-side equivalent. Deterministic."""
    if not field.default:
        return None
    return _PY_DEFAULT_FACTORY.get(field.default.strip())


def _field_kwargs(field: "FieldSpec") -> list[str]:
    """Deterministic ordered list of SQLModel Field(...) keyword fragments."""
    kwargs: list[str] = []
    if field.primary_key:
        kwargs.append("primary_key=True")
    if field.unique and not field.primary_key:
        kwargs.append("unique=True")
    if field.index and not field.primary_key:
        kwargs.append("index=True")
    if field.foreign_key:
        kwargs.append(f'foreign_key="{field.foreign_key}"')
    if field.max_length and py_annotation(field) == "str":
        kwargs.append(f"max_length={field.max_length}")
    # A field with a SQL generator default gets the matching Python default_factory
    # so ORM inserts populate it (a UUID PK with no factory fails NOT NULL on insert).
    factory = _py_default_factory(field)
    if factory is not None:
        kwargs.append(f"default_factory={factory}")
    # Nullability is carried by the Optional annotation; mirror it on the column too.
    kwargs.append(f"nullable={field.nullable}")
    if not kwargs:
        kwargs.append("default=None")
    return kwargs


def _model_context(model: "ModelSpec") -> dict:
    fields = []
    for f in model.fields:
        fields.append(
            {
                "attr": f.name,
                "py_type": py_annotation(f),
                "optional": f.nullable and not f.primary_key,
                "field_kwargs": _field_kwargs(f),
            }
        )
    return {
        "model_name": model.name,
        "table_name": model.table_name,
        "fields": fields,
        "timestamps": model.timestamps,
        "needs_decimal": needs_decimal(model.fields),
    }


def emit(backend: "BackendSpec", target_dir: Path) -> list[str]:
    """Render every model. Returns the relative paths written (sorted)."""
    target_dir = Path(target_dir)
    env = get_env()
    written: list[str] = []

    models = sorted(backend.models, key=lambda m: m.name)
    init_imports: list[str] = []
    for model in models:
        module = module_name_for(model.name)
        rel = f"{_SERVER}/app/models/{module}.py"
        content = render(env, "model.py.j2", _model_context(model))
        write_file(target_dir / rel, content)
        written.append(rel)
        init_imports.append(f"from .{module} import {model.name}")

    # Deterministic package __init__ that re-exports all models in sorted order.
    init_rel = f"{_SERVER}/app/models/__init__.py"
    exports = ", ".join(f'"{m.name}"' for m in models)
    init_body = (
        '"""Models package (generated — do not edit)."""\n'
        + "\n".join(init_imports)
        + "\n\n__all__ = [" + exports + "]\n"
    )
    write_file(target_dir / init_rel, init_body)
    written.append(init_rel)

    return sorted(written)


__all__ = ["emit"]
