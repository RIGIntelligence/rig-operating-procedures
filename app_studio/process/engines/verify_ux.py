"""engines/verify_ux.py — VERIFY-UX: test-plan generator (Phase 6B).

Deterministic, offline. Turns a list of executable checks into a TestPlanPacket the harness
accepts (non-empty checks, each with id + command + expected). REUSES contracts/v1.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from typing import Any

from ...contracts.v1 import TestCheck, TestPlanPacket
from ._base import EngineError


def verify_ux_generate(checks: list[dict[str, Any]], *, mission_id: str) -> TestPlanPacket:
    """Build a TestPlanPacket from check dicts {id, command, expected}. Raises EngineError on
    empty input or a check missing id/command/expected."""
    if not checks:
        raise EngineError("VERIFY-UX: at least one check is required")
    built: list[TestCheck] = []
    for i, c in enumerate(checks, start=1):
        cid, cmd, exp = c.get("id"), c.get("command"), c.get("expected")
        if not cid or not cmd or not exp:
            raise EngineError(f"VERIFY-UX: check {i} needs id + command + expected")
        built.append(TestCheck(id=cid, command=cmd, expected=exp))
    return TestPlanPacket(mission_id=mission_id, checks=built)


__all__ = ["verify_ux_generate", "EngineError"]
