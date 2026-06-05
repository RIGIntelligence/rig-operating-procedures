"""_render.py — shared Jinja2 env + write helper for the A4_SAAS pipeline.

Zone Z0 (control). Loads templates from ``templates/saas/`` with the same trim/lstrip
semantics as the backend pipeline, so the SaaS templates render byte-stably. No AI
client is ever imported here. Deterministic.

Lane: D3-RIG-APP-STUDIO-V1 (P4a — A4_SAAS).
"""
from __future__ import annotations

from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    HAS_JINJA = True
except ImportError:  # pragma: no cover - jinja2 is a hard dep of the studio
    HAS_JINJA = False

# SaaS templates live under templates/saas/ (billing/, frontend/, owner/).
_SAAS_TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates" / "saas"


def get_env() -> "Environment":
    if not HAS_JINJA:
        raise ImportError("jinja2 is required for the A4_SAAS generator")
    return Environment(
        loader=FileSystemLoader(str(_SAAS_TEMPLATES_DIR)),
        autoescape=select_autoescape([]),  # rendering code/config, never HTML
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )


def render(env: "Environment", template_name: str, context: dict) -> str:
    return env.get_template(template_name).render(**context)


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


__all__ = ["get_env", "render", "write_file"]
