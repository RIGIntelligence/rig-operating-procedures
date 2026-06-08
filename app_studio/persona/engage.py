"""persona/engage.py — one governed call: a persona does a unit of work, sealed.

The entry point a swarm / Hermes / the IDE calls to put a sealed persona to work. It sequences
the whole governed loop so callers can't skip a gate:

    governed_recall (scope-firewalled, grounded)
      -> apply L4 procedural method (methodology archetype, not impersonation)
      -> caller composes the artifact from grounded claims
      -> deliver (claims grounded + gates passed -> sealed DeliveryProof)

`engage` returns the full Engagement (recalled evidence + applied method + delivery ProofPacket).
It never invents facts: the artifact must be built from the returned grounded claims, and delivery
re-checks grounding + gates. A persona with no relevant evidence returns an empty recall — the
caller decides whether that is deliverable (it usually is not: no claim, no delivery).
"""
from __future__ import annotations

from dataclasses import dataclass

from .delivery import DeliveryProof, deliver
from .evidence import Claim, EvidenceStore
from .loader import SealedPersona
from .procedural import apply_method
from .recall import governed_recall


@dataclass(frozen=True)
class Engagement:
    """The sealed record of one persona work-unit: what it knew, the method it ran, what it sealed."""

    persona_id: str
    query: str
    recalled: tuple[Claim, ...]
    method_name: str
    method_steps: tuple[str, ...]
    delivery: DeliveryProof


def engage(
    persona: SealedPersona,
    store: EvidenceStore,
    query: str,
    *,
    query_type: str = "fact_check",
    method_name: str = "",
    compose=None,
    gate_results: tuple[tuple[str, bool], ...] = (),
) -> Engagement:
    """Run a persona's governed work loop and seal a DeliveryProof.

    `compose(claims, steps) -> str` builds the artifact from the grounded recall + method steps
    (default: a deterministic citation of the recalled claims). Delivery re-enforces grounding +
    gates, so the Engagement's proof is real, not asserted.
    """
    recalled = tuple(governed_recall(persona, store, query, query_type=query_type))
    steps = apply_method(persona, method_name) if method_name else ()

    if compose is not None:
        artifact = compose(recalled, steps)
    else:
        cites = " ".join(f"[{c.source.id}] {c.text}" for c in recalled if c.source)
        method_note = f" (method: {method_name} -> {', '.join(steps)})" if steps else ""
        artifact = f"{persona.harness.id}: {cites}{method_note}".strip()

    proof = deliver(persona, artifact, list(recalled), gate_results=gate_results)
    return Engagement(
        persona_id=persona.harness.id,
        query=query,
        recalled=recalled,
        method_name=method_name,
        method_steps=steps,
        delivery=proof,
    )
