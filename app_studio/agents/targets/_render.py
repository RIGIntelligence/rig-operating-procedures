"""_render.py — shared Jinja2 env + write helper for the cloud TARGETS lane (P6).

Zone Z0 (control). Loads templates from ``templates/targets/`` (floor/, fly/, aws/) with
the same trim/lstrip semantics as the operate pipeline, so target deltas render byte-stably.
No AI client is ever imported here. Deterministic + offline: emitting a target delta makes
zero outward calls.

Lane: D3-RIG-APP-STUDIO-V1 (P6 — cloud target adapter system).
"""
from __future__ import annotations

from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    HAS_JINJA = True
except ImportError:  # pragma: no cover - jinja2 is a hard dep of the studio
    HAS_JINJA = False

# Target templates live under templates/targets/ (floor/, fly/, aws/, ...).
_TARGETS_TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates" / "targets"


def get_env() -> "Environment":
    if not HAS_JINJA:
        raise ImportError("jinja2 is required for the cloud TARGETS lane generator")
    return Environment(
        loader=FileSystemLoader(str(_TARGETS_TEMPLATES_DIR)),
        autoescape=select_autoescape([]),  # rendering config/manifests, never HTML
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
