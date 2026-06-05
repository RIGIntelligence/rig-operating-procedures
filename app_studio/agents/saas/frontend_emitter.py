"""frontend_emitter.py — the A4 Next.js app frontend tier (consumes the seam).

Zone Z0 → Z1 templates. §03.4.1: the A4 app frontend is generated FROM the A1 OpenAPI
seam — it imports the generated typed client (openapi_ts_client_emitter) and never
hand-writes API types. This emitter renders:

  - frontend/package.json                 — EXACT-pinned Next + own-Stripe SDK (D1)
  - frontend/app/(auth)/login/page.tsx    — login wired to the A1 session/JWT seam
  - frontend/app/(app)/dashboard/page.tsx — app surface, calls the typed client
  - frontend/middleware.ts                — deterministic auth gate

The TS client itself and the billing page are emitted by their own modules; this tier
is the app shell + auth surface. Deterministic + offline + secret-free.

Lane: D3-RIG-APP-STUDIO-V1 (P4a — A4_SAAS frontend tier).
"""
from __future__ import annotations

import re
from pathlib import Path

from ._render import get_env, render, write_file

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


def _load_saas_frontend_pins() -> dict[str, str]:
    """Load + validate the exact A4 frontend pins. Raises on a missing/loose pin so the
    generated package.json can never carry an unpinned dependency."""
    text = _STACK_VERSIONS.read_text(encoding="utf-8")
    frontend = _parse_block(text, "frontend")
    saas = _parse_block(text, "saas_frontend")
    pins = {
        "next_version": saas.get("next", ""),
        "stripe_version": saas.get("stripe", ""),
        "types_node_version": saas.get("types_node", ""),
        "types_react_version": saas.get("types_react", ""),
        "types_react_dom_version": saas.get("types_react_dom", ""),
        "react_version": frontend.get("react", ""),
        "react_dom_version": frontend.get("react_dom", ""),
        "typescript_version": frontend.get("typescript", ""),
    }
    for key, val in pins.items():
        if not val:
            raise ValueError(f"stack_versions.yaml missing a SaaS frontend pin for {key}")
        if not _EXACT_VERSION_RE.match(val):
            raise ValueError(f"SaaS frontend pin '{key}' is not an exact version: {val!r}")
    return pins


def emit(spec, target_dir: Path) -> list[str]:
    """Render the A4 Next.js frontend shell. Returns sorted relative paths written."""
    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    app_name = getattr(spec, "name", "App")
    app_slug = getattr(spec, "name_slug", "app")
    has_stripe = bool(getattr(spec, "has_stripe", False))

    pkg_ctx = {
        "app_name_slug": app_slug,
        "has_stripe": has_stripe,
        **_load_saas_frontend_pins(),
    }
    w("frontend/package.json", render(env, "frontend/package.json.j2", pkg_ctx))

    page_ctx = {"app_name": app_name}
    w("frontend/app/(auth)/login/page.tsx", render(env, "frontend/login_page.tsx.j2", page_ctx))
    w("frontend/app/(app)/dashboard/page.tsx", render(env, "frontend/dashboard_page.tsx.j2", page_ctx))
    w("frontend/middleware.ts", render(env, "frontend/middleware.ts.j2", {}))

    return sorted(files)


__all__ = ["emit"]
