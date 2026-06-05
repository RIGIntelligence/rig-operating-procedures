"""card_schema.py — the unit of work: a BuildCard (05 §7).

A card is "build one slice of an AppSpec." It is the unit `node`↔`card_id` keys the
event stream by (EVENT-SCHEMA.md §5), what the spectator surface renders one row per,
and what the GEV loop iterates.

Pydantic (FLAG resolved → Pydantic, 05 §7/§12): a card is EXECUTED, not just read, so it
should reject malformed input at construction like ToolCall does. `extra="forbid"`,
`frozen=True` to match ToolCall's strictness.

node ↔ card identity (EVENT-SCHEMA.md §5): `node = f"{card_id}:{slice_kind}"`, so the
node↔card relation is reconstructable from any event with no side table.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict

from ..agents.spec_parser import Archetype, Owner


class BuildCard(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    card_id: str                      # stable, e.g. "a1-models-User" (D7 letters)
    archetype: Archetype              # A1_BACKEND | A2_AI_PRODUCT | A3_AUTOMATION | A4_SAAS
    owner: Owner                      # rig_internal | client (D7 orthogonal flag)
    slice_kind: str                   # scaffold | model | endpoint | migration
                                      # | frontend_page | integration | ai_slot | runtime_ai
    target: str                       # the spec node this card builds (ModelSpec.name, ...)
    spec_hash: str                    # binds card → the AppSpec it came from
    tool_allowlist_ref: str           # which allowlist version governs this card
    done_contract_ref: str            # the acceptance subset this card must satisfy
    determinism_tier: str             # byte | cached_property | runtime_fail_closed
    inputs: dict = {}                 # frozen at dispatch; the only data the card sees
    ai_slot_id: Optional[str] = None  # set iff slice_kind == "ai_slot"
    depends_on: tuple[str, ...] = ()  # card_ids that must complete first (dep-sequenced)
    proof_required: tuple[str, ...] = ()   # gate names this card must emit proof for

    @property
    def node(self) -> str:
        """The stream coordinate (EVENT-SCHEMA.md §5): node = card_id:slice_kind."""
        return f"{self.card_id}:{self.slice_kind}"


__all__ = ["BuildCard"]
