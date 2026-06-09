"""Phase 13 — the enforcement aggregator (one pass over every applicable gate).

Non-vacuous: a B4 mission missing governance packets FAILs the governance gate; a self-reviewed
provenance FAILs self_verify; an absent PlanPacket is an honest SKIP (never a fake PASS); a clean
applicable gate passes. Overall ok requires no FAIL.
"""
import json
import tempfile
import unittest
from pathlib import Path

from app_studio.process.enforce import enforce_mission


def _write(d: Path, name: str, obj: dict):
    (d / name).write_text(json.dumps(obj), encoding="utf-8")


def _verdict(rep, gate):
    return next(v for v in rep.verdicts if v.gate == gate)


class TestEnforce(unittest.TestCase):
    def test_b4_missing_governance_fails(self):  # planted RED
        with tempfile.TemporaryDirectory() as d:
            md = Path(d)
            _write(md, "mission.json", {"missionId": "m1", "objective": "x"})
            _write(md, "EvolveRoutePacket.json", {"packet": "EvolveRoutePacket", "missionId": "m1", "route": "B4"})
            rep = enforce_mission(md)
            self.assertEqual(_verdict(rep, "governance").status, "FAIL")
            self.assertIn("governance", rep.failed)
            self.assertFalse(rep.ok)

    def test_self_review_provenance_fails(self):  # planted RED
        with tempfile.TemporaryDirectory() as d:
            md = Path(d)
            _write(md, "mission.json", {"missionId": "m1"})
            _write(md, "provenance.json", {"generator": "claude", "verifier": "claude", "tier": "client"})
            rep = enforce_mission(md)
            self.assertEqual(_verdict(rep, "self_verify").status, "FAIL")

    def test_absent_plan_is_skip_not_pass(self):
        with tempfile.TemporaryDirectory() as d:
            md = Path(d)
            _write(md, "mission.json", {"missionId": "m1"})
            rep = enforce_mission(md)
            self.assertEqual(_verdict(rep, "energy_plan").status, "SKIP")
            self.assertIn("energy_plan", rep.skipped)

    def test_clean_governance_b4_passes_that_gate(self):
        with tempfile.TemporaryDirectory() as d:
            md = Path(d)
            _write(md, "mission.json", {"missionId": "m1"})
            _write(md, "EvolveRoutePacket.json", {"packet": "EvolveRoutePacket", "missionId": "m1", "route": "B4"})
            _write(md, "ArchitectureDecisionPacket.json",
                   {"packet": "ArchitectureDecisionPacket", "chosen": "pg", "rationale": "r",
                    "optionsConsidered": [{"name": "pg"}]})
            _write(md, "ThreatModelPacket.json",
                   {"packet": "ThreatModelPacket", "threats": [{"id": "T1", "mitigation": "m"}]})
            _write(md, "ReleaseChangePacket.json",
                   {"packet": "ReleaseChangePacket", "changeType": "feature",
                    "rollbackPlan": "flag off", "approvalRef": "appr-1"})
            _write(md, "ObservabilityPacket.json",
                   {"packet": "ObservabilityPacket", "hasLogging": True,
                    "slos": [{"name": "lat", "target": "p95<200", "alert": "pd"}]})
            rep = enforce_mission(md)
            self.assertEqual(_verdict(rep, "governance").status, "PASS")

    def test_self_verify_distinct_passes(self):
        with tempfile.TemporaryDirectory() as d:
            md = Path(d)
            _write(md, "mission.json", {"missionId": "m1"})
            _write(md, "provenance.json", {"generator": "claude", "verifier": "codex", "tier": "client"})
            rep = enforce_mission(md)
            self.assertEqual(_verdict(rep, "self_verify").status, "PASS")

    def test_report_lists_all_gates(self):
        with tempfile.TemporaryDirectory() as d:
            md = Path(d)
            _write(md, "mission.json", {"missionId": "m1"})
            rep = enforce_mission(md)
            gates = {v.gate for v in rep.verdicts}
            self.assertEqual(gates, {"chain", "harness", "doctrine", "self_verify", "governance",
                                     "energy_plan", "visual"})


if __name__ == "__main__":
    unittest.main()
