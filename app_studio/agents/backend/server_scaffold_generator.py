"""server_scaffold_generator.py — the FastAPI server scaffold. DETERMINISTIC.

Zone Z0 driving Z1 templates. Emits the non-model/non-router spine:
  - server/app/__init__.py
  - server/app/main.py        (app factory + /health route)
  - server/app/db.py          (engine + session dep; DSN from env only)
  - server/app/config.py      (pydantic-settings; secrets by reference)
  - server/pyproject.toml      (EXACT pins from stack_versions.yaml — no ^/~/latest)
  - server/.env.example        (KEYS ONLY — empty RHS, no secret values)
  - server/.gitignore

The version stamp is content-derived (determinism.canonical_stamp over the spec
hash), NEVER wall-clock, so the scaffold is byte-identical across runs.

Lane: D3-RIG-APP-STUDIO-V1 (P2).
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from ._render import get_env, render, write_file
from ._pins import load_backend_pins
from ._types import module_name_for
from ...determinism import canonical_stamp

if TYPE_CHECKING:
    from ..spec_parser import AppSpec
    from ..backend_spec import BackendSpec

_SERVER = "server"


def _routers_context(backend: "BackendSpec") -> list[dict]:
    endpoint_models = {e.model for e in backend.endpoints if e.model}
    models = sorted(
        (m for m in backend.models if m.name in endpoint_models),
        key=lambda m: m.name,
    )
    return [{"module_name": module_name_for(m.name), "model_name": m.name} for m in models]


def _version_stamp(spec: "AppSpec") -> str:
    """Content-derived version (NOT wall-clock). Falls back to a stable literal if
    the spec has no hash so the stamp can never collapse to an empty string."""
    spec_hash = spec.spec_hash or "0" * 12
    return canonical_stamp(spec_hash)


def emit(spec: "AppSpec", backend: "BackendSpec", target_dir: Path) -> list[str]:
    """Render the server spine. Returns the relative paths written (sorted)."""
    target_dir = Path(target_dir)
    env = get_env()
    pins = load_backend_pins().as_dict()
    written: list[str] = []

    version = _version_stamp(spec)
    manifest_hash = (spec.stack.manifest_hash if spec.stack else "") or "unset"
    routers = _routers_context(backend)
    extra_env_keys: list[str] = []  # reserved for integration-driven secrets (kept empty/stable)

    base_ctx = {
        "app_name": spec.name,
        "app_slug": spec.name_slug,
        "app_description": (spec.description or spec.name)[:120],
        "version": version,
        "pins": pins,
        "manifest_hash": manifest_hash,
        "routers": routers,
        "extra_env_keys": extra_env_keys,
    }

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        written.append(rel)

    # app package marker
    w(f"{_SERVER}/app/__init__.py", '"""Application package (generated)."""\n')

    # templated server files
    w(f"{_SERVER}/app/main.py", render(env, "main.py.j2", base_ctx))
    w(f"{_SERVER}/app/db.py", render(env, "db.py.j2", base_ctx))
    w(f"{_SERVER}/app/config.py", render(env, "config.py.j2", base_ctx))

    # deps.py — the structural-authz dependency seam (02 §7), emitted ONLY when the
    # spec opts into auth, so a no-auth backend stays byte-identical to before.
    if backend.auth is not None:
        w(f"{_SERVER}/app/deps.py", render(env, "deps.py.j2", base_ctx))

    w(f"{_SERVER}/pyproject.toml", render(env, "pyproject.toml.j2", base_ctx))
    w(f"{_SERVER}/.env.example", render(env, "env.example.j2", base_ctx))

    # gitignore for the generated server (keeps .env out of vcs)
    w(f"{_SERVER}/.gitignore", "__pycache__/\n*.pyc\n.env\n.venv/\ndist/\n")

    return sorted(written)


__all__ = ["emit"]
