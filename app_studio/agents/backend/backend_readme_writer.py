"""backend_readme_writer.py — server/README.md + reproducibility/arming note.

Zone Z0 driving a Z1 template (readme.md.j2). Documents the exact pins, the resource
list, and the reproducibility + arming discipline (secrets by reference; expand-only
migrations; CI/CD dormant until Gate-D armed). Deterministic — no wall-clock.

Lane: D3-RIG-APP-STUDIO-V1 (P2).
"""
from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from ._render import get_env, render, write_file
from ._pins import load_backend_pins

if TYPE_CHECKING:
    from ..spec_parser import AppSpec
    from ..backend_spec import BackendSpec

_SERVER = "server"


def emit(spec: "AppSpec", backend: "BackendSpec", target_dir: Path) -> list[str]:
    """Render server/README.md. Returns the relative path written."""
    target_dir = Path(target_dir)
    env = get_env()
    pins = load_backend_pins().as_dict()

    resources = [
        {"model": m.name, "table": m.table_name}
        for m in sorted(backend.models, key=lambda m: m.name)
    ]
    manifest_hash = (spec.stack.manifest_hash if spec.stack else "") or "unset"

    ctx = {
        "app_name": spec.name,
        "pins": pins,
        "manifest_hash": manifest_hash,
        "resources": resources,
    }
    rel = f"{_SERVER}/README.md"
    write_file(target_dir / rel, render(env, "readme.md.j2", ctx))
    return [rel]


__all__ = ["emit"]
