"""ai_surface_emitter.py — the chat/RAG product UI consuming the typed seam.

Zone Z0 (control) → Z1 templates. §03.2.1 / §03.2.4: emits the AI product's chat/RAG UI —
a Next/TS surface that consumes the typed seam (the /ai/{capability} endpoints the AI
service exposes, generated FROM server/openapi.json). It emits:

  - ai_surface/package.json                  — EXACT-pinned Next (the product UI tier)
  - ai_surface/lib/ai/client.ts              — typed AI client; method set == capabilities
  - ai_surface/app/chat/page.tsx             — the chat surface (consumes the AI client)
  - ai_surface/components/ChatPanel.tsx       — the chat panel component
  - ai_surface/components/SourceList.tsx      — RAG source/citation list (for the rag cap)

THE SURFACE CONSUMES THE SEAM: the AI client's method set is EXACTLY the capability set the
AI service exposes (chat/rag/agent/...), so the UI can never invoke a capability the backend
does not serve. Deterministic + offline + secret-free (the UI never holds a model key — it
calls the fail-closed backend seam).

CRITICAL (D4): this emitter is Z0 and imports NO AI client. It only renders templates; the
UI it emits calls the backend AI seam over HTTP, it does not embed a model SDK. The no-AI
lint scans this module and MUST stay clean.

Lane: D3-RIG-APP-STUDIO-V1 (P4c — A2_AI_PRODUCT chat/RAG surface).
"""
from __future__ import annotations

import re
from pathlib import Path

from ._render import get_env, render, write_file
from .ai_service_emitter import _capabilities

_SURFACE = "ai_surface"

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


def _load_surface_pins() -> dict[str, str]:
    """Load + validate the exact AI-surface frontend pins (reuses the A4 saas_frontend +
    frontend blocks — Next + React + TS). Raises on a missing/loose pin."""
    text = _STACK_VERSIONS.read_text(encoding="utf-8")
    frontend = _parse_block(text, "frontend")
    saas = _parse_block(text, "saas_frontend")
    pins = {
        "next_version": saas.get("next", ""),
        "types_node_version": saas.get("types_node", ""),
        "types_react_version": saas.get("types_react", ""),
        "types_react_dom_version": saas.get("types_react_dom", ""),
        "react_version": frontend.get("react", ""),
        "react_dom_version": frontend.get("react_dom", ""),
        "typescript_version": frontend.get("typescript", ""),
    }
    for key, val in pins.items():
        if not val:
            raise ValueError(f"stack_versions.yaml missing an AI-surface pin for {key}")
        if not _EXACT_VERSION_RE.match(val):
            raise ValueError(f"AI-surface pin '{key}' is not an exact version: {val!r}")
    return pins


def emit(spec, target_dir: Path) -> list[str]:
    """Render the AI product's chat/RAG surface. Returns sorted relative paths written."""
    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    app_name = getattr(spec, "name", "App")
    app_slug = getattr(spec, "name_slug", "app")
    caps = _capabilities(spec)
    has_rag = "rag" in caps

    pkg_ctx = {"app_name_slug": app_slug, **_load_surface_pins()}
    w(f"{_SURFACE}/package.json", render(env, "surface/package.json.j2", pkg_ctx))

    client_ctx = {"capabilities": caps}
    w(f"{_SURFACE}/lib/ai/client.ts", render(env, "surface/ai_client.ts.j2", client_ctx))

    page_ctx = {"app_name": app_name, "has_rag": has_rag, "capabilities": caps}
    w(f"{_SURFACE}/app/chat/page.tsx", render(env, "surface/chat_page.tsx.j2", page_ctx))
    w(f"{_SURFACE}/components/ChatPanel.tsx", render(env, "surface/ChatPanel.tsx.j2", page_ctx))
    w(f"{_SURFACE}/components/SourceList.tsx", render(env, "surface/SourceList.tsx.j2", page_ctx))

    return sorted(files)


__all__ = ["emit"]
