"""endpoint_builder.py — one router module per resource (sorted). DETERMINISTIC.

Zone Z0 driving a Z1 template (router.py.j2). Emits ``server/app/routers/{resource}.py``
for each model that owns endpoints, plus a sorted ``routers/__init__.py``. The router
shape — including the auth dependency seam — is template code (structural authz);
no endpoint body is AI-authored. Same BackendSpec → byte-identical routers.

Lane: D3-RIG-APP-STUDIO-V1 (P2).
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from ._render import get_env, render, write_file
from ._types import module_name_for

if TYPE_CHECKING:
    from ..backend_spec import BackendSpec, ModelSpec

_SERVER = "server"


def _models_with_endpoints(backend: "BackendSpec") -> list["ModelSpec"]:
    """Models that have at least one endpoint bound to them, sorted by name."""
    endpoint_models = {e.model for e in backend.endpoints if e.model}
    return sorted(
        (m for m in backend.models if m.name in endpoint_models),
        key=lambda m: m.name,
    )


def emit(backend: "BackendSpec", target_dir: Path) -> list[str]:
    """Render one router per resource. Returns the relative paths written (sorted)."""
    target_dir = Path(target_dir)
    env = get_env()
    written: list[str] = []

    # Structural authz seam: when the spec carries an AuthSpec, mutating routes get
    # a router-level require_auth dependency (template code, never AI). Deterministic.
    has_auth = backend.auth is not None

    models = _models_with_endpoints(backend)
    init_imports: list[str] = []
    for model in models:
        module = module_name_for(model.name)
        rel = f"{_SERVER}/app/routers/{module}.py"
        ctx = {
            "model_name": model.name,
            "module_name": module,
            "table_name": model.table_name,
            "has_auth": has_auth,
        }
        write_file(target_dir / rel, render(env, "router.py.j2", ctx))
        written.append(rel)
        init_imports.append(f"from . import {module}")

    init_rel = f"{_SERVER}/app/routers/__init__.py"
    init_body = (
        '"""Routers package (generated — do not edit)."""\n'
        + "\n".join(init_imports)
        + "\n"
    )
    write_file(target_dir / init_rel, init_body)
    written.append(init_rel)

    return sorted(written)


__all__ = ["emit"]
