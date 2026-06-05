"""_ctx.py — derive the frozen, provider-agnostic TargetContext from an AppSpec (P6).

Zone Z0. Reuses the P5 operate context (same deterministic port + @sha256-pinned image
reference) so the cloud floor sits on the SAME portable substrate the operate bundle
already emitted — then derives the secret NAMES the running app reads by reference. No
provider token, no secret value, no wall-clock: same spec → byte-identical TargetContext.

The secret NAMES are derived deterministically from the spec's integrations + backend
(DATABASE_URL always; per-integration tokens by reference). They are NAMES only — the
floor and every adapter write them by reference, the operator injects values at arm time.

Lane: D3-RIG-APP-STUDIO-V1 (P6 — cloud target adapter system).
"""
from __future__ import annotations

from .base import TargetContext
from ..operate._ctx import build_ctx as _build_operate_ctx


def _secret_refs(spec) -> tuple[str, ...]:
    """The env-var NAMES the running app reads by reference (sorted, deterministic).

    Always includes DATABASE_URL (the backend spine reads it). Each typed integration
    contributes its reference-name(s); a per-kind token name is derived structurally
    (``{KIND}_API_TOKEN`` / the Stripe pair) — NAMES only, never values.
    """
    names: set[str] = {"DATABASE_URL"}

    integrations = getattr(spec, "integrations", ()) or ()
    for integ in integrations:
        kind = getattr(getattr(integ, "kind", None), "value", None)
        if kind is None:
            continue
        # Honor any explicit secret references the IntegrationSpec already declares.
        for ref in getattr(integ, "secret_refs", ()) or ():
            names.add(ref)
        if kind == "stripe":
            names.update({"STRIPE_API_KEY", "STRIPE_WEBHOOK_SECRET"})
        elif kind == "auth":
            names.add("JWT_SECRET")
        elif kind in ("openai",):
            names.add("AI_PROVIDER_API_KEY")
        elif kind in ("email", "sms", "supabase", "postgres"):
            names.add(f"{kind.upper()}_API_TOKEN")

    # A runtime-AI app (A2 or the capability flag) reads its provider credential by ref.
    if getattr(spec, "runtime_ai", None) is not None:
        names.add("AI_PROVIDER_API_KEY")

    return tuple(sorted(names))


def build_target_context(spec) -> TargetContext:
    """Derive the frozen provider-agnostic TargetContext from a parsed AppSpec.

    Deterministic + offline. ``stateful`` is True iff the app has a backend (it owns a
    Postgres → a persistent volume on a stateful target). ``replicas`` defaults to 1.
    """
    op = _build_operate_ctx(spec)  # same deterministic port + @sha256-pinned image
    stateful = bool(getattr(spec, "has_backend", False) or getattr(spec, "backend", None))

    return TargetContext(
        app_name=op.app_name,
        app_slug=op.app_slug,
        app_port=op.app_port,
        image_ref=op.image_ref,
        replicas=1,
        stateful=stateful,
        secret_refs=_secret_refs(spec),
        primary_region="iad",
    )


__all__ = ["build_target_context", "_secret_refs"]
