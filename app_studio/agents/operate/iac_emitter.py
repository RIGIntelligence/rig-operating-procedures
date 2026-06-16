"""iac_emitter.py — portable Terraform floor with plan/apply SEPARATED (P5 OPERATE lane).

Zone Z0 (control) → Z1 templates. Emits a vendor-neutral Terraform floor (NO provider
hardcoded — D5) plus two scripts that separate the read-only preview from the outward act:

  - iac/main.tf   — the portable app contract (no provider resource blocks)
  - iac/plan.sh   — `terraform plan`: read-only, safe, runnable any time
  - iac/apply.sh  — `terraform apply`: FAIL-CLOSED, refuses unless RIG_ARMED=true (Gate D)

Deterministic + secret-free. `apply.sh` is the outward half; it ships DORMANT.

Lane: D3-RIG-APP-STUDIO-V1 (P5).
"""
from __future__ import annotations

from pathlib import Path

from ._ctx import OperateCtx
from ._render import get_env, render, write_file

_MAIN = "iac/main.tf"
_PLAN = "iac/plan.sh"
_APPLY = "iac/apply.sh"


def emit(ctx: OperateCtx, target_dir: Path) -> list[tuple[str, str]]:
    env = get_env()
    target_dir = Path(target_dir)
    iac_ctx = ctx.iac_ctx()

    write_file(target_dir / _MAIN, render(env, "iac/main.tf.j2", iac_ctx))
    write_file(target_dir / _PLAN, render(env, "iac/plan.sh.j2", iac_ctx))
    write_file(target_dir / _APPLY, render(env, "iac/apply.sh.j2", iac_ctx))

    return [(_MAIN, "iac"), (_PLAN, "iac_plan"), (_APPLY, "iac_apply")]


__all__ = ["emit"]
