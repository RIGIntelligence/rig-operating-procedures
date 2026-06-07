"""mission/mission.py — a mission's state, DERIVED from its packet chain (Phase 2).

Anti-drift principle (Anchor Gate-3, verified-not-counted): mission progress is NOT a separate
mutable counter that could lie. It is computed from what is actually sealed on disk — the
PacketStore chain + the DoneContract.md file. `mission.json` holds only static metadata
(missionId/objective/owner) written at `new`; it never records "current stage".

Sealing goes through the Guard (fail-closed stage order) AND the PacketStore (append-only,
hash-chained) — two independent gates. A seal that the guard refuses raises GuardDenied before
anything is written.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from ..contracts.packet_store import PacketStore
from ..contracts.v1 import BasePacket
from ..process.guard import Guard
from ..process.next_action import next_action
from ..process.rules import packet_order

MISSION_META = "mission.json"
MISSION_SCHEMA = "rig-mission/1"


class GuardDenied(Exception):
    """Raised when the Guard refuses a seal (out of order, re-seal, unknown, skip)."""


class Mission:
    def __init__(self, mission_dir: str | Path) -> None:
        self.dir = Path(mission_dir)
        self.store = PacketStore(self.dir)
        self.guard = Guard()

    # ── lifecycle ───────────────────────────────────────────────────────────────────────
    @classmethod
    def new(cls, mission_dir: str | Path, mission_id: str, objective: str, owner: str = "RIG") -> "Mission":
        d = Path(mission_dir)
        d.mkdir(parents=True, exist_ok=True)
        (d / MISSION_META).write_text(
            json.dumps(
                {"schema": MISSION_SCHEMA, "missionId": mission_id, "objective": objective, "owner": owner},
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return cls(d)

    def meta(self) -> dict[str, Any]:
        p = self.dir / MISSION_META
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    # ── derived state ───────────────────────────────────────────────────────────────────
    def sealed_stages(self) -> list[str]:
        """packetOrder tokens that are actually sealed: a JSON packet present in the chain,
        or DoneContract.md present on disk. Returned in canonical order."""
        order = packet_order()
        chained = set(self.store.packet_names())  # discriminator names, e.g. "IntentPacket"
        out: list[str] = []
        for token in order:
            if token.endswith(".json"):
                if token[: -len(".json")] in chained:
                    out.append(token)
            elif (self.dir / token).exists():
                out.append(token)
        return out

    def seal_packet(self, packet: BasePacket) -> dict[str, Any]:
        """Guard-checked, append-only seal. Raises GuardDenied if the stage isn't legal now."""
        stage = f"{getattr(packet, 'packet')}.json"
        decision = self.guard.can_seal(stage, self.sealed_stages())
        if not decision.allowed:
            raise GuardDenied(decision.reason)
        return self.store.append(packet)

    def state(self) -> dict[str, Any]:
        sealed = self.sealed_stages()
        na = next_action(sealed)
        chain_present = (self.dir / ".rig" / "packet_chain.json").exists()
        chain_failures = self.store.verify_chain() if chain_present else []
        return {
            "missionId": self.meta().get("missionId"),
            "objective": self.meta().get("objective"),
            "sealedStages": sealed,
            "next": na.stage,
            "nextAction": na.to_dict(),
            "chainOk": chain_failures == [],
            "chainFailures": chain_failures,
        }


__all__ = ["Mission", "GuardDenied", "MISSION_META", "MISSION_SCHEMA"]
