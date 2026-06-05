"""ai_slot.py — every COMPILE-TIME AI hole, declared (05 §5 / Z2).

The heart of FORK-2 / D4: the schema must ENUMERATE every place AI writes code AT COMPILE
TIME so the generator can cache, replay, and property-test exactly those holes — and prove
everything else is deterministic. Z2, distinct from the Z3 RuntimeAISpec (05 §4a).

The contract is the wall: the AI is handed `signature` + `invariants` + `fixtures` and must
produce <= max_lines that compile, typecheck, pass property tests, and match golden fixtures
— or the slot FAILS the build (never shipped unverified).

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SlotContract:
    signature: str                # exact typed signature the AI must fill (det boundary)
    input_types: tuple[str, ...] = ()
    output_type: str = "None"
    invariants: tuple[str, ...] = ()        # property-test predicates (named, not prose)
    fixtures: tuple[str, ...] = ()          # golden input→output cases for the golden compare
    forbidden_imports: tuple[str, ...] = () # AI may not reach for these (blast radius)


@dataclass(frozen=True)
class AISlotSpec:
    id: str                       # stable slot id, e.g. "ep_custom_recommend_body"
    kind: str                     # "endpoint_body" | "business_fn" | "validation_rule"
    target: str                   # where it lands: EndpointSpec.operation_id or fn name
    contract: SlotContract        # what the AI output MUST satisfy (property tests)
    max_lines: int = 50           # FORK-2: AI writes 20–50 line holes, not programs
    cache_key: str = ""           # = sha256(prompt + model_id + params + contract); 05 §9


def slot_contract_to_dict(c: "SlotContract") -> dict:
    return {
        "signature": c.signature,
        "input_types": list(c.input_types),
        "output_type": c.output_type,
        "invariants": list(c.invariants),
        "fixtures": list(c.fixtures),
        "forbidden_imports": list(c.forbidden_imports),
    }


def ai_slot_to_dict(s: "AISlotSpec") -> dict:
    """Canonical dict (05 §9)."""
    return {
        "id": s.id,
        "kind": s.kind,
        "target": s.target,
        "contract": slot_contract_to_dict(s.contract),
        "max_lines": s.max_lines,
        "cache_key": s.cache_key,
    }


__all__ = ["SlotContract", "AISlotSpec", "slot_contract_to_dict", "ai_slot_to_dict"]
