"""engines/planforge_engine.py — PLANFORGE: plan chunker (Phase 6B).

Deterministic, offline. Turns a route + chunk specs into a PlanPacket where every chunk is
independently verifiable (id + acceptanceCheck + proofCommand), satisfying the harness plan rule.
Optionally annotates chunk energy via the existing planforge.energy.E_plan when importable, but
never blocks on it here (the energy GATE lives in Phase 4). REUSES contracts/v1.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from typing import Any

from ...contracts.v1 import PlanChunk, PlanPacket
from ...process.rules import load_rules
from ._base import EngineError


def _routes() -> list[str]:
    return list(load_rules().get("routes", ["B1", "B2", "B3", "B4"]))


def planforge_generate(
    *,
    mission_id: str,
    route: str,
    chunks: list[dict[str, Any]],
    planned_outward_actions: list[str] | None = None,
) -> PlanPacket:
    """Build a PlanPacket. Raises EngineError on a bad route, empty chunks, or a chunk missing
    id/acceptance_check/proof_command."""
    if route not in _routes():
        raise EngineError(f"PLANFORGE: route {route!r} not in {_routes()}")
    if not chunks:
        raise EngineError("PLANFORGE: at least one chunk is required")

    built: list[PlanChunk] = []
    for i, c in enumerate(chunks, start=1):
        cid = c.get("id")
        acc = c.get("acceptance_check") or c.get("acceptanceCheck")
        proof = c.get("proof_command") or c.get("proofCommand")
        if not cid or not acc or not proof:
            raise EngineError(f"PLANFORGE: chunk {i} needs id + acceptance_check + proof_command")
        built.append(PlanChunk(
            id=cid, description=c.get("description", ""),
            acceptance_check=acc, proof_command=proof, independently_verifiable=True,
        ))

    return PlanPacket(
        mission_id=mission_id, route=route, chunks=built,
        planned_outward_actions=list(planned_outward_actions or []),
    )


__all__ = ["planforge_generate", "EngineError"]
