"""_pins.py — load the EXACT @sha256-pinned base images for the OPERATE lane (P5).

Zone Z0. Dependency-free: parses only the `base_images:` block of stack_versions.yaml
with a tiny line scanner (no PyYAML at runtime — the repo already reads its other YAML
contracts as text). Every emitted Dockerfile/compose FROM/image MUST be pinned by
``@sha256:<digest>`` (G16 — base-image & registry digest pinning); this loader is the
single source of those references so the ops bundle never floats a bare tag.

The base images are pinned by their REAL multi-arch OCI-index ``@sha256`` digests
(resolved once via ``docker buildx imagetools inspect`` and committed into
stack_versions.yaml), so a generated Dockerfile ``FROM …@sha256:<index>`` is BUILDABLE.
This loader only READS the committed string — it never contacts a registry, so generation
stays fully offline and byte-deterministic; re-resolving a digest is a one-time pin step,
not part of the generation path. A missing or non-digest-pinned base image raises, so the
generator can never silently emit an unpinned image reference.

Lane: D3-RIG-APP-STUDIO-V1 (P5 — dormant operate lane).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_STACK_VERSIONS = Path(__file__).resolve().parents[2] / "stack_versions.yaml"

# A base-image reference is "pinned by digest" iff it carries an @sha256:<64 hex> suffix.
# Bare tags (python:3.12-slim) are FORBIDDEN — they float (G16). The committed pins are
# REAL OCI-index digests (multi-arch), so a generated FROM resolves the right per-arch
# manifest and is buildable.
_DIGEST_PINNED_RE = re.compile(r"^[^@\s]+@sha256:[0-9a-f]{64}$")


@dataclass(frozen=True)
class BaseImages:
    backend: str
    frontend_build: str
    ephemeral_db: str

    def as_dict(self) -> dict[str, str]:
        return {
            "backend": self.backend,
            "frontend_build": self.frontend_build,
            "ephemeral_db": self.ephemeral_db,
        }


def _parse_base_images_block(text: str) -> dict[str, str]:
    """Extract `key: "value"` pairs from the top-level `base_images:` block only.

    A two-space-indented `key: value` line under `base_images:` is an image ref; the
    block ends at the next non-indented, non-blank, non-comment line.
    """
    images: dict[str, str] = {}
    in_block = False
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith("#") or not stripped:
            continue
        if not raw.startswith(" "):  # top-level key
            in_block = stripped.startswith("base_images:")
            continue
        if not in_block:
            continue
        m = re.match(r'^\s{2}([A-Za-z_]+):\s*"?([^"#]+?)"?\s*(?:#.*)?$', raw)
        if m:
            images[m.group(1)] = m.group(2).strip()
    return images


def load_base_images() -> BaseImages:
    """Load + validate the @sha256-pinned base images. Raises on a missing or
    non-digest-pinned (floating) image reference."""
    text = _STACK_VERSIONS.read_text(encoding="utf-8")
    raw = _parse_base_images_block(text)
    required = ("backend", "frontend_build", "ephemeral_db")
    for key in required:
        val = raw.get(key, "")
        if not val:
            raise ValueError(f"stack_versions.yaml is missing a base image: {key}")
        if not _DIGEST_PINNED_RE.match(val):
            raise ValueError(
                f"base image '{key}' is not @sha256-digest-pinned (floats): {val!r}"
            )
    return BaseImages(
        backend=raw["backend"],
        frontend_build=raw["frontend_build"],
        ephemeral_db=raw["ephemeral_db"],
    )


__all__ = ["BaseImages", "load_base_images"]
