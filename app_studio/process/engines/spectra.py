"""engines/spectra.py — SPECTRA: spec generator (Phase 6B).

Deterministic, offline. Turns acceptance criteria + a det/agentic boundary + 3-5 critical
capabilities into a SpecPacket. The 3-5 bound is enforced by REUSING app_studio.critical's
critical_set_gate (one source of truth for the bound). REUSES contracts/v1.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from typing import Any

from ...contracts.v1 import CriticalCapability, DeterministicBoundary, SpecPacket
from ...critical import critical_set_gate
from ._base import EngineError


def spectra_generate(
    *,
    mission_id: str,
    acceptance_criteria: list[str],
    deterministic: list[str],
    agentic: list[str],
    critical_capabilities: list[dict[str, Any]],
    planned_outward_actions: list[str] | None = None,
) -> SpecPacket:
    """Build a SpecPacket. Raises EngineError if acceptance criteria are empty or the critical
    set is not 3-5 valid capabilities (checked via the shared critical_set_gate)."""
    if not acceptance_criteria:
        raise EngineError("SPECTRA: acceptanceCriteria must be non-empty")

    gate = critical_set_gate(critical_capabilities)  # 3-5 bound + verifyCommand presence
    if not gate.ok:
        raise EngineError(f"SPECTRA: critical set invalid: {'; '.join(gate.failures)}")

    caps = [
        CriticalCapability(
            id=c["id"], statement=c.get("statement", ""),
            verify_command=c.get("verify_command") or c.get("verifyCommand", ""),
        )
        for c in critical_capabilities
    ]
    return SpecPacket(
        mission_id=mission_id,
        acceptance_criteria=list(acceptance_criteria),
        deterministic_boundary=DeterministicBoundary(deterministic=list(deterministic), agentic=list(agentic)),
        planned_outward_actions=list(planned_outward_actions or []),
        critical_capabilities=caps,
    )


__all__ = ["spectra_generate", "EngineError"]
