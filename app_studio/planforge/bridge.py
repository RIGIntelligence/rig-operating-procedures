"""planforge/bridge.py — the PLANFORGE energy-bridge (closes the deferred "real count source" gap).

The Calibration-v2 energy gate (`energy/gate.py`) scores observed COUNTS against a frozen baseline,
but nothing was feeding it real counts from a plan. This bridge extracts both energy signals from a
real contracts PlanPacket and runs both gates:

  1. STRUCTURAL  E_plan = max chunk-risk (anti-big-bang)  → `planforge.energy.e_plan_gate`
  2. COUNTS      derived (pages, integrations)            → `energy.gate.score_energy`

A plan is energy-OK iff BOTH gates pass. Extraction is deterministic + offline (no AI): chunk
files/paths → layers + contract-edits + test/rollback flags; page/integration counts from path and
outward-action patterns. Heuristic and documented — never a learned model dressed up as one.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Optional

from .energy import PlanChunk as RiskChunk
from .energy import DEFAULT_THRESHOLD, e_plan_gate
from ..energy.gate import EnergyReport, score_energy

# Path → architecture layer (for chunk-risk). First match wins; a file can add multiple layers.
_LAYER_PATTERNS = {
    "ui": re.compile(r"(components?/|/ui/|\.tsx$|\.jsx$|/pages?/|/screens?/|\.vue$|\.svelte$)", re.I),
    "api": re.compile(r"(/api/|/routes?/|endpoint|/server/|/handlers?/|controller)", re.I),
    "schema": re.compile(r"(schema|/models?/|migrations?/|\.sql$|openapi|\.proto$)", re.I),
    "infra": re.compile(r"(dockerfile|/infra/|/deploy/|\.github/|\.tf$|k8s|helm|compose)", re.I),
    "data": re.compile(r"(/db/|/store/|/repository/|/dao/)", re.I),
}
_CONTRACT_RE = re.compile(r"(schema|migrations?/|openapi|\.proto$|/contracts?/|public[_-]?api)", re.I)
_PAGE_RE = re.compile(r"(/pages?/|/screens?/|/routes?/|\.page\.|view)", re.I)
_TEST_RE = re.compile(r"(test|spec|pytest|unittest|vitest|jest|\.test\.|_test\.)", re.I)
_INTEGRATION_RE = re.compile(
    r"(integration|connector|webhook|oauth|stripe|twilio|vonage|sendgrid|resend|s3|supabase|"
    r"client/|/sdk/|third[_-]?party)", re.I)


def _layers_for(files: list[str]) -> list[str]:
    out: set[str] = set()
    for f in files:
        for layer, pat in _LAYER_PATTERNS.items():
            if pat.search(f):
                out.add(layer)
    return sorted(out)


def _risk_chunk(chunk: dict[str, Any], route: str) -> RiskChunk:
    files = list(chunk.get("filesAllowed", chunk.get("files_allowed", [])) or [])
    proof = str(chunk.get("proofCommand", chunk.get("proof_command", "")))
    accept = str(chunk.get("acceptanceCheck", chunk.get("acceptance_check", "")))
    contract_edits = sum(1 for f in files if _CONTRACT_RE.search(f))
    tests_first = bool(_TEST_RE.search(proof) or _TEST_RE.search(accept) or any(_TEST_RE.search(f) for f in files))
    # rollback is "cheap" on additive low-risk routes; high-blast routes must declare it explicitly.
    rollback = route in ("B1", "B2") or bool(re.search(r"rollback|revert|backup", proof + accept, re.I))
    return RiskChunk(id=chunk.get("id", "?"), objective=chunk.get("description", ""),
                     files_touched=files, layers=_layers_for(files),
                     contract_edits=contract_edits, tests_first=tests_first, rollback_point=rollback)


def counts_from_plan(plan: dict[str, Any]) -> dict[str, int]:
    """Derive the energy-gate count features (pages, integrations) from a real PlanPacket."""
    chunks = plan.get("chunks", [])
    all_files = [f for c in chunks for f in (c.get("filesAllowed", c.get("files_allowed", [])) or [])]
    pages = sum(1 for f in all_files if _PAGE_RE.search(f))
    integ_files = sum(1 for f in all_files if _INTEGRATION_RE.search(f))
    outward = len(set(plan.get("plannedOutwardActions", plan.get("planned_outward_actions", [])) or []))
    return {"pages": pages, "integrations": integ_files + outward}


@dataclass(frozen=True)
class BridgeResult:
    ok: bool
    counts: dict[str, int]
    structural_ok: bool
    structural_detail: str
    worst_chunk: str
    count_ok: bool
    count_detail: str
    detail: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok, "counts": self.counts,
            "structural": {"ok": self.structural_ok, "detail": self.structural_detail,
                           "worstChunk": self.worst_chunk},
            "counts_gate": {"ok": self.count_ok, "detail": self.count_detail},
            "detail": self.detail,
        }


def bridge_energy(plan: dict[str, Any], *, threshold: float = DEFAULT_THRESHOLD,
                  baseline: Optional[dict[str, Any]] = None) -> BridgeResult:
    """Run BOTH energy gates over a real PlanPacket. OK iff structural E_plan AND the count gate pass."""
    route = str(plan.get("route", ""))
    chunks = plan.get("chunks", [])
    risk_chunks = [_risk_chunk(c, route) for c in chunks]
    structural = e_plan_gate(risk_chunks, threshold)

    counts = counts_from_plan(plan)
    # rollback presence for the boolean route rule: any chunk declares a rollback point
    has_rollback = any(rc.rollback_point for rc in risk_chunks) if risk_chunks else True
    count_report: EnergyReport = score_energy(counts, route=route or None,
                                              has_rollback=has_rollback, baseline=baseline)

    ok = structural.ok and count_report.ok
    detail = ("plan energy GREEN: structural + counts both within bounds" if ok
              else "plan energy BLOCK: "
                   + "; ".join([f"structural: {structural.detail}"] * (not structural.ok)
                               + [f"counts: {count_report.detail}"] * (not count_report.ok)))
    return BridgeResult(
        ok=ok, counts=counts,
        structural_ok=structural.ok, structural_detail=structural.detail, worst_chunk=structural.worst_chunk,
        count_ok=count_report.ok, count_detail=count_report.detail, detail=detail,
    )


__all__ = ["BridgeResult", "counts_from_plan", "bridge_energy"]
