"""persona/recall.py — governed retrieval: a sealed persona recalls only what it may, sourced.

Ties the two spines together (RIG = Retrieval Interleaved Generation): a SealedPersona retrieves
through its own memory_scope (namespace firewall) via query-type routing, and every returned
claim is grounded (source-per-claim). This is the entry point a persona's generation step calls
before it speaks — "personas know when to ask, and weave retrieved facts into output."

Routing (Evidence Substrate card, "Retrieval routing by query type"):
    build      -> SkillGraph, ProceduralMemory, CodeGraph
    strategy   -> EvidenceGraph, ForecastGraph, DecisionGraph
    fact_check -> EvidenceGraph, SourceGraph
    content    -> Semantic, MemoryResidue, OutcomeGraph
"""
from __future__ import annotations

from .evidence import Claim, EvidenceStore, ground, read_scoped
from .loader import SealedPersona

ROUTES: dict[str, tuple[str, ...]] = {
    "build": ("SkillGraph", "ProceduralMemory", "CodeGraph"),
    "strategy": ("EvidenceGraph", "ForecastGraph", "DecisionGraph"),
    "fact_check": ("EvidenceGraph", "SourceGraph"),
    "content": ("Semantic", "MemoryResidue", "OutcomeGraph"),
}


class UnknownQueryType(Exception):
    """Raised when a recall is asked to route a query type with no defined graph route."""


def route_for(query_type: str) -> tuple[str, ...]:
    """Return the ordered graph layers a query type consults. Raises on unknown type."""
    layers = ROUTES.get(query_type)
    if layers is None:
        raise UnknownQueryType(f"no retrieval route for query_type {query_type!r}")
    return layers


def governed_recall(persona: SealedPersona, store: EvidenceStore, query: str,
                    query_type: str = "fact_check") -> list[Claim]:
    """Retrieve for a sealed persona: scope-firewalled read + every claim grounded.

    - Routing is validated (UnknownQueryType on a bad type).
    - read_scoped enforces the namespace firewall against the persona's harness memory_scope
      (cross-scope -> ScopeViolation, raised from evidence.read_scoped).
    - Every returned claim is ground()-checked, so an unsourced claim can never reach generation.
    """
    route_for(query_type)  # validate the route up front
    scope = persona.harness.memory_scope
    claims = read_scoped(store, scope, scope, query)
    return [ground(c) for c in claims]
