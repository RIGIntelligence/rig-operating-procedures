"""owner_overlay.py — the D7 Axis-2 owner flag for A4_SAAS (Zone Z0 → Z1 templates).

Owner is an ORTHOGONAL config switch on the same A4 skeleton, never a 5th archetype
(§03.0.2, D7). This overlay applies the owner-specific additions on top of the composed
A4 full-stack app:

  - owner = RIG-internal (default): adds NOTHING. Single-tenant, RIG's own branding.
  - owner = client: adds (a) white-label theme tokens at the deterministic theme layer
    (G-OWNER-2 — Z1 template DATA → byte-stable artifact_tree_sha256), and (b) the
    schema-per-tenant scoping middleware on the A1 backend (G-OWNER-1 wiring, ISC-10).

Both additions are DETERMINISTIC: theme tokens are content-derived from the spec (no
wall-clock, no AI), and the middleware is pure template code. No new AI slot is
introduced by the owner flag (§03.0.2).

Lane: D3-RIG-APP-STUDIO-V1 (P4a — A4_SAAS, owner flag).
"""
from __future__ import annotations

from pathlib import Path

from ._render import get_env, render, write_file

_SERVER = "server"

# Deterministic default brand palette (Z1 template DATA). Content-derived per build via
# the spec hash so a fixed spec always yields the same tokens (G-OWNER-2), while two
# different client specs get visibly distinct brands. No AI, no wall-clock.
_PALETTE_VARIANTS: tuple[dict[str, str], ...] = (
    {
        "primary": "#2563eb", "primary_hover": "#1d4ed8", "background": "#ffffff",
        "foreground": "#0f172a", "surface": "#f8fafc", "border": "#e2e8f0", "muted": "#64748b",
    },
    {
        "primary": "#7c3aed", "primary_hover": "#6d28d9", "background": "#ffffff",
        "foreground": "#1e1b4b", "surface": "#faf5ff", "border": "#e9d5ff", "muted": "#6b7280",
    },
    {
        "primary": "#059669", "primary_hover": "#047857", "background": "#ffffff",
        "foreground": "#064e3b", "surface": "#f0fdf4", "border": "#bbf7d0", "muted": "#4b5563",
    },
    {
        "primary": "#dc2626", "primary_hover": "#b91c1c", "background": "#fffbeb",
        "foreground": "#1c1917", "surface": "#fef2f2", "border": "#fecaca", "muted": "#57534e",
    },
)

_FONT = "Inter, system-ui, sans-serif"


def _palette_for(spec_hash: str) -> dict[str, str]:
    """Pick a deterministic palette variant from the spec hash (content-derived)."""
    h = spec_hash or "0" * 12
    idx = int(h[:8], 16) % len(_PALETTE_VARIANTS)
    return _PALETTE_VARIANTS[idx]


def is_client(owner: str) -> bool:
    """True iff this build is owner=client (handles enum value or human form)."""
    o = (owner or "").strip().lower().replace("-", "_")
    return o in ("client",)


def apply(spec, target_dir: Path, owner: str) -> list[str]:
    """Apply the owner overlay. Returns the relative paths written.

    owner=RIG-internal returns [] (adds nothing). owner=client emits the white-label
    theme tokens (frontend) + the tenant-scoping middleware (backend), deterministically.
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
    w("frontend/lib/theme/brand.ts", render(env, "owner/theme_tokens.ts.j2", theme_ctx))

    # Tenant scoping middleware on the A1 backend (G-OWNER-1 wiring).
    w(f"{_SERVER}/app/tenant_scope.py", render(env, "owner/tenancy_middleware.py.j2", {}))

    return sorted(files)


__all__ = ["apply", "is_client"]
