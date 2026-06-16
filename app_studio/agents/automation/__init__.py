"""automation — the A3_AUTOMATION composition (P4b, D7 canonical A3).

A3 is NOT a separate stack (§03.3): it is the PROVEN A1 backend + a job/worker/scheduler
runtime + a connector framework + a config-driven control UI + the orthogonal owner flag
(D7 Axis 2). One pipeline, one more pack.

``compose(spec, target_dir, owner)`` runs the A3-specific tiers ON TOP of an already-emitted
A1 backend (studio.py emits ``server/`` first via the backend pipeline, then calls this):

    worker_emitter.emit(backend, dir)        → server/app/jobs/* (queue + worker + scheduler
                                               + typed task handlers) + the control API
    connector_emitter.emit(spec, dir)         → server/app/connectors/* (one fail-closed,
                                               rate-limited, ref-secret adapter per integration)
    control_ui_emitter.emit(spec, backend,dir) → admin/* (dashboard listing connectors/jobs/
                                               runs/schedules, consuming the typed seam)
    owner_overlay.apply(spec, dir, owner)     → owner=client: white-label admin theme + tenant mw

Every tier is DETERMINISTIC + OFFLINE + secret-free. Connector credentials are read BY
REFERENCE (fail-closed), never inline. No AI client is imported anywhere in this package
(Zone Z0 control + Z1 template emitters only).

Lane: D3-RIG-APP-STUDIO-V1 (P4b — A3_AUTOMATION).
"""
from __future__ import annotations

from pathlib import Path

from ..backend import resolve_backend
from . import (
    connector_emitter,
    control_ui_emitter,
    owner_overlay,
    worker_emitter,
)


def compose(spec, target_dir: Path, owner: str = "RIG-internal") -> list[str]:
    """Run the A3 automation composition over an already-emitted A1 backend.

    Precondition: the A1 backend has emitted ``server/openapi.json`` (studio.py runs the
    backend pipeline before this). Returns the sorted list of A3-specific relative paths
    written (the jobs tier, connectors, control UI, and any owner overlay).

    Deterministic: same spec + owner → byte-identical A3 subtree.
    """
    target_dir = Path(target_dir)
    backend = resolve_backend(spec)
    auth_required = getattr(backend, "auth", None) is not None

    files: list[str] = []

    # 1) The job/worker/scheduler runtime + the typed automation control API (wired into main.py).
    files.extend(worker_emitter.emit(backend, target_dir))
    # 1b) Re-dump the STATIC OpenAPI seam to include the now-wired automation control ops
    #     (list_jobs / list_connectors / list_schedules / list_runs). The A1 backend emitted
    #     server/openapi.json BEFORE the automation router existed; this deterministic re-dump
    #     pass adds the control-API ops to the static seam so they appear in the seam every
    #     consumer keys off — and the control UI below reads the UPDATED seam.
    from ..backend.openapi_emitter import inject_automation_control_ops
    files.extend(inject_automation_control_ops(target_dir))
    # 2) The connector framework: one fail-closed, ref-secret adapter per integration.
    files.extend(connector_emitter.emit(spec, target_dir))
    # 3) The config-driven control UI listing connectors/jobs/runs/schedules (seam consumer).
    files.extend(control_ui_emitter.emit(spec, backend, target_dir, auth_required=auth_required))
    # 4) The owner flag: owner=client adds white-label admin theme + tenant scoping; else nothing.
    files.extend(owner_overlay.apply(spec, target_dir, owner))

    return sorted(set(files))


__all__ = ["compose"]
