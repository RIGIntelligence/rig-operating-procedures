"""integration_spec.py — typed integrations, replacing list[str] (05 §4).

Today integrations are bare strings; enough to flip a template boolean but not enough
to render a real integration deterministically (Stripe needs a webhook secret ref, a
price-id slot, a portal return URL). D1 makes Stripe a RIG-owned deterministic template,
so it needs typed config.

Invariants (05 §4):
  - `secret_refs` holds REFERENCES, never values (Round-1 secrets KPI).
  - `config` is a tuple-of-pairs (hashable; serialization order fixed, sorted by key).
  - Runtime AI is NOT an integration kind for the artifact's logic; the OPENAI kind only
    governs a deploy-time credential. The runtime-AI feature is RuntimeAISpec (05 §4a).

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class IntegrationKind(str, Enum):
    AUTH     = "auth"
    STRIPE   = "stripe"      # D1: own MIT template (checkout + webhooks + portal) — A4 billing
    POSTGRES = "postgres"    # own DB, not a vendor
    SUPABASE = "supabase"    # kept for the frontend-direct variant
    OPENAI   = "openai"      # deploy-time credential ONLY; runtime AI lives in RuntimeAISpec (§4a)
    EMAIL    = "email"
    SMS      = "sms"


@dataclass(frozen=True)
class IntegrationSpec:
    kind: IntegrationKind
    config: tuple[tuple[str, str], ...] = ()   # frozen key→value (tuple-of-pairs, hashable)
    secret_refs: tuple[str, ...] = ()          # vault REFERENCES only — never values


def integration_to_dict(i: "IntegrationSpec") -> dict:
    """Canonical dict (05 §9). config sorted by key for byte-stability."""
    return {
        "kind": i.kind.value,
        "config": [[k, v] for k, v in sorted(i.config, key=lambda kv: kv[0])],
        "secret_refs": list(i.secret_refs),
    }


# Map the legacy bare-string integration names → IntegrationKind, so parse() can keep
# producing the same detection output while upgrading the in-memory model to typed.
_LEGACY_NAME_TO_KIND = {
    "auth": IntegrationKind.AUTH,
    "stripe": IntegrationKind.STRIPE,
    "supabase": IntegrationKind.SUPABASE,
    "postgres": IntegrationKind.POSTGRES,
    "openai": IntegrationKind.OPENAI,
    "sendgrid": IntegrationKind.EMAIL,
    "email": IntegrationKind.EMAIL,
    "twilio": IntegrationKind.SMS,
    "sms": IntegrationKind.SMS,
}


def integration_from_legacy_name(name: str) -> "IntegrationSpec":
    """Build a typed IntegrationSpec from a legacy bare-string integration name."""
    kind = _LEGACY_NAME_TO_KIND.get(name)
    if kind is None:
        raise ValueError(f"Unknown integration name '{name}' — not in the closed IntegrationKind set")
    return IntegrationSpec(kind=kind)


__all__ = [
    "IntegrationKind",
    "IntegrationSpec",
    "integration_to_dict",
    "integration_from_legacy_name",
]
