"""Phase 12 — P1 Missing Proprietary Processes governance gate.

Non-vacuous: each completeness validator catches its planted breach; a B4 route missing required
governance packets blocks; a complete B4 set passes. The packets also construct + hash as typed
evidence (one system with the harness).
"""
import unittest

from app_studio.contracts.v1 import (
    ArchitectureDecisionPacket, ObservabilityPacket, ReleaseChangePacket, ThreatModelPacket,
)
from app_studio.process.governance import (
    REQUIRED_BY_ROUTE, check_governance, governance_gate_result,
    validate_adr, validate_observability, validate_release, validate_threat_model,
)


class TestTypedPackets(unittest.TestCase):
    def test_packets_construct_and_hash(self):
        adr = ArchitectureDecisionPacket(missionId="m", title="db choice", context="need a db",
                                         chosen="postgres", rationale="relational + JSONB")
        self.assertTrue(adr.packet_sha256())
        self.assertEqual(adr.packet, "ArchitectureDecisionPacket")


class TestValidators(unittest.TestCase):
    def test_adr_chosen_must_be_an_option(self):  # planted RED
        issues = validate_adr({"chosen": "mongo", "rationale": "x",
                               "optionsConsidered": [{"name": "postgres"}, {"name": "mysql"}]})
        self.assertTrue(any("not among options" in i for i in issues))

    def test_adr_irreversible_needs_consequences(self):  # planted RED
        issues = validate_adr({"chosen": "x", "rationale": "r", "reversible": False})
        self.assertTrue(any("consequences" in i for i in issues))

    def test_adr_complete_passes(self):
        self.assertEqual(validate_adr({"chosen": "postgres", "rationale": "r",
                                       "optionsConsidered": [{"name": "postgres"}]}), [])

    def test_threat_without_mitigation_fails(self):  # planted RED
        issues = validate_threat_model({"threats": [{"id": "T1", "category": "tampering",
                                                     "description": "x", "mitigation": ""}]})
        self.assertTrue(any("no mitigation" in i for i in issues))

    def test_pii_needs_trust_boundaries(self):  # planted RED
        issues = validate_threat_model({"threats": [{"id": "T1", "mitigation": "m"}],
                                        "piiHandled": True, "trustBoundaries": []})
        self.assertTrue(any("trust boundaries" in i for i in issues))

    def test_release_high_blast_needs_rollback(self):  # planted RED
        issues = validate_release({"changeType": "migration", "rollbackPlan": ""}, route="B4")
        self.assertTrue(any("rollback" in i for i in issues))

    def test_release_b4_needs_approval(self):  # planted RED
        issues = validate_release({"changeType": "feature", "rollbackPlan": "revert flag"}, route="B4")
        self.assertTrue(any("approval_ref" in i for i in issues))

    def test_observability_slo_needs_alert(self):  # planted RED
        issues = validate_observability({"slos": [{"name": "latency", "target": "p95<200ms", "alert": ""}],
                                         "hasLogging": True})
        self.assertTrue(any("no alert" in i for i in issues))


class TestRoutePresence(unittest.TestCase):
    def test_b4_requires_all_four(self):
        self.assertEqual(REQUIRED_BY_ROUTE["B4"],
                         {"ArchitectureDecisionPacket", "ThreatModelPacket",
                          "ReleaseChangePacket", "ObservabilityPacket"})

    def test_b2_requires_none(self):
        r = check_governance([], route="B2")
        self.assertTrue(r.ok)

    def test_b4_missing_packets_blocks(self):  # planted RED
        r = check_governance([{"packet": "ArchitectureDecisionPacket", "chosen": "x", "rationale": "r"}],
                             route="B4")
        self.assertFalse(r.ok)
        self.assertIn("ThreatModelPacket", r.missing)
        self.assertEqual(governance_gate_result(r).exit_code, 1)

    def test_complete_b4_set_passes(self):
        packets = [
            {"packet": "ArchitectureDecisionPacket", "chosen": "pg", "rationale": "r",
             "optionsConsidered": [{"name": "pg"}]},
            {"packet": "ThreatModelPacket", "threats": [{"id": "T1", "mitigation": "m"}]},
            {"packet": "ReleaseChangePacket", "changeType": "feature",
             "rollbackPlan": "flag off", "approvalRef": "appr-1"},
            {"packet": "ObservabilityPacket", "hasLogging": True,
             "slos": [{"name": "lat", "target": "p95<200", "alert": "pagerduty"}]},
        ]
        r = check_governance(packets, route="B4")
        self.assertTrue(r.ok, r.detail)
        self.assertEqual(governance_gate_result(r).exit_code, 0)


if __name__ == "__main__":
    unittest.main()
