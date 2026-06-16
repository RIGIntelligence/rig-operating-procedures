"""_ctx.py — deterministic shared context for the OPERATE lane emitters (P5).

Zone Z0. Derives the byte-stable render context (app name/slug, a deterministic port,
the python minor, the @sha256-pinned base images, a content-derived stamp) once, so every
operate emitter renders from the same frozen inputs. No wall-clock, no AI, no network —
same spec → byte-identical operate bundle.

Lane: D3-RIG-APP-STUDIO-V1 (P5 — dormant operate lane).
"""
from __future__ import annotations

from dataclasses import dataclass

from ...determinism import canonical_stamp
from ..backend._pins import load_backend_pins
from ._pins import BaseImages, load_base_images

# Deterministic port range for the generated app (8000-8063). Content-derived from the
# spec hash so a fixed spec always renders the same port (byte-stability), while two
# different specs get visibly distinct ports. No wall-clock, no randomness.
_PORT_BASE = 8000
_PORT_SPAN = 64

# DRAFT RPO/RTO defaults for the backup runbook (04 §9). Constants → byte-stable runbook;
# DECLARED objectives, not a fabricated SLA. Tighten per-archetype from a real baseline.
BACKUP_RPO_MINUTES = 15
BACKUP_RTO_MINUTES = 30
BACKUP_RETENTION_COUNT = 7


def _app_port(spec_hash: str) -> int:
    h = spec_hash or "0" * 12
    return _PORT_BASE + (int(h[:8], 16) % _PORT_SPAN)


def _python_minor(python_pin: str) -> str:
    """`3.12` / `3.12.4` -> `3.12` (the site-packages path component)."""
    parts = python_pin.split(".")
    return ".".join(parts[:2]) if len(parts) >= 2 else python_pin


@dataclass(frozen=True)
class OperateCtx:
    """The frozen render inputs every operate emitter shares. Immutable (coding-style)."""

    app_name: str
    app_slug: str
    app_port: int
    python_version: str
    python_minor: str
    base_backend_image: str
    base_db_image: str
    image_ref: str
    generated_at: str

    def docker_ctx(self) -> dict:
        return {
            "app_name": self.app_name,
            "app_slug": self.app_slug,
            "app_port": self.app_port,
            "python_minor": self.python_minor,
            "base_backend_image": self.base_backend_image,
        }

    def compose_ctx(self) -> dict:
        return {
            "app_name": self.app_name,
            "app_slug": self.app_slug,
            "app_port": self.app_port,
            "base_db_image": self.base_db_image,
        }

    def iac_ctx(self) -> dict:
        return {
            "app_name": self.app_name,
            "app_slug": self.app_slug,
            "app_port": self.app_port,
            "image_ref": self.image_ref,
        }

    def ci_ctx(self) -> dict:
        return {
            "app_name": self.app_name,
            "app_slug": self.app_slug,
            "python_version": self.python_version,
        }

    def monitoring_ctx(self) -> dict:
        return {"app_name": self.app_name, "app_slug": self.app_slug}

    def backup_ctx(self) -> dict:
        return {
            "app_name": self.app_name,
            "app_slug": self.app_slug,
            "rpo_minutes": BACKUP_RPO_MINUTES,
            "rto_minutes": BACKUP_RTO_MINUTES,
            "retention_count": BACKUP_RETENTION_COUNT,
        }

    def readme_ctx(self) -> dict:
        return {"app_name": self.app_name, "generated_at": self.generated_at}


def build_ctx(spec) -> OperateCtx:
    """Derive the frozen operate context from a parsed AppSpec. Deterministic.

    `image_ref` is the @sha256-pinned backend base by default (a digest-pinned reference
    G16 accepts); a real registry image is substituted at arm time via tfvars — generation
    never floats a bare tag.
    """
    spec_hash = getattr(spec, "spec_hash", "") or ""
    name = getattr(spec, "name", "App") or "App"
    slug = getattr(spec, "name_slug", "") or "app"

    images: BaseImages = load_base_images()
    pins = load_backend_pins()

    return OperateCtx(
        app_name=name,
        app_slug=slug,
        app_port=_app_port(spec_hash),
        python_version=pins.python,
        python_minor=_python_minor(pins.python),
        base_backend_image=images.backend,
        base_db_image=images.ephemeral_db,
        image_ref=images.backend,
        generated_at=canonical_stamp(spec_hash) if spec_hash else "spec-unset",
    )


__all__ = ["OperateCtx", "build_ctx"]
