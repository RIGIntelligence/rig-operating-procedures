"""compose_emitter.py — compose.yaml with stateful services under the `armed` profile (P5).

Zone Z0 (control) → Z1 template. Emits a compose file where the app + its stateful db live
under the `armed` profile, so a bare `docker compose up` brings up NOTHING outward by
default. Base images are @sha256-pinned (G16); config is read from env only (12-factor); no
secret value is written. Deterministic.

Lane: D3-RIG-APP-STUDIO-V1 (P5).
"""
from __future__ import annotations

from pathlib import Path

from ._render import get_env, render, write_file
from ._ctx import OperateCtx

_REL = "compose.yaml"


def emit(ctx: OperateCtx, target_dir: Path) -> list[tuple[str, str]]:
    env = get_env()
    write_file(Path(target_dir) / _REL, render(env, "compose/compose.yaml.j2", ctx.compose_ctx()))
    return [(_REL, "compose")]


__all__ = ["emit"]
