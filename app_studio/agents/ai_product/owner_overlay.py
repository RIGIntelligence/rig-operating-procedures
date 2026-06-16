"""owner_overlay.py — the D7 Axis-2 owner flag for A2_AI_PRODUCT (Zone Z0 → Z1 templates).

Owner is an ORTHOGONAL config switch on the same A2 skeleton, never a 5th archetype
(§03.0.2, D7). This overlay applies the owner-specific additions on top of the composed
A2 AI product:

  - owner = RIG-internal (default): adds NOTHING (single-tenant, RIG's own branding).
  - owner = client: adds (a) white-label brand tokens for the AI chat surface
    (ai_surface/lib/theme/brand.ts — G-OWNER-2, Z1 template DATA → byte-stable), and (b)
    the schema-per-tenant scoping middleware on the A1 backend (server/app/tenant_scope.py —
    G-OWNER-1 wiring), reusing the proven SaaS tenancy template (one source of truth).

Both additions are DETERMINISTIC: theme tokens are content-derived from the spec hash (no
wall-clock, no AI), and the middleware is pure template code. No new AI slot is introduced
by the owner flag (§03.0.2). This module is Z0 and imports NO AI client.

Lane: D3-RIG-APP-STUDIO-V1 (P4c — A2_AI_PRODUCT, owner flag).
"""
from __future__ import annotations

from pathlib import Path

from ..saas._render import get_env as _saas_env
from ..saas._render import render as _saas_render

# Reuse the proven SaaS palette + tenancy template (one source of truth for the owner flag).
from ..saas.owner_overlay import _FONT, _palette_for, is_client
from ._render import get_env, render, write_file

_SERVER = "server"


def apply(spec, target_dir: Path, owner: str) -> list[str]:
    """Apply the A2 owner overlay. Returns the relative paths written.

    owner=RIG-internal returns [] (adds nothing). owner=client emits the white-label AI
    surface brand tokens + the tenant-scoping middleware (A1 backend), deterministically.
    """
    if not is_client(owner):
        return []

    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    spec_hash = getattr(spec, "spec_hash", "") or ""
    palette = _palette_for(spec_hash)
    brand_name = getattr(spec, "name", "App")

    theme_ctx = {
        "brand_name": brand_name,
        "brand_primary": palette["primary"],
        "brand_primary_hover": palette["primary_hover"],
        "brand_background": palette["background"],
        "brand_foreground": palette["foreground"],
        "brand_surface": palette["surface"],
        "brand_border": palette["border"],
        "brand_muted": palette["muted"],
        "brand_font": _FONT,
    }
    # White-label brand tokens for the A2 chat surface (G-OWNER-2).
    w("ai_surface/lib/theme/brand.ts", render(env, "owner/surface_theme.ts.j2", theme_ctx))

    # Tenant scoping middleware on the A1 backend (G-OWNER-1) — reuse the proven SaaS template.
    write_file(
        target_dir / _SERVER / "app" / "tenant_scope.py",
        _saas_render(_saas_env(), "owner/tenancy_middleware.py.j2", {}),
    )
    files.append(f"{_SERVER}/app/tenant_scope.py")

    return sorted(files)


__all__ = ["apply"]
