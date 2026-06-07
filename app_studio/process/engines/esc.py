"""engines/esc.py — ESC: evidence-to-spec claims generator (Phase 6B).

Deterministic, offline. Turns a list of sourced claims into a ResearchPacket the harness
accepts (non-empty claims, each with claim + source; confidence in [0,1]). REUSES contracts/v1.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from typing import Any

from ...contracts.v1 import Claim, ResearchPacket
from ._base import EngineError


def esc_generate(claims: list[dict[str, Any]], *, mission_id: str) -> ResearchPacket:
    """Build a ResearchPacket from claim dicts {claim, source, confidence}. Raises EngineError
    on empty input, a missing source, or a confidence outside [0,1]."""
    if not claims:
        raise EngineError("ESC: at least one sourced claim is required")
    built: list[Claim] = []
    for i, c in enumerate(claims, start=1):
        claim_text = c.get("claim")
        source = c.get("source")
        if not claim_text or not source:
            raise EngineError(f"ESC: claim {i} needs both 'claim' and 'source'")
        conf = c.get("confidence", 1.0)
        if not (0.0 <= float(conf) <= 1.0):
            raise EngineError(f"ESC: claim {i} confidence {conf} not in [0,1]")
        built.append(Claim(claim=claim_text, source=source, confidence=float(conf)))
    return ResearchPacket(mission_id=mission_id, claims=built)


__all__ = ["esc_generate", "EngineError"]
