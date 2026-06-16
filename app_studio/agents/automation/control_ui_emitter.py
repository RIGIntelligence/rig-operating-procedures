"""control_ui_emitter.py — the A3 config-driven control UI (dashboard surface).

Zone Z0 (control) → Z1 templates. §03.3.1 / §03.3.4 / P4b: a config-driven Refine control
UI (the narrow D5 exception, F3, bounded to A3's admin UI) that lists connectors / jobs /
runs / schedules and CONSUMES the typed automation API. Emits under ``admin/``:

  - admin/package.json                         — EXACT-pinned Refine + Vite + TS
  - admin/src/providers/dataProvider.ts        — Refine dataProvider → A1 /api, GENERATED
                                                 from the OpenAPI seam (operation_ids)
  - admin/src/access/accessControlProvider.ts  — maps 1:1 to A1 authz (A3-G13)
  - admin/src/views/ControlDashboard.tsx       — connectors/jobs/runs/schedules panels
  - admin/src/views/JobsView.tsx               — run-status dashboard
  - admin/src/resources/{entity}.tsx           — one config object per A1 entity (A3-S2)
  - admin/src/App.tsx                           — <Refine dataProvider resources={[...]} />

The resource configs AND the operation_id list are derived DETERMINISTICALLY from the same
entity/seam that drives A1 — one source of truth. Reads ``server/openapi.json`` (the A1
backend must have emitted it first). No AI, no wall-clock: same seam → byte-identical UI.

Lane: D3-RIG-APP-STUDIO-V1 (P4b — A3 control UI).
"""
from __future__ import annotations

import re
from pathlib import Path

from ..backend._types import module_name_for
from ..saas.openapi_ts_client_emitter import load_seam, operation_ids
from ._render import get_env, render, write_file

_ADMIN = "admin"
_SRC = f"{_ADMIN}/src"
_STACK_VERSIONS = Path(__file__).resolve().parents[2] / "stack_versions.yaml"
_EXACT_VERSION_RE = re.compile(r"^\d+(?:\.\d+){0,3}$")


def _parse_block(text: str, block: str) -> dict[str, str]:
    """Extract `key: "value"` pairs from a single top-level YAML block (no PyYAML)."""
    pins: dict[str, str] = {}
    in_block = False
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith("#") or not stripped:
            continue
        if not raw.startswith(" "):
            in_block = stripped.startswith(f"{block}:")
            continue
        if not in_block:
            continue
        m = re.match(r'^\s{2}([A-Za-z_]+):\s*"?([^"#]+?)"?\s*(?:#.*)?$', raw)
        if m:
            pins[m.group(1)] = m.group(2).strip()
    return pins


def _load_admin_pins() -> dict[str, str]:
    """Load + validate the exact A3 admin UI pins from stack_versions.yaml. Raises on a
    missing/loose pin so the generated package.json can never carry an unpinned dep."""
    text = _STACK_VERSIONS.read_text(encoding="utf-8")
    frontend = _parse_block(text, "frontend")
    admin = _parse_block(text, "automation_admin")
    pins = {
        "refine_core_version": admin.get("refine_core", ""),
        "refine_simple_rest_version": admin.get("refine_simple_rest", ""),
        "react_version": frontend.get("react", ""),
        "react_dom_version": frontend.get("react_dom", ""),
        "react_router_dom_version": frontend.get("react_router_dom", ""),
        "typescript_version": frontend.get("typescript", ""),
        "vite_version": frontend.get("vite", ""),
    }
    for key, val in pins.items():
        if not val:
            raise ValueError(f"stack_versions.yaml missing an A3 admin pin for {key}")
        if not _EXACT_VERSION_RE.match(val):
            raise ValueError(f"A3 admin pin '{key}' is not an exact version: {val!r}")
    return pins


def _resources(backend) -> list[dict]:
    """One resource config descriptor per A1 model (deterministic, sorted by name)."""
    out: list[dict] = []
    for model in sorted(getattr(backend, "models", ()) or (), key=lambda m: m.name):
        mod = module_name_for(model.name)
        fields = [f.name for f in getattr(model, "fields", ()) or ()]
        out.append(
            {
                "name": mod,
                "module": mod,
                "component": f"{model.name}List",
                "fields": fields,
            }
        )
    return out


def emit(spec, backend, target_dir: Path, *, auth_required: bool) -> list[str]:
    """Render the A3 control UI into ``target_dir/admin``. Returns sorted relative paths.

    Precondition: the A1 backend emitted ``server/openapi.json`` (the seam the UI consumes).
    Deterministic: same seam + backend → byte-identical control UI."""
    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    app_name = getattr(spec, "name", "App")
    app_slug = getattr(spec, "name_slug", "app")

    doc = load_seam(target_dir)              # raises if the A1 seam is absent
    ops = operation_ids(doc)                 # sorted operation_ids (the byte-stable seam)
    resources = _resources(backend)

    # package.json — exact-pinned Refine + Vite + TS.
    pkg_ctx = {"app_name_slug": app_slug, **_load_admin_pins()}
    w(f"{_ADMIN}/package.json", render(env, "admin/package.json.j2", pkg_ctx))

    # data provider — generated from the seam (operation_ids).
    w(f"{_SRC}/providers/dataProvider.ts", render(env, "admin/dataProvider.ts.j2", {"operation_ids": ops}))

    # access control — maps 1:1 to A1 authz.
    w(f"{_SRC}/access/accessControlProvider.ts", render(env, "admin/accessControlProvider.ts.j2", {"auth_required": auth_required}))

    # dashboard + jobs views (the connectors/jobs/runs/schedules surface).
    w(f"{_SRC}/views/ControlDashboard.tsx", render(env, "admin/ControlDashboard.tsx.j2", {"app_name": app_name}))
    w(f"{_SRC}/views/JobsView.tsx", render(env, "admin/JobsView.tsx.j2", {}))

    # one resource config per entity (config + field map, A3-S2).
    for r in resources:
        w(f"{_SRC}/resources/{r['module']}.tsx", render(env, "admin/resource.tsx.j2", r))

    # the Refine shell (<Refine dataProvider resources={[...]} />).
    w(f"{_SRC}/App.tsx", render(env, "admin/App.tsx.j2", {"resources": resources}))

    return sorted(files)


__all__ = ["emit"]
