"""process/critical_spotlight.py — Critical Process Spotlight orchestration (Phase 5).

Two jobs:
  IDENTIFY (planning): turn a SpecPacket's 3-5 declared criticalCapabilities into a richer
    CriticalProcessPacket — each process gets a TIGHTER energy SLA (a higher p_floor, so it
    blocks on counts that are merely somewhat-surprising, not only extreme) + a visual-proof
    requirement. Bounds (3-5) are enforced by the existing critical_set gate.
  PROVE (EVOLVE/seal): for each critical process, score its observed counts under that tighter
    p_floor (this is where the Calibration-v2 energy gate becomes LOAD-BEARING — g12 blocks the
    seal on it), pair with its dedicated-test result + visual proof, and run g12_critical_visual.

Honest: the energy SLA is real (score_energy with the process p_floor); the visual proof is
captured (or honestly unavailable) via visual_proof.py; the seal verdict is g12's hard AND.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from ..critical import critical_set_gate
from ..energy import score_energy
from .visual_proof import VisualProof

# NOTE: g12_critical_visual is imported lazily inside prove_critical to avoid a circular import
# (process/__init__ → critical_spotlight → gates.g12 → process.visual_proof → process/__init__).
if False:  # typing only
    from ..gates.g12_critical_visual import G12Report

# A critical process gates harder than the global energy default (DEFAULT_P_FLOOR = 0.01):
# blocks any count whose fitted upper-tail probability is < 5% (vs < 1%). Higher p_floor =
# stricter = "tighter SLA". Documented small-n default; revisit as history grows (card §6).
CRITICAL_P_FLOOR = 0.05


@dataclass(frozen=True)
class CriticalIdentifyResult:
    ok: bool
    packet: Optional[dict[str, Any]]
    failures: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "packet": self.packet, "failures": list(self.failures)}


def identify_critical(spec_packet: dict[str, Any], *, p_floor: float = CRITICAL_P_FLOOR) -> CriticalIdentifyResult:
    """SpecPacket.criticalCapabilities (3-5) → a CriticalProcessPacket dict. Enforces the 3-5
    bound via the existing critical_set gate before emitting."""
    caps = spec_packet.get("criticalCapabilities", [])
    gate = critical_set_gate(caps)  # declare-time 3-5 bound + verifyCommand presence
    if not gate.ok:
        return CriticalIdentifyResult(False, None, tuple(gate.failures))

    processes = []
    for cap in caps:
        cid = cap["id"]
        processes.append({
            "id": cid,
            "name": cap.get("name", cid),
            "why_critical": cap.get("statement", ""),
            "done_test": cap.get("verifyCommand", cap.get("verify_command", "")),
            "gate_sla": {"p_floor": p_floor, "requires_dedicated_tests": True},
            "visual_proof_required": True,
        })
    packet = {
        "packet": "CriticalProcessPacket",
        "missionId": spec_packet.get("missionId"),
        "processes": processes,
    }
    return CriticalIdentifyResult(True, packet, ())


@dataclass(frozen=True)
class CriticalProveResult:
    report: Any  # G12Report (lazy import avoids the gates<->process cycle)

    @property
    def ok(self) -> bool:
        return self.report.ok

    def to_dict(self) -> dict[str, Any]:
        return self.report.to_dict()


def prove_critical(
    critical_packet: dict[str, Any],
    *,
    results_by_id: dict[str, bool],
    observed_counts_by_id: dict[str, dict[str, int]],
    visual_by_id: dict[str, VisualProof],
    mission_dir: str | Path,
    route: Optional[str] = None,
    has_rollback: bool = True,
) -> CriticalProveResult:
    """Score each critical process's energy under its tighter p_floor, then run g12 over the
    assembled (tests, energy, visual) inputs. This is the load-bearing energy + visual seal."""
    from ..gates.g12_critical_visual import g12_critical_visual  # lazy: break import cycle

    processes = critical_packet.get("processes", [])
    energy_ok_by_id: dict[str, bool] = {}
    for proc in processes:
        pid = proc["id"]
        p_floor = proc.get("gate_sla", {}).get("p_floor", CRITICAL_P_FLOOR)
        counts = observed_counts_by_id.get(pid, {})
        report = score_energy(counts, route=route, has_rollback=has_rollback, p_floor=p_floor)
        energy_ok_by_id[pid] = report.ok

    g12 = g12_critical_visual(
        processes, results_by_id, energy_ok_by_id, visual_by_id, mission_dir
    )
    return CriticalProveResult(g12)


__all__ = [
    "CRITICAL_P_FLOOR", "CriticalIdentifyResult", "identify_critical",
    "CriticalProveResult", "prove_critical",
]
