"""fly.py — the GOLDEN-PATH cloud target adapter (P6). is_golden_path = True.

Zone Z0 (control) → Z1 templates. Fly.io is the ONE golden deploy path. This adapter emits
its DELTA on top of the portable floor (it does NOT re-emit the container contract — the
floor owns that). Under ``infra/targets/fly/``:

  - fly.toml        — declarative, apply-able Fly config (`fly deploy` consumes it). A
                      ``[[mounts]]`` volume is emitted for a stateful app.
  - fly.deploy.md   — the plan/apply SEPARATED runbook: a read-only plan/preview and a
                      fail-closed apply gated behind ``app_studio arm`` (Gate D).
  - secrets.note    — the env-var NAMES the app reads by reference (secrets-by-reference;
                      NO secret value is written).

The delta is declarative and ships DORMANT. ``arm_kind="deploy"`` so the dormant ops model
tracks Fly's outward surface; the outward ``fly deploy`` happens only after a typed arm.

A FlyAdapter instance satisfies the ``TargetAdapter`` Protocol (base.py). It imports no AI
client and no provider SDK (it RENDERS Fly config; it never calls Fly).

Lane: D3-RIG-APP-STUDIO-V1 (P6 — cloud target adapter system).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .base import TargetContext, TargetEmission, target_dir_for
from ._render import get_env, render, write_file

_NAME = "fly"
_DELTA_ROOT = target_dir_for(_NAME)   # infra/targets/fly

_TOML = f"{_DELTA_ROOT}/fly.toml"
_DEPLOY_MD = f"{_DELTA_ROOT}/fly.deploy.md"
_SECRETS = f"{_DELTA_ROOT}/secrets.note"


@dataclass(frozen=True)
class FlyAdapter:
    """The golden-path Fly.io target. Satisfies the TargetAdapter Protocol."""

    name: str = _NAME
    is_golden_path: bool = True

    def emit(self, ctx: TargetContext, target_dir: Path) -> TargetEmission:
        target_dir = Path(target_dir)
        env = get_env()
        actx = ctx.adapter_ctx()   # carries primary_region; floor never sees it

        write_file(target_dir / _TOML, render(env, "fly/fly.toml.j2", actx))
        write_file(target_dir / _DEPLOY_MD, render(env, "fly/fly.deploy.md.j2", actx))
        write_file(target_dir / _SECRETS, render(env, "fly/secrets.note.j2", actx))

        return TargetEmission(
            target=_NAME,
            files=(_DEPLOY_MD, _SECRETS, _TOML),
            arm_kind="deploy",        # the outward Fly release is an armable deploy target
            is_golden_path=True,
        )


# A single module-level instance the registry registers.
ADAPTER = FlyAdapter()

__all__ = ["FlyAdapter", "ADAPTER"]
