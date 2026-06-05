"""_pins.py — load the EXACT backend version pins from stack_versions.yaml.

Zone Z0. Dependency-free: parses only the `backend:` block of stack_versions.yaml
with a tiny line scanner (no PyYAML at runtime — the repo already reads its other
YAML contracts as text). Returns a frozen mapping of exact versions with NO carets,
tildes, or 'latest'. A missing/empty backend pin raises, so the generator can never
silently emit an unpinned dependency.

Lane: D3-RIG-APP-STUDIO-V1 (P2).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_STACK_VERSIONS = Path(__file__).resolve().parents[2] / "stack_versions.yaml"

# Versions not tracked in stack_versions.yaml but required by the generated server.
# Pinned here (exact, no ranges) so the generated pyproject stays fully locked.
_EXTRA_PINS = {
    "pydantic_settings": "2.5.2",
    "psycopg": "3.2.3",
    "hatchling": "1.25.0",
}

# A valid exact pin: digits + dots, optionally a pre/post segment. No ^ ~ * or 'latest'.
_EXACT_VERSION_RE = re.compile(r"^\d+(?:\.\d+){0,3}$")


@dataclass(frozen=True)
class BackendPins:
    python: str
    fastapi: str
    sqlmodel: str
    alembic: str
    uvicorn: str
    pydantic: str
    pydantic_settings: str
    psycopg: str
    hatchling: str

    def as_dict(self) -> dict[str, str]:
        return {
            "python": self.python,
            "fastapi": self.fastapi,
            "sqlmodel": self.sqlmodel,
            "alembic": self.alembic,
            "uvicorn": self.uvicorn,
            "pydantic": self.pydantic,
            "pydantic_settings": self.pydantic_settings,
            "psycopg": self.psycopg,
            "hatchling": self.hatchling,
        }


def _parse_backend_block(text: str) -> dict[str, str]:
    """Extract `key: "value"` pairs from the top-level `backend:` block only.

    A two-space-indented `key: value` line under `backend:` is a pin; the block
    ends at the next non-indented, non-blank, non-comment line.
    """
    pins: dict[str, str] = {}
    in_block = False
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith("#") or not stripped:
            continue
        if not raw.startswith(" "):  # top-level key
            in_block = stripped.startswith("backend:")
            continue
        if not in_block:
            continue
        m = re.match(r'^\s{2}([A-Za-z_]+):\s*"?([^"#]+?)"?\s*(?:#.*)?$', raw)
        if m:
            pins[m.group(1)] = m.group(2).strip()
    return pins


def load_backend_pins() -> BackendPins:
    """Load + validate exact backend pins. Raises on a missing/loose pin."""
    text = _STACK_VERSIONS.read_text(encoding="utf-8")
    raw = _parse_backend_block(text)
    required = ("python", "fastapi", "sqlmodel", "alembic", "uvicorn", "pydantic")
    merged = dict(raw)
    merged.update(_EXTRA_PINS)
    for key in (*required, *_EXTRA_PINS):
        val = merged.get(key, "")
        if not val:
            raise ValueError(f"stack_versions.yaml is missing a backend pin: {key}")
        if not _EXACT_VERSION_RE.match(val):
            raise ValueError(f"backend pin '{key}' is not an exact version: {val!r}")
    return BackendPins(
        python=merged["python"],
        fastapi=merged["fastapi"],
        sqlmodel=merged["sqlmodel"],
        alembic=merged["alembic"],
        uvicorn=merged["uvicorn"],
        pydantic=merged["pydantic"],
        pydantic_settings=merged["pydantic_settings"],
        psycopg=merged["psycopg"],
        hatchling=merged["hatchling"],
    )


__all__ = ["BackendPins", "load_backend_pins"]
