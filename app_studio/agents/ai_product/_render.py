"""_render.py — shared Jinja2 env + write helper for the A2_AI_PRODUCT pipeline.

Zone Z0 (control). Loads templates from ``templates/ai_product/`` with the same
trim/lstrip semantics as the backend + SaaS + automation pipelines, so the AI-product
templates render byte-stably.

CRITICAL (D4 / 02 §1, Z0): this module is the AI-PRODUCT GENERATOR control path. It is
Z0 and MUST NEVER import an AI client (openai/anthropic/etc.). The runtime AI client code
lives ONLY inside the emitted Jinja TEMPLATES (the product's Z1 output) — never here, and
never in any sibling ai_product generator module. The no-AI lint (regression_011) scans
this package and MUST stay clean. Deterministic; no network.

Lane: D3-RIG-APP-STUDIO-V1 (P4c — A2_AI_PRODUCT).
"""
from __future__ import annotations

from pathlib import Path

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    HAS_JINJA = True
except ImportError:  # pragma: no cover - jinja2 is a hard dep of the studio
    HAS_JINJA = False

# AI-product templates live under templates/ai_product/ (ai/, evals/, surface/, owner/).
_AI_PRODUCT_TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates" / "ai_product"


def get_env() -> "Environment":
    if not HAS_JINJA:
        raise ImportError("jinja2 is required for the A2_AI_PRODUCT generator")
    return Environment(
        loader=FileSystemLoader(str(_AI_PRODUCT_TEMPLATES_DIR)),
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
