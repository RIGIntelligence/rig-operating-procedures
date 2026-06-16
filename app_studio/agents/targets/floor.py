"""floor.py — the PROVIDER-AGNOSTIC cloud floor (P6). Always emitted, never vendor-coupled.

Zone Z0 (control) → Z1 templates. The floor is the load-bearing portable substrate every
cloud target sits on. It hardcodes NO provider (the no-AI lint's sibling: a portability
guard — grep the floor output for ``fly|railway|aws|gcloud`` and it is ZERO). It emits:

  - infra/floor/container.yaml   — the portable, declarative container contract (vendor-neutral)
  - infra/floor/PLAN.md          — the READ-ONLY plan half (preview; provisions nothing)
  - infra/floor/ARM.md           — the APPLY half guide (fail-closed, gated behind arm)
  - infra/floor/iac/{main.tf, plan.sh, apply.sh}  — REUSES the P5 operate iac (portable
    Terraform, plan/apply SEPARATED, apply fail-closed on RIG_ARMED). NO provider block.

Secrets are NAMES only (no provider token, no secret value). Deterministic + offline: same
spec → byte-identical floor. The floor ships DORMANT — the outward apply is gated behind
``app_studio arm`` (Gate D).

Lane: D3-RIG-APP-STUDIO-V1 (P6 — cloud target adapter system).
"""
from __future__ import annotations

from pathlib import Path

from ..operate import iac_emitter as _operate_iac
from ..operate._ctx import build_ctx as _build_operate_ctx
from ._render import get_env, render, write_file
from .base import FLOOR_ROOT, TargetContext, TargetEmission

_CONTAINER = f"{FLOOR_ROOT}/container.yaml"
_PLAN = f"{FLOOR_ROOT}/PLAN.md"
_ARM = f"{FLOOR_ROOT}/ARM.md"


def emit(ctx: TargetContext, target_dir: Path, spec) -> TargetEmission:
    """Emit the provider-agnostic floor into ``target_dir``. Deterministic + offline.

    ``spec`` is the parsed AppSpec — needed only to wrap the P5 operate iac emitter (the
    portable Terraform floor with the plan/apply split), so the cloud floor reuses the
    proven, already-tested portable IaC rather than re-deriving it.
    """
    target_dir = Path(target_dir)
    env = get_env()
    fctx = ctx.floor_ctx()

    files: list[str] = []

    write_file(target_dir / _CONTAINER, render(env, "floor/container.yaml.j2", fctx))
    write_file(target_dir / _PLAN, render(env, "floor/PLAN.md.j2", fctx))
    write_file(target_dir / _ARM, render(env, "floor/ARM.md.j2", fctx))
    files.extend([_CONTAINER, _PLAN, _ARM])

    # REUSE the P5 portable IaC (Terraform, plan/apply separated, NO provider hardcoded).
    # It is emitted UNDER the floor root so the cloud floor owns one coherent portable tree.
    operate_ctx = _build_operate_ctx(spec)
    iac_dir = target_dir / FLOOR_ROOT
    for rel, _kind in _operate_iac.emit(operate_ctx, iac_dir):
        files.append(f"{FLOOR_ROOT}/{rel}")

    return TargetEmission(
        target="_floor",
        files=tuple(sorted(set(files))),
        arm_kind="",            # the floor is target-neutral; arming is per concrete adapter
        is_golden_path=False,
    )


__all__ = ["emit"]
