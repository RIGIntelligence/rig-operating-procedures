"""contracts/v1/base.py — the typed packet base (RIG Operating Procedures, Phase 1).

ONE SYSTEM with the v1000 harness. The harness (`checks/rig_v1000_harness.py`) reads
packets as raw JSON dicts keyed in **camelCase** (`missionId`, `successCriteria`,
`criticalCapabilities`, `commandOutputs`, `hashChain`, ...). These typed models exist so
the same packets can be *constructed* and *serialized* in Python and land as byte-identical
camelCase JSON the harness already validates — typed layer in, harness gate out, no second
schema to drift.

Design laws (do not violate without an explicit decision):

  L1  SHAPE vs POLICY. These models validate **shape + intrinsic field constraints**
      (types, required-ness, a confidence in [0,1], a hash that looks like a hash). They do
      NOT encode policy thresholds that live in `contracts/rig_v1000_rules.json`
      (min grill cycles, the allowed route set, the 3-5 critical-set bounds). Those stay in
      rules.json so there is ONE source of truth. A model that re-hardcodes "minCycles=3"
      would fork the contract — forbidden.

  L2  CAMEL ALIASES ARE MECHANICAL. Field names are snake_case Python; the wire form is
      camelCase via `alias_generator=to_camel`. The generator is mechanical (no per-field
      hand mapping) so there is no place for a typo to silently diverge from the harness key.
      The two JSON-reserved keys (`from`/`to` in a transition) carry explicit aliases.

  L3  REUSE proof, never fork. Canonicalization + hashing route through
      `app_studio.proof._canonical_json` (sorted keys, tight separators, ensure_ascii=False),
      the SAME function the proof backbone and the harness use. `packet_sha256()` here is the
      same self-hash recipe used by `proof.py` (hash over the canonical object).

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

import hashlib
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from ...proof import _canonical_json  # REUSE — never fork the canonical form (L3)

# Policy thresholds live in rules.json (L1). The *allowed route set* is mirrored here only as
# a shape Literal so a typed PlanPacket can't carry "B9"; the harness remains the authority
# that a route is required and that PlanPacket/EvolveRoutePacket routes agree. Keep this list
# identical to rules.json "routes" — if rules.json gains a route, widen this Literal too.
RouteLiteral = Literal["B1", "B2", "B3", "B4"]


class BasePacket(BaseModel):
    """Common config + canonical/serialization helpers for every typed packet.

    - `extra="forbid"`: an unknown field is a construction error (matches BuildCard/ToolCall
      strictness — a packet is executed, not loosely read).
    - `frozen=True`: packets are immutable evidence once built.
    - `populate_by_name=True`: callers may pass either snake_case (`mission_id`) or the
      camelCase alias (`missionId`) — loading a real harness JSON file works directly.
    - `alias_generator=to_camel`: snake_case attr -> camelCase wire key (L2).
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        populate_by_name=True,
        alias_generator=to_camel,
    )

    def to_packet_dict(self) -> dict[str, Any]:
        """The camelCase dict the harness consumes. by_alias=True is mandatory (L2);
        None is kept (an explicit `previous: null` in a hash chain is meaningful)."""
        return self.model_dump(by_alias=True, exclude_none=False)

    def to_canonical(self) -> str:
        """Deterministic canonical JSON string (sorted keys, tight separators) — the exact
        function the proof backbone + harness use (L3)."""
        return _canonical_json(self.to_packet_dict())

    def packet_sha256(self) -> str:
        """sha256 over the canonical packet — same recipe as proof.packet_sha256."""
        return hashlib.sha256(self.to_canonical().encode("utf-8")).hexdigest()


__all__ = ["BasePacket", "RouteLiteral"]
