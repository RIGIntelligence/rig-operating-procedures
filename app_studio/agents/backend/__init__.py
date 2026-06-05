"""backend — the A1_BACKEND deterministic generator package (P2).

A1 is the load-bearing substrate (D7/D2): a typed FastAPI service + SQLModel data
layer + an Alembic expand-only migration scaffold, rendered from a `BackendSpec`
with ZERO model calls at generation. The whole pipeline is Jinja + Python — Zone Z0
(control) and Z1 (templates) only; no AI client is ever imported here (B1 / MF-3).

Object flow (mirrors the existing frontend scaffold_generator.create() shape):

    api_spec_parser.derive_backend(spec_text)  → BackendSpec     (or use the typed one)
    data_model_emitter.emit(backend, dir)       → server/app/models/*.py
    migration_emitter.emit(backend, dir)        → server/alembic/versions/0001_init.py
    server_scaffold_generator.emit(spec, dir)   → main.py + db.py + config.py +
                                                  pyproject.toml (EXACT pins) +
                                                  .env.example (keys-only) + health
    endpoint_builder.emit(backend, dir)         → server/app/routers/{resource}.py
    backend_readme_writer.emit(spec, dir)       → server/README.md (+ arming note)

`generate(spec, target_dir)` runs them in order and returns the list of relative
file paths written (all under ``server/``), so studio.py can extend all_files.

Lane: D3-RIG-APP-STUDIO-V1 (P2 — A1 backend tier).
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from . import (
    api_spec_parser,
    data_model_emitter,
    migration_emitter,
    server_scaffold_generator,
    endpoint_builder,
    openapi_emitter,
    backend_readme_writer,
)

if TYPE_CHECKING:  # avoid an import cycle at module load
    from ..spec_parser import AppSpec
    from ..backend_spec import BackendSpec


# Everything the backend pipeline emits lands under this subtree of the app root,
# so the frontend (target_dir root) and the backend (target_dir/server) never collide.
SERVER_SUBDIR = "server"


def resolve_backend(spec: "AppSpec") -> "BackendSpec":
    """Return the BackendSpec to render: the one on the spec if present, else a
    deterministically-derived one from the spec description (api_spec_parser).

    A spec that opts into the backend (has_backend / archetype A1_BACKEND) but
    carries no typed BackendSpec gets one derived from its text — same input text
    always yields the same BackendSpec (no AI, no wall-clock).
    """
    if spec.backend is not None:
        return spec.backend
    return api_spec_parser.derive_backend(spec.description, app_name=spec.name)


def generate(spec: "AppSpec", target_dir: Path) -> list[str]:
    """Render the full A1 backend into ``target_dir/server/``.

    Returns the sorted list of relative file paths written (relative to
    ``target_dir``, e.g. ``server/app/main.py``). Deterministic: same spec →
    byte-identical tree. Raises on any rendering failure so studio.py can wrap it
    in its StudioError pattern (never silently emit a partial backend).
    """
    target_dir = Path(target_dir)
    backend = resolve_backend(spec)

    files: list[str] = []
    files.extend(server_scaffold_generator.emit(spec, backend, target_dir))
    files.extend(data_model_emitter.emit(backend, target_dir))
    files.extend(endpoint_builder.emit(backend, target_dir))
    files.extend(migration_emitter.emit(backend, target_dir))
    files.extend(openapi_emitter.emit(spec, backend, target_dir))
    files.extend(backend_readme_writer.emit(spec, backend, target_dir))

    # De-dup + sort so the returned manifest is itself deterministic.
    return sorted(set(files))


__all__ = ["generate", "resolve_backend", "SERVER_SUBDIR"]
