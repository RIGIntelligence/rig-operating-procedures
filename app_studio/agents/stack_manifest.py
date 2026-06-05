"""stack_manifest.py — the pinned, hashed version anchor + SpecMeta (05 §5).

StackManifest is the single object that makes "reproducible" mean something: it pins EVERY
version the generator depends on. No carets in the manifest — the package.json.j2 template
may ship "^18.3.1" for human ergonomics, but the manifest records the resolved exact version
+ a committed lockfile. The reproducibility claim is: given this manifest_hash + lockfile,
the build is byte-identical.

`owner` is part of the manifest because a `client` build pulls in white-label / per-tenant
template variants — two builds with identical pins but different `owner` are legitimately
different artifacts and must hash differently (05 §5).

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # avoid an import cycle with spec_parser at module load
    from .spec_parser import Archetype, Owner


@dataclass(frozen=True)
class StackManifest:
    archetype: "Archetype"
    owner: "Owner"                # D7: owner is part of the reproducibility id
    # backend pins
    python: str = "3.12"
    fastapi: str = ""             # exact, e.g. "0.115.2" — no carets in the manifest
    sqlmodel: str = ""
    alembic: str = ""             # migrations
    # frontend pins
    node: str = ""                # e.g. "20.17.0"
    react: str = "18.3.1"
    vite: str = "5.4.10"
    typescript: str = "5.6.3"
    tailwind: str = "3.4.14"
    # generator-side pins (the studio's OWN supply chain — Round-1 miss)
    jinja2: str = ""
    studio_templates_sha: str = ""    # sha of the template dir that produced this
    # AI pins (compile-time only — Z2; runtime-AI pins live in RuntimeAISpec)
    model_id: str = ""            # e.g. "qwen2.5-coder:14b" — pinned local compile-time model
    model_params_hash: str = ""   # sha of {temp:0, top_p, seed, ...}
    lockfile_sha: str = ""        # sha of the AI-chosen-deps lockfile (FORK-2 floor)
    manifest_hash: str = ""       # sha256 of all pins above (the reproducibility id)


@dataclass(frozen=True)
class SpecMeta:
    spec_hash: str                # sha256(canonical spec text)[:12]
    canonical_stamp: str          # determinism.canonical_stamp(spec_hash) — NOT wall clock
    source_text_sha: str          # sha256 of the raw input paragraph (provenance)
    schema_version: str = "2.0.0"
    generated_by: str = "rig-app-studio"


def stack_manifest_to_dict(s: "StackManifest") -> dict:
    """Canonical dict (05 §9). Enums serialize as their str value."""
    return {
        "archetype": s.archetype.value,
        "owner": s.owner.value,
        "python": s.python,
        "fastapi": s.fastapi,
        "sqlmodel": s.sqlmodel,
        "alembic": s.alembic,
        "node": s.node,
        "react": s.react,
        "vite": s.vite,
        "typescript": s.typescript,
        "tailwind": s.tailwind,
        "jinja2": s.jinja2,
        "studio_templates_sha": s.studio_templates_sha,
        "model_id": s.model_id,
        "model_params_hash": s.model_params_hash,
        "lockfile_sha": s.lockfile_sha,
        "manifest_hash": s.manifest_hash,
    }


def spec_meta_to_dict(m: "SpecMeta") -> dict:
    return {
        "spec_hash": m.spec_hash,
        "canonical_stamp": m.canonical_stamp,
        "source_text_sha": m.source_text_sha,
        "schema_version": m.schema_version,
        "generated_by": m.generated_by,
    }


__all__ = [
    "StackManifest",
    "SpecMeta",
    "stack_manifest_to_dict",
    "spec_meta_to_dict",
]
