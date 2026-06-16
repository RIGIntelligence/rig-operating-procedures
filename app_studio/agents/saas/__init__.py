"""saas — the A4_SAAS full-stack composition (P4a, D7 canonical A4).

A4 is NOT a separate stack (§03.4): it is the PROVEN A1 backend + a frontend tier
generated FROM the A1 OpenAPI seam + an own deterministic Stripe billing template (D1)
+ the orthogonal owner flag (D7 Axis 2). One pipeline, one more pack.

``compose(spec, target_dir)`` runs the A4-specific tiers ON TOP of an already-emitted A1
backend (studio.py emits ``server/`` first via the backend pipeline, then calls this):

    openapi_ts_client_emitter.emit(dir)   → frontend/lib/api/*  (typed client FROM seam)
    frontend_emitter.emit(spec, dir)       → frontend/ app shell + auth login surface
    billing_emitter.emit(spec, dir)        → server billing path + A4-S1 slot + keys-only env
    owner_overlay.apply(spec, dir, owner)  → owner=client: white-label tokens + tenant mw

Every tier is DETERMINISTIC + OFFLINE + secret-free. The TS client's method set is
EXACTLY the seam's operationId set (consistency proven by the A4 regression gate). No AI
client is imported anywhere in this package (Zone Z0 control + Z1 templates only).

Lane: D3-RIG-APP-STUDIO-V1 (P4a — A4_SAAS).
"""
from __future__ import annotations

from pathlib import Path

from . import (
    billing_emitter,
    frontend_emitter,
    openapi_ts_client_emitter,
    owner_overlay,
)


def compose(spec, target_dir: Path, owner: str = "RIG-internal") -> list[str]:
    """Run the A4 full-stack composition over an already-emitted A1 backend.

    Precondition: the A1 backend has emitted ``server/openapi.json`` (studio.py runs the
    backend pipeline before this). Returns the sorted list of A4-specific relative paths
    written (the TS client, frontend shell, billing module, and any owner overlay).

    Deterministic: same spec + owner → byte-identical A4 subtree.
    """
    target_dir = Path(target_dir)
    files: list[str] = []

    # 1) The typed TS client FROM the backend seam (the consistency-bound seam consumer).
    files.extend(openapi_ts_client_emitter.emit(target_dir))
    # 2) The Next app frontend shell + auth login surface (consumes the client).
    files.extend(frontend_emitter.emit(spec, target_dir))
    # 3) The own deterministic Stripe billing module (D1) — path + A4-S1 slot + keys-only env.
    files.extend(billing_emitter.emit(spec, target_dir))
    # 4) The owner flag: owner=client adds white-label + tenant scoping; RIG-internal adds nothing.
    files.extend(owner_overlay.apply(spec, target_dir, owner))

    return sorted(set(files))


__all__ = ["compose"]
