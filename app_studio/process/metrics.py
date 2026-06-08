"""process/metrics.py — the Process Metrics Dashboard (Process Enforcement Layer §13).

Measures whether the RIG process is ACTUALLY being followed, computed from real mission/packet data
(never asserted). Emits cockpit/process_metrics.{json,md}. Metrics that this kernel build does not
yet track (B3/B4 approval capture rate, prompt-change test rate, replay-conversion rate, energy
prediction drift over time) are reported as "n/a — not tracked in this build", not fabricated.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from ..mission.mission import Mission
from ..process.rules import packet_order


def _core_packet_tokens() -> list[str]:
    """packetOrder tokens that are real sealable stages (JSON packets + DoneContract.md)."""
    return [t for t in packet_order()]


@dataclass
class MetricsReport:
    missions_total: int = 0
    pct_full_packet_chain: float = 0.0
    pct_chain_valid: float = 0.0
    pct_proof_sealed: float = 0.0
    pct_plan_before_code: float = 0.0
    top_violations: list[str] = field(default_factory=list)
    not_tracked: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "missionsTotal": self.missions_total,
            "pctFullPacketChain": round(self.pct_full_packet_chain, 3),
            "pctChainValid": round(self.pct_chain_valid, 3),
            "pctProofSealed": round(self.pct_proof_sealed, 3),
            "pctPlanBeforeCode": round(self.pct_plan_before_code, 3),
            "topViolations": self.top_violations,
            "notTracked": self.not_tracked,
        }

    def to_markdown(self) -> str:
        d = self.to_dict()
        lines = [
            "# RIG Process Metrics", "",
            f"- Missions analyzed: **{d['missionsTotal']}**",
            f"- Full packet chain: **{d['pctFullPacketChain']:.0%}**",
            f"- Hash chain valid: **{d['pctChainValid']:.0%}**",
            f"- ProofPacket sealed: **{d['pctProofSealed']:.0%}**",
            f"- Plan before code: **{d['pctPlanBeforeCode']:.0%}**",
            "",
            "## Top process violations",
            *([f"- {v}" for v in d["topViolations"]] or ["- none"]),
            "",
            "## Not tracked in this build (honest gaps, not zeros)",
            *[f"- {n}" for n in d["notTracked"]],
            "",
        ]
        return "\n".join(lines)


def compute_metrics(mission_dirs: list[str | Path]) -> MetricsReport:
    rep = MetricsReport(missions_total=len(mission_dirs))
    if not mission_dirs:
        rep.not_tracked = _default_not_tracked()
        return rep

    core = set(t for t in _core_packet_tokens())
    full, valid, proofed, plan_before = 0, 0, 0, 0
    violations: dict[str, int] = {}

    for md in mission_dirs:
        m = Mission(md)
        st = m.state()
        sealed = st["sealedStages"]
        sealed_set = set(sealed)
        if core.issubset(sealed_set):
            full += 1
        else:
            for missing in core - sealed_set:
                violations[f"missing {missing}"] = violations.get(f"missing {missing}", 0) + 1
        if st["chainOk"]:
            valid += 1
        else:
            violations["invalid hash chain"] = violations.get("invalid hash chain", 0) + 1
        if "ProofPacket.json" in sealed_set:
            proofed += 1
        # plan-before-code: PlanPacket sealed before ProofPacket in the canonical order
        if "PlanPacket.json" in sealed_set and "ProofPacket.json" in sealed_set:
            if sealed.index("PlanPacket.json") < sealed.index("ProofPacket.json"):
                plan_before += 1
        elif "ProofPacket.json" in sealed_set and "PlanPacket.json" not in sealed_set:
            violations["proof sealed without a plan"] = violations.get("proof sealed without a plan", 0) + 1

    n = len(mission_dirs)
    rep.pct_full_packet_chain = full / n
    rep.pct_chain_valid = valid / n
    rep.pct_proof_sealed = proofed / n
    rep.pct_plan_before_code = plan_before / n
    rep.top_violations = [f"{k} (×{v})" for k, v in sorted(violations.items(), key=lambda kv: -kv[1])][:8]
    rep.not_tracked = _default_not_tracked()
    return rep


def _default_not_tracked() -> list[str]:
    return [
        "% B3/B4 approvals captured (ApprovalPacket history not aggregated yet)",
        "% prompt changes tested before promotion (eval runner not wired)",
        "% failed runs converted to replay tests (replay corpus not yet longitudinal)",
        "% energy prediction drift (needs realized-vs-predicted outcome traces over time)",
    ]


def _read_json(md: Path, name: str) -> Optional[dict[str, Any]]:
    p = md / name
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None


@dataclass
class LongitudinalReport:
    """The metrics the kernel previously listed as 'not tracked' — now computed from real artifacts."""
    missions_total: int = 0
    b34_missions: int = 0
    pct_b34_approvals_captured: Optional[float] = None
    routed_missions: int = 0
    pct_governance_complete: Optional[float] = None
    pct_self_verify_covered: float = 0.0
    replay_fixtures: int = 0
    pct_replay_held: Optional[float] = None

    def to_dict(self) -> dict[str, Any]:
        def pct(v: Optional[float]) -> Any:
            return round(v, 3) if v is not None else "n/a (no qualifying missions)"
        return {
            "missionsTotal": self.missions_total,
            "b34Missions": self.b34_missions,
            "pctB34ApprovalsCaptured": pct(self.pct_b34_approvals_captured),
            "routedMissions": self.routed_missions,
            "pctGovernanceComplete": pct(self.pct_governance_complete),
            "pctSelfVerifyCovered": round(self.pct_self_verify_covered, 3),
            "replayFixtures": self.replay_fixtures,
            "pctReplayHeld": pct(self.pct_replay_held),
        }


def compute_longitudinal(mission_dirs: list[str | Path], *, replay_dir: str | Path = "replay") -> LongitudinalReport:
    """Aggregate the formerly-untracked adherence metrics from real artifacts: B3/B4 approval capture
    (GateDApproval.json), governance completeness (check_governance per route), self-verify coverage
    (provenance.json), and replay-held rate (the regression corpus)."""
    from ..process.governance import check_governance
    from ..process import replay as replay_mod

    rep = LongitudinalReport(missions_total=len(mission_dirs))
    b34, b34_approved, routed, gov_ok, prov = 0, 0, 0, 0, 0
    for md in mission_dirs:
        p = Path(md)
        route_packet = _read_json(p, "EvolveRoutePacket.json") or {}
        route = route_packet.get("route", "")
        if (p / "provenance.json").exists():
            prov += 1
        if route:
            routed += 1
            gov_packets = [g for g in (_read_json(p, f"{n}.json") for n in
                           ("ArchitectureDecisionPacket", "ThreatModelPacket",
                            "ReleaseChangePacket", "ObservabilityPacket")) if g]
            if check_governance(gov_packets, route=route).ok:
                gov_ok += 1
        if route in ("B3", "B4"):
            b34 += 1
            if (p / "GateDApproval.json").exists():
                b34_approved += 1

    n = max(len(mission_dirs), 1)
    rep.b34_missions = b34
    rep.routed_missions = routed
    rep.pct_b34_approvals_captured = (b34_approved / b34) if b34 else None
    rep.pct_governance_complete = (gov_ok / routed) if routed else None
    rep.pct_self_verify_covered = prov / n

    fixtures = replay_mod.list_fixtures(replay_dir)
    rep.replay_fixtures = len(fixtures)
    if fixtures:
        held = sum(1 for r in replay_mod.run_all(replay_dir) if r.held)
        rep.pct_replay_held = held / len(fixtures)
    return rep


def write_dashboard(rep: MetricsReport, out_dir: str | Path = "cockpit") -> tuple[Path, Path]:
    d = Path(out_dir)
    d.mkdir(parents=True, exist_ok=True)
    jp, mp = d / "process_metrics.json", d / "process_metrics.md"
    jp.write_text(json.dumps(rep.to_dict(), indent=2) + "\n", encoding="utf-8")
    mp.write_text(rep.to_markdown(), encoding="utf-8")
    return jp, mp


__all__ = ["MetricsReport", "compute_metrics", "write_dashboard",
           "LongitudinalReport", "compute_longitudinal"]
