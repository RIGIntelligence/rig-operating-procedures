"""component_emitter.py — emit real Tailwind-styled .tsx component files.

Produces working implementations for:
  - Card   (prop interface + optional onClick)
  - Form   (controlled inputs + state + async submit)
  - Table  (sortable headers + generics)
  - Modal  (portal behaviour via fixed positioning + keyboard dismiss)

All components are TypeScript-strict and Tailwind-styled.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    HAS_JINJA = True
except ImportError:
    HAS_JINJA = False

from .spec_parser import AppSpec

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"

# Component type → template component_type var
_COMP_TYPES = {
    "Card": "Card",
    "Form": "Form",
    "Table": "Table",
    "Modal": "Modal",
}


def _get_env() -> "Environment":
    if not HAS_JINJA:
        raise ImportError("jinja2 is required for component_emitter")
    return Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _name_for_type(comp_type: str, spec: AppSpec) -> str:
    """
    Build a domain-specific component name from the spec context.
    e.g. 'Card' + app='Task Tracker' -> 'TaskCard'
    Uses first meaningful alpha word, max 12 chars.
    """
    words = [w for w in spec.name.split() if w.isalpha() and len(w) >= 3]
    prefix = words[0] if words else "App"
    # Cap at 12 chars and ensure PascalCase
    prefix = prefix[:12].title()
    return f"{prefix}{comp_type}"


def _emit_component(env: "Environment", comp_type: str, comp_name: str) -> str:
    """Render a single component file via the component template."""
    tpl = env.get_template("component.tsx.j2")
    return tpl.render(
        component_type=comp_type,
        component_name=comp_name,
    )


# ---------------------------------------------------------------------------
# Index barrel file
# ---------------------------------------------------------------------------

def _index_barrel(names: list[str]) -> str:
    lines = [f"export {{ {n} }} from './{n}'" for n in names]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def emit(spec: AppSpec, target_dir: Path) -> list[str]:
    """
    Emit one .tsx file per component type found in spec.components.

    Parameters
    ----------
    spec       : Parsed AppSpec.
    target_dir : Root scaffold directory.

    Returns
    -------
    List of relative paths written (relative to target_dir).
    """
    target_dir = Path(target_dir)
    env = _get_env()
    files_written: list[str] = []
    emitted_names: list[str] = []

    def w(rel: str, content: str) -> None:
        path = target_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        files_written.append(rel)

    for comp_type in spec.components:
        resolved_type = _COMP_TYPES.get(comp_type, "Card")
        comp_name = _name_for_type(resolved_type, spec)
        content = _emit_component(env, resolved_type, comp_name)
        rel = f"src/components/{comp_name}.tsx"
        w(rel, content)
        emitted_names.append(comp_name)

    # Write index barrel
    if emitted_names:
        w("src/components/index.ts", _index_barrel(emitted_names))

    return files_written
