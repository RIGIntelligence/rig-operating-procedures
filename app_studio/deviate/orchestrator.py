"""deviate/orchestrator.py — DES gate ordering + composite verdict (Master Build Card §4, §6.1).

Non-negotiable order: Physics state gates (L3, ±30σ) FIRST — a single L3 BLOCK short-circuits
everything below. Then Cognitive (L1) + Nature (L2) soft σ scoring → composite RIG-L → detonation
gate (tier × patent). Emits the §6.1 result-packet.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from .core.math import detonation_gate, escalation_cost, rig_l_composite, rig_l_label
from .core.base import EngineScore
from .engines.registry import resolve_engines


@dataclass
class DESResult:
    mission_id: Optional[str]
    tier: str
    mode: str
    engine_scores: list[EngineScore] = field(default_factory=list)
    physics_state_gates: dict[str, str] = field(default_factory=dict)
    short_circuited: bool = False
    rig_l: float = 0.0
    rig_l_label: str = "block"
    detonation: dict[str, Any] = field(default_factory=dict)
    weakest_gate: Optional[str] = None
    escalation_cost: int = 0
    status: str = "block"

    @property
    def ok(self) -> bool:
        return self.status == "pass"

    def to_dict(self) -> dict[str, Any]:
        return {
            "missionId": self.mission_id, "tier": self.tier, "mode": self.mode,
            "engines": {s.engine: (s.madz if s.madz is not None else s.status)
                        for s in self.engine_scores},
            "physicsStateGates": self.physics_state_gates,
            "shortCircuited": self.short_circuited,
            "rigL": self.rig_l, "rigLLabel": self.rig_l_label,
            "detonation": self.detonation, "weakestGate": self.weakest_gate,
            "escalationCost": self.escalation_cost, "status": self.status,
        }


def run_des(
    features_by_engine: dict[str, dict[str, float]],
    *,
    mission_id: Optional[str] = None,
    tier: str = "client",
    mode: str = "doctrine",
    patent_verdict: str = "not_required",
) -> DESResult:
    """Run the DES over per-engine feature dicts. `features_by_engine` maps engine NAME → its
    feature dict; engines absent from the map score on an empty feature dict (raw 0 → low σ)."""
    engines = resolve_engines(mode)
    res = DESResult(mission_id=mission_id, tier=tier, mode=mode)

    # 1. Physics state gates FIRST (short-circuit on any BLOCK).
    physics = [e for e in engines if e.layer == "physics"]
    for e in physics:
        s = e.score(features_by_engine.get(e.name, {}))
        res.engine_scores.append(s)
        res.physics_state_gates[e.name] = s.status
        if s.status == "BLOCK":
            res.short_circuited = True
            res.weakest_gate = e.name
            res.status = "block"
            res.detonation = {"status": "BLOCK", "reason": f"L3 short-circuit: {s.reason}"}
            return res  # nothing below runs

    # 2 + 3. Cognitive + Nature soft scoring.
    layer_sigmas: dict[str, list[float]] = {"cognitive": [], "nature": []}
    soft = [e for e in engines if e.layer in ("cognitive", "nature")]
    weakest_z = None
    for e in soft:
        s = e.score(features_by_engine.get(e.name, {}))
        res.engine_scores.append(s)
        if s.madz is not None:
            layer_sigmas[e.layer].append(s.madz)
            if weakest_z is None or s.madz < weakest_z:
                weakest_z, res.weakest_gate = s.madz, e.name

    # 4. Composite RIG-L (no hard blocks reached here — we'd have returned).
    res.rig_l = rig_l_composite(layer_sigmas, hard_blocks=0)
    res.rig_l_label = rig_l_label(res.rig_l)
    res.escalation_cost = escalation_cost(res.rig_l)

    # 5. Detonation gate (tier × patent), keyed off the composite RIG-L as the headline σ.
    res.detonation = detonation_gate(res.rig_l, patent_verdict=patent_verdict, tier=tier)
    res.status = "pass" if res.detonation["status"] == "PASS" else "block"
    return res


__all__ = ["DESResult", "run_des"]
