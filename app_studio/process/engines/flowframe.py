"""engines/flowframe.py — FLOWFRAME: UX workflow generator (Phase 6B).

Deterministic, offline. Turns screens + workflow transitions into a UXWorkflowPacket that
satisfies the harness no-orphan-screens rule: every screen id must be referenced by some
transition's from/to. REUSES contracts/v1 (Transition uses from_/to_ attrs with from/to aliases).

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from typing import Any

from ...contracts.v1 import Screen, Transition, UXWorkflowPacket, Workflow
from ._base import EngineError


def flowframe_generate(
    *,
    mission_id: str,
    screens: list[dict[str, Any]],
    workflows: list[dict[str, Any]],
) -> UXWorkflowPacket:
    """Build a UXWorkflowPacket. Raises EngineError if any screen lacks id/stateTransition, or
    any screen is an orphan (not referenced by any transition's from/to)."""
    if not screens:
        raise EngineError("FLOWFRAME: at least one screen is required")

    screen_objs: list[Screen] = []
    screen_ids: set[str] = set()
    for s in screens:
        sid = s.get("id")
        st = s.get("state_transition") or s.get("stateTransition")
        if not sid or not st:
            raise EngineError(f"FLOWFRAME: screen {s!r} needs id + state_transition")
        screen_ids.add(sid)
        screen_objs.append(Screen(id=sid, name=s.get("name", ""), state_transition=st))

    wf_objs: list[Workflow] = []
    referenced: set[str] = set()
    for w in workflows:
        trans: list[Transition] = []
        for t in w.get("transitions", []):
            frm = t.get("from") or t.get("from_")
            to = t.get("to") or t.get("to_")
            if not frm or not to:
                raise EngineError(f"FLOWFRAME: transition {t!r} needs from + to")
            referenced.add(frm)
            referenced.add(to)
            trans.append(Transition.model_validate({"from": frm, "to": to, "event": t.get("event", "")}))
        wf_objs.append(Workflow(id=w["id"], transitions=trans))

    orphans = sorted(screen_ids - referenced)
    if orphans:
        raise EngineError(f"FLOWFRAME: orphan screens (no transition references): {orphans}")

    return UXWorkflowPacket(mission_id=mission_id, screens=screen_objs, workflows=wf_objs)


__all__ = ["flowframe_generate", "EngineError"]
