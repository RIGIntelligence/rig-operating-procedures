"""ci_emitter.py — GitHub Actions: test/build always; deploy DORMANT (P5 OPERATE lane).

Zone Z0 (control) → Z1 templates. Emits two workflows under .github/workflows/:

  - ci.yml      — test + build. Runs on pull_request + workflow_dispatch (NO on:push) and
                  NEVER deploys (build push:false). Inward-only, always-on verification.
  - deploy.yml  — the ONLY outward path, shipped DORMANT: workflow_dispatch ONLY (no
                  on:push) + a job-level fail-closed `if: vars.RIG_ARMED == 'true'`. Inert
                  until armed (Gate D).

Deterministic + secret-free (secrets are GitHub-managed references, never values).

Lane: D3-RIG-APP-STUDIO-V1 (P5).
"""
from __future__ import annotations

from pathlib import Path

from ._render import get_env, render, write_file
from ._ctx import OperateCtx

_CI = ".github/workflows/ci.yml"
_DEPLOY = ".github/workflows/deploy.yml"


def emit(ctx: OperateCtx, target_dir: Path) -> list[tuple[str, str]]:
    env = get_env()
    target_dir = Path(target_dir)
    ci_ctx = ctx.ci_ctx()

    write_file(target_dir / _CI, render(env, "ci/ci.yml.j2", ci_ctx))
    write_file(target_dir / _DEPLOY, render(env, "ci/deploy.yml.j2", ci_ctx))

    # The deploy workflow is the dormant outward path; ci is inward-only (not arm-stated).
    return [(_CI, "ci"), (_DEPLOY, "deploy_workflow")]


__all__ = ["emit"]
