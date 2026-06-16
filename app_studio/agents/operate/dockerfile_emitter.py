"""dockerfile_emitter.py — the multi-arch, @sha256-pinned Dockerfile (P5 OPERATE lane).

Zone Z0 (control) → Z1 template. Emits a multi-arch (arm64/amd64) Dockerfile whose base
image is pinned by @sha256 digest (G16). The image is a DORMANT artifact: building it is
offline + inward; pushing/releasing it is a SEPARATE armed operate action. Deterministic +
secret-free.

Lane: D3-RIG-APP-STUDIO-V1 (P5).
"""
from __future__ import annotations

from pathlib import Path

from ._ctx import OperateCtx
from ._render import get_env, render, write_file

_REL = "Dockerfile"


def emit(ctx: OperateCtx, target_dir: Path) -> list[tuple[str, str]]:
    """Render Dockerfile into target_dir. Returns [(rel_path, kind)] for the ops manifest.

    All artifacts are DORMANT by construction; the manifest writer stamps arm_state.
    """
    env = get_env()
    write_file(Path(target_dir) / _REL, render(env, "docker/Dockerfile.j2", ctx.docker_ctx()))
    return [(_REL, "dockerfile")]


__all__ = ["emit"]
