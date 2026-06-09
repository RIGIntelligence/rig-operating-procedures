"""design_tokens.py — deterministic design-token parser for RIG App Studio (Phase 3).

Accepts a ``design.md`` / token file in two formats:
  1. A fenced ```json block containing a flat JSON object of token key→value pairs.
  2. Simple ``key: value`` lines (markdown list items or plain key-colon-value lines).

No LLM — pure stdlib parsing. Same file → same DesignTokens, always.

Usage:
    tokens = parse_file(Path("design.md"))
    tokens = parse_text(raw_string)
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

# ─── Defaults (must match scaffold_generator.py context defaults) ──────────────

_DEFAULT_PRIMARY = "#6366f1"
_DEFAULT_FONT_SANS = ["Inter"]
_DEFAULT_BORDER_RADIUS = "0.5rem"


@dataclass(frozen=True)
class DesignTokens:
    """Brand-specific design tokens for the generated app's scaffold."""

    primary_color: str = _DEFAULT_PRIMARY
    font_family_sans: tuple[str, ...] = (_DEFAULT_FONT_SANS[0],)
    border_radius: str = _DEFAULT_BORDER_RADIUS

    def to_dict(self) -> dict:
        return {
            "primary_color": self.primary_color,
            "font_family_sans": list(self.font_family_sans),
            "border_radius": self.border_radius,
        }

    @staticmethod
    def defaults() -> "DesignTokens":
        return DesignTokens()


# ─── Parsers ───────────────────────────────────────────────────────────────────

_JSON_FENCE_RE = re.compile(
    r"```(?:json)?\s*\n(.*?)\n```",
    re.DOTALL | re.IGNORECASE,
)
_KV_LINE_RE = re.compile(
    r"^\s*[-*]?\s*(?P<key>[a-z_][a-z0-9_]*)(?:\s*:\s*|\s*=\s*)(?P<value>.+?)\s*$",
    re.IGNORECASE,
)

_HEX_RE = re.compile(r"^#[0-9a-fA-F]{3,8}$")


def _coerce_color(raw: object) -> str | None:
    """Return a valid hex color string or None."""
    if not isinstance(raw, str):
        return None
    raw = raw.strip()
    if _HEX_RE.match(raw):
        return raw
    # bare 6-digit hex without #
    if re.match(r"^[0-9a-fA-F]{6}$", raw):
        return f"#{raw}"
    return None


def _coerce_font_families(raw: object) -> tuple[str, ...] | None:
    """Accept a list of strings or a comma-separated string."""
    if isinstance(raw, list):
        cleaned = [str(f).strip().strip('"').strip("'") for f in raw if str(f).strip()]
        return tuple(cleaned) if cleaned else None
    if isinstance(raw, str):
        parts = [p.strip().strip('"').strip("'") for p in raw.split(",") if p.strip()]
        return tuple(parts) if parts else None
    return None


def _coerce_radius(raw: object) -> str | None:
    """Accept CSS border-radius values like '0.5rem', '8px', 'full'."""
    if not isinstance(raw, str):
        return None
    raw = raw.strip()
    if re.match(r"^(\d*\.?\d+)(rem|px|em|%)$", raw) or raw in ("none", "full", "lg", "md", "sm"):
        return raw
    return None


_KEY_ALIASES: dict[str, str] = {
    # primary color aliases
    "primary": "primary_color",
    "primary_color": "primary_color",
    "brand_color": "primary_color",
    "accent_color": "primary_color",
    "accent": "primary_color",
    "color_primary": "primary_color",
    # font aliases
    "font_family": "font_family_sans",
    "font_family_sans": "font_family_sans",
    "font": "font_family_sans",
    "fonts": "font_family_sans",
    "sans_font": "font_family_sans",
    "body_font": "font_family_sans",
    # radius aliases
    "border_radius": "border_radius",
    "radius": "border_radius",
    "rounded": "border_radius",
    "corner_radius": "border_radius",
}


def _apply_raw(kv: dict[str, object]) -> DesignTokens:
    """Build a DesignTokens from a raw key→value dict (from JSON or KV parser)."""
    primary = _DEFAULT_PRIMARY
    font_sans = (_DEFAULT_FONT_SANS[0],)
    radius = _DEFAULT_BORDER_RADIUS

    for raw_key, raw_val in kv.items():
        canonical = _KEY_ALIASES.get(raw_key.lower().strip().replace("-", "_"))
        if canonical == "primary_color":
            c = _coerce_color(raw_val)
            if c:
                primary = c
        elif canonical == "font_family_sans":
            f = _coerce_font_families(raw_val)
            if f:
                font_sans = f
        elif canonical == "border_radius":
            r = _coerce_radius(raw_val)
            if r:
                radius = r

    return DesignTokens(
        primary_color=primary,
        font_family_sans=font_sans,
        border_radius=radius,
    )


def _parse_json_block(text: str) -> dict | None:
    """Extract and parse the first ```json ... ``` block. Returns dict or None."""
    m = _JSON_FENCE_RE.search(text)
    if not m:
        return None
    try:
        parsed = json.loads(m.group(1))
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    return None


def _parse_kv_lines(text: str) -> dict:
    """Extract all `key: value` lines from text into a dict."""
    kv: dict[str, str] = {}
    for line in text.splitlines():
        m = _KV_LINE_RE.match(line)
        if m:
            kv[m.group("key")] = m.group("value")
    return kv


def parse_text(text: str) -> DesignTokens:
    """Parse design tokens from a string (JSON block or key:value lines)."""
    # Prefer JSON block if present
    json_data = _parse_json_block(text)
    if json_data:
        return _apply_raw(json_data)
    # Fall back to KV lines
    kv = _parse_kv_lines(text)
    if kv:
        return _apply_raw(kv)
    # Empty file → defaults
    return DesignTokens.defaults()


def parse_file(path: Path) -> DesignTokens:
    """Parse design tokens from a file on disk. Missing file raises FileNotFoundError."""
    return parse_text(path.read_text(encoding="utf-8"))


__all__ = ["DesignTokens", "parse_text", "parse_file"]
