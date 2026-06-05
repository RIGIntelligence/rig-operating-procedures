"""aws.py — the ESCAPE-HATCH target adapter (P6). is_golden_path = False.

Zone Z0 (control) → Z1 templates. This adapter exists to PROVE the escape hatch (A4): a new
cloud target is added by implementing the ``TargetAdapter`` Protocol with
``is_golden_path=False``, registering it, and emitting templates — with **ZERO edits to the
floor or the core**. AWS is deliberately a thin stub (Fly is the golden path); the point is
the seam, not AWS coverage.

It emits its DELTA on top of the portable floor, under ``infra/targets/aws/``:

  - task-def.json     — a declarative ECS-style task descriptor (the floor's container
                        contract mapped to AWS's shape). Apply-able config, not a script.
  - aws.deploy.md     — the plan/apply SEPARATED runbook, fail-closed, gated behind arm.

The delta ships DORMANT; ``arm_kind="deploy"`` tracks the outward surface. Secrets are
referenced by NAME only (no value). No AI client, no provider SDK is imported.

Lane: D3-RIG-APP-STUDIO-V1 (P6 — cloud target adapter system).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .base import TargetContext, TargetEmission, target_dir_for
from ._render import get_env, render, write_file

_NAME = "aws"
_DELTA_ROOT = target_dir_for(_NAME)   # infra/targets/aws

_TASK_DEF = f"{_DELTA_ROOT}/task-def.json"
_DEPLOY_MD = f"{_DELTA_ROOT}/aws.deploy.md"


@dataclass(frozen=True)
class AwsAdapter:
    """An escape-hatch AWS target stub. Satisfies the TargetAdapter Protocol.

    Added with ZERO edits to floor.py / base.py / registry's resolve logic — it only
    registers itself. is_golden_path is False (the golden path is Fly).
    """

    name: str = _NAME
    is_golden_path: bool = False

    def emit(self, ctx: TargetContext, target_dir: Path) -> TargetEmission:
        target_dir = Path(target_dir)
        env = get_env()
        actx = ctx.adapter_ctx()

        write_file(target_dir / _TASK_DEF, render(env, "aws/task-def.json.j2", actx))
        write_file(target_dir / _DEPLOY_MD, render(env, "aws/aws.deploy.md.j2", actx))

        return TargetEmission(
            target=_NAME,
            files=(_DEPLOY_MD, _TASK_DEF),
            arm_kind="deploy",
            is_golden_path=False,
        )


ADAPTER = AwsAdapter()

__all__ = ["AwsAdapter", "ADAPTER"]
