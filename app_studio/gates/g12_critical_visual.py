"""gates/g12_critical_visual.py — the critical-process seal gate (Phase 5).

A declared critical process (3-5 per mission) may not seal unless ALL THREE hold:
  1. its dedicated tests are GREEN          (a CriticalResult with passed=True),
  2. its TIGHTER energy SLA is met          (score_energy with the process's lower-tail p_floor),
  3. a hash-bound VISUAL proof is verified   (screenshot+trace captured + hashes match),
     when the process requires visual proof.

Honesty (g09 discipline): if visual capture could not run (no Interceptor adapter / no app),
the gate reports STATUS_VISUAL_PROOF_UNAVAILABLE — a DISTINCT non-pass, never a fake green.
A failed test or energy block or a tampered visual hash is a hard FAIL. Only all-green seals.

Pure function over already-assembled per-process inputs; the orchestration that produces the
energy reports + visual proofs lives in process/critical_spotlight.py.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..process.visual_proof import VisualProof, verify_visual_proof
from ..proof import (
    STATUS_FAIL,
    STATUS_PASS,
    STATUS_VISUAL_PROOF_UNAVAILABLE,
    GateResult,
    evidence_hash,
)

GATE_ID = "g12_critical_visual"
GATE_VERSION = "1.0.0"
EXIT_VISUAL_UNAVAILABLE = 81  # distinct non-zero, mirrors g09's 79 for tsc-unavailable


@dataclass(frozen=True)
class CriticalProcessVerdict:
    process_id: str
    tests_green: bool
    energy_ok: bool
    visual_required: bool
    visual_failures: tuple[str, ...]
    visual_available: bool
    blocked: bool
    status: str
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "processId": self.process_id, "testsGreen": self.tests_green,
            "energyOk": self.energy_ok, "visualRequired": self.visual_required,
            "visualAvailable": self.visual_available, "visualFailures": list(self.visual_failures),
            "blocked": self.blocked, "status": self.status, "reason": self.reason,
        }


def _verdict_for_process(
    pid: str,
    tests_green: bool,
    energy_ok: bool,
    visual_required: bool,
    visual_proof: VisualProof | None,
    mission_dir: Path,
) -> CriticalProcessVerdict:
    if not tests_green:
        return CriticalProcessVerdict(pid, False, energy_ok, visual_required, (), False, True,
                                      STATUS_FAIL, "dedicated tests not GREEN")
    if not energy_ok:
        return CriticalProcessVerdict(pid, True, False, visual_required, (), False, True,
                                      STATUS_FAIL, "tighter energy SLA not met")
    if not visual_required:
        return CriticalProcessVerdict(pid, True, True, False, (), True, False,
                                      STATUS_PASS, "tests + energy green; visual not required")
    if visual_proof is None or not visual_proof.available:
        reason = (visual_proof.reason if visual_proof else "no visual proof supplied")
        return CriticalProcessVerdict(pid, True, True, True, (), False, True,
                                      STATUS_VISUAL_PROOF_UNAVAILABLE,
                                      f"visual proof unavailable — {reason}")
    vfails = tuple(verify_visual_proof(visual_proof, mission_dir))
    if vfails:
        return CriticalProcessVerdict(pid, True, True, True, vfails, True, True,
                                      STATUS_FAIL, "visual proof present but hash mismatch/missing")
    return CriticalProcessVerdict(pid, True, True, True, (), True, False,
                                  STATUS_PASS, "tests + energy + hash-bound visual all green")


@dataclass(frozen=True)
class G12Report:
    status: str
    verdicts: tuple[CriticalProcessVerdict, ...]
    detail: str

    @property
    def ok(self) -> bool:
        return self.status == STATUS_PASS

    def to_dict(self) -> dict[str, Any]:
        return {"status": self.status, "ok": self.ok,
                "verdicts": [v.to_dict() for v in self.verdicts], "detail": self.detail}


def g12_critical_visual(
    processes: list[dict[str, Any]],
    results_by_id: dict[str, bool],
    energy_ok_by_id: dict[str, bool],
    visual_by_id: dict[str, VisualProof],
    mission_dir: str | Path,
) -> G12Report:
    """Evaluate every declared critical process. `processes` are CriticalProcessItem dicts
    (id, visual_proof_required). Aggregate: FAIL dominates, then VISUAL_PROOF_UNAVAILABLE, else PASS."""
    mdir = Path(mission_dir)
    verdicts: list[CriticalProcessVerdict] = []
    for proc in processes:
        pid = proc["id"]
        verdicts.append(_verdict_for_process(
            pid,
            tests_green=bool(results_by_id.get(pid, False)),
            energy_ok=bool(energy_ok_by_id.get(pid, False)),
            visual_required=bool(proc.get("visualProofRequired", proc.get("visual_proof_required", True))),
            visual_proof=visual_by_id.get(pid),
            mission_dir=mdir,
        ))

    if not verdicts:
        return G12Report(STATUS_FAIL, (), "no critical processes declared — cannot seal")
    if any(v.status == STATUS_FAIL for v in verdicts):
        status = STATUS_FAIL
    elif any(v.status == STATUS_VISUAL_PROOF_UNAVAILABLE for v in verdicts):
        status = STATUS_VISUAL_PROOF_UNAVAILABLE
    else:
        status = STATUS_PASS
    blocked = [v.process_id for v in verdicts if v.blocked]
    detail = (f"all {len(verdicts)} critical processes sealed"
              if status == STATUS_PASS else f"blocked: {blocked}")
    return G12Report(status, tuple(verdicts), detail)


def g12_gate_result(report: G12Report, *, bound_to: str = "") -> GateResult:
    exit_code = 0
    if report.status == STATUS_FAIL:
        exit_code = 1
    elif report.status == STATUS_VISUAL_PROOF_UNAVAILABLE:
        exit_code = EXIT_VISUAL_UNAVAILABLE
    evidence = evidence_hash(GATE_ID, GATE_VERSION, report.status,
                             *(f"{v.process_id}:{v.status}" for v in report.verdicts))
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=report.status,
        blocking=True, exit_code=exit_code, bound_to=bound_to, evidence_sha256=evidence,
    )


__all__ = [
    "GATE_ID", "GATE_VERSION", "EXIT_VISUAL_UNAVAILABLE",
    "CriticalProcessVerdict", "G12Report", "g12_critical_visual", "g12_gate_result",
]
