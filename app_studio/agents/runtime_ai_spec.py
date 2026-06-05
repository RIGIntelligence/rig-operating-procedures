"""runtime_ai_spec.py — the Z3 runtime-AI feature (D4) — the A2 product surface (05 §4a).

This is the A2 (AI product) archetype's first-class surface and the opt-in capability flag
A1/A3/A4 may switch on (D4 / D7). It models a runtime-AI feature: the shipped artifact
calls a model AT ITS OWN RUNTIME, always sandboxed, cache-fronted, rate-limited, and
FAIL-CLOSED — and never in the generator's Z0/Z1/Z2 path.

Carries NO model handle (05 §4a): only pins, references, and policy. The schema is
compile-time data; the call happens in the artifact, not the generator.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuntimeAISpec:
    feature: str                  # "chat" | "rag" | "agent" | "intelligence" | "assistant"
    fail_closed_fallback: str     # deterministic behavior when model unavailable/over-budget
                                  #   (REQUIRED — there is no "fail-open"; empty value is a hard reject)
    cache_policy: str = "content_addressed"   # runtime completion cache (cost + determinism-of-record)
    rate_limit: tuple[tuple[str, str], ...] = ()   # frozen rate-limit config (requests/window, token budget)
    slo: tuple[tuple[str, str], ...] = ()          # latency / availability SLO this feature must meet
    provider_secret_ref: str = ""  # vault REFERENCE to the model credential — never the value
    sandbox: str = "subprocess_no_egress_default"  # isolation profile for the runtime call
    model_id: str = ""            # runtime model pin (separate from the compile-time AI pin)


def runtime_ai_to_dict(r: "RuntimeAISpec") -> dict:
    """Canonical dict (05 §9). rate_limit/slo sorted by key for byte-stability."""
    return {
        "feature": r.feature,
        "fail_closed_fallback": r.fail_closed_fallback,
        "cache_policy": r.cache_policy,
        "rate_limit": [[k, v] for k, v in sorted(r.rate_limit, key=lambda kv: kv[0])],
        "slo": [[k, v] for k, v in sorted(r.slo, key=lambda kv: kv[0])],
        "provider_secret_ref": r.provider_secret_ref,
        "sandbox": r.sandbox,
        "model_id": r.model_id,
    }


__all__ = ["RuntimeAISpec", "runtime_ai_to_dict"]
