"""monitoring_emitter.py — OTel/health observability config (P5 OPERATE lane).

Zone Z0 (control) → Z1 templates. Emits a DORMANT observability bundle:

  - monitoring/otel-collector.yaml — the OTel receive→process→export pipeline (OTel is the
                                     export adapter, the app owns its RIG schema — ISC-7).
                                     The exporter endpoint is read BY REFERENCE (env), no value.
  - monitoring/health.json          — the health/readiness probe declaration.

Provisions nothing, calls out to nothing. Deterministic + secret-free.

Lane: D3-RIG-APP-STUDIO-V1 (P5).
"""
from __future__ import annotations

from pathlib import Path

from ._render import get_env, render, write_file
from ._ctx import OperateCtx

_OTEL = "monitoring/otel-collector.yaml"
_HEALTH = "monitoring/health.json"


def emit(ctx: OperateCtx, target_dir: Path) -> list[tuple[str, str]]:
    env = get_env()
    target_dir = Path(target_dir)
    mctx = ctx.monitoring_ctx()

    write_file(target_dir / _OTEL, render(env, "monitoring/otel-collector.yaml.j2", mctx))
    write_file(target_dir / _HEALTH, render(env, "monitoring/health.json.j2", mctx))

    return [(_OTEL, "monitoring"), (_HEALTH, "monitoring")]


__all__ = ["emit"]
