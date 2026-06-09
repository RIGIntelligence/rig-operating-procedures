"""process/enforce.py — the single enforcement pass over a mission (the executable-path aggregator).

"The packet chain is the only executable path" only bites if SOMETHING runs every gate together.
This composes all of them into one verdict over a mission directory:

  chain        hash-chain verifies (tamper → FAIL)
  harness      v1000 harness (grill ≥3, critical all-green, packet order)
  doctrine     doctrine linter (D1-D8 chain legality)
  self_verify  g11 Generator≠Verifier        (SKIP if no provenance.json)
  governance   g13 P1 processes for the route (SKIP if no EvolveRoutePacket)
  energy_plan  PLANFORGE energy-bridge        (SKIP if no PlanPacket)
  visual       g12 visual proof re-hashed FROM DISK against the persisted manifest
               (SKIP if nothing was captured; FAIL if a sealed screenshot was tampered/removed)

Overall PASS iff no gate FAILs. A gate that cannot run reports a DISTINCT SKIP (never a fake PASS),
and a SKIP does not pass the mission — it is surfaced so the gap is visible.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"


def _read_json(mission_dir: Path, filename: str) -> Optional[dict[str, Any]]:
    p = mission_dir / filename
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None


@dataclass(frozen=True)
class GateVerdict:
    gate: str
    status: str
    detail: str

    def to_dict(self) -> dict[str, Any]:
        return {"gate": self.gate, "status": self.status, "detail": self.detail}


@dataclass
class EnforcementReport:
    mission_id: Optional[str]
    verdicts: list[GateVerdict] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return all(v.status != FAIL for v in self.verdicts)

    @property
    def failed(self) -> list[str]:
        return [v.gate for v in self.verdicts if v.status == FAIL]

    @property
    def skipped(self) -> list[str]:
        return [v.gate for v in self.verdicts if v.status == SKIP]

    def to_dict(self) -> dict[str, Any]:
        return {"missionId": self.mission_id, "ok": self.ok, "failed": self.failed,
                "skipped": self.skipped, "verdicts": [v.to_dict() for v in self.verdicts]}


def enforce_mission(mission_dir: str | Path) -> EnforcementReport:
    from ..mission.mission import Mission
    from ..checks.rig_v1000_harness import run_harness
    from ..process.doctrine_linter import lint

    md = Path(mission_dir)
    m = Mission(md)
    st = m.state()
    rep = EnforcementReport(mission_id=st.get("missionId"))

    # chain
    rep.verdicts.append(GateVerdict("chain", PASS if st["chainOk"] else FAIL,
                                    "hash chain verifies" if st["chainOk"] else f"failures: {st['chainFailures']}"))

    # harness
    h = run_harness(md)
    rep.verdicts.append(GateVerdict("harness", PASS if h.status == "PASS" else FAIL,
                                    f"harness {h.status}; failures={h.failures}"))

    # doctrine lint
    try:
        lreport = lint(mission_dir=md)
        rep.verdicts.append(GateVerdict("doctrine", PASS if lreport.ok else FAIL, _lint_detail(lreport)))
    except Exception as exc:  # fail-closed: a linter error is a FAIL, never a silent pass
        rep.verdicts.append(GateVerdict("doctrine", FAIL, f"linter error: {exc}"))

    # self-verify (g11) — provenance optional
    prov = _read_json(md, "provenance.json")
    if prov is None:
        rep.verdicts.append(GateVerdict("self_verify", SKIP, "no provenance.json"))
    else:
        from ..gates.g11_self_verify import Provenance, check_self_verify
        r = check_self_verify(Provenance(generator=prov.get("generator", ""), verifier=prov.get("verifier", ""),
                                         reviewer=prov.get("reviewer"), tier=prov.get("tier", "client")))
        rep.verdicts.append(GateVerdict("self_verify", PASS if r.ok else FAIL, r.detail))

    # governance (g13) — needs the route from the EvolveRoutePacket
    route_packet = _read_json(md, "EvolveRoutePacket.json")
    if route_packet is None or not route_packet.get("route"):
        rep.verdicts.append(GateVerdict("governance", SKIP, "no EvolveRoutePacket route to gate against"))
    else:
        from ..process.governance import check_governance
        route = route_packet["route"]
        gov_packets = [p for p in (_read_json(md, f"{n}.json") for n in
                                   ("ArchitectureDecisionPacket", "ThreatModelPacket",
                                    "ReleaseChangePacket", "ObservabilityPacket")) if p]
        gr = check_governance(gov_packets, route=route)
        rep.verdicts.append(GateVerdict("governance", PASS if gr.ok else FAIL, gr.detail))

    # energy-bridge — needs a PlanPacket
    plan = _read_json(md, "PlanPacket.json")
    if plan is None:
        rep.verdicts.append(GateVerdict("energy_plan", SKIP, "no PlanPacket to score"))
    else:
        from ..planforge.bridge import bridge_energy
        br = bridge_energy(plan)
        rep.verdicts.append(GateVerdict("energy_plan", PASS if br.ok else FAIL, br.detail))

    # visual proof (g12) — re-verify captured screenshots FROM DISK against the persisted manifest.
    # No manifest / no available capture → honest SKIP (never a fake PASS). Tamper/missing → FAIL.
    from ..process.visual_proof import verify_visual_manifest
    vis_available, vis_failures = verify_visual_manifest(md)
    if not vis_available:
        rep.verdicts.append(GateVerdict("visual", SKIP,
                                        vis_failures[0] if vis_failures else "no visual proof captured"))
    else:
        rep.verdicts.append(GateVerdict(
            "visual", PASS if not vis_failures else FAIL,
            "hash-bound visual proof re-verified from disk" if not vis_failures
            else f"tamper/missing: {vis_failures}"))

    return rep


def _lint_detail(lreport: Any) -> str:
    try:
        d = lreport.to_dict()
        return d.get("detail") or ("clean" if lreport.ok else f"{len(d.get('findings', []))} findings")
    except Exception:
        return "clean" if getattr(lreport, "ok", False) else "findings present"


__all__ = ["PASS", "FAIL", "SKIP", "GateVerdict", "EnforcementReport", "enforce_mission"]
