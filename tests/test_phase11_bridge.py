"""Phase 11 — PLANFORGE energy-bridge (real PlanPacket → both energy gates).

Non-vacuous: a big-bang chunk blocks the structural E_plan gate; a surprising integration count
blocks the Calibration-v2 count gate; a clean small additive plan passes both.
"""
import unittest

from app_studio.planforge.bridge import bridge_energy, counts_from_plan


def _small_plan():
    return {
        "route": "B2",
        "plannedOutwardActions": [],
        "chunks": [
            {"id": "C01", "description": "add widget",
             "files_allowed": ["src/feature/widget.py", "tests/test_widget.py"],
             "proof_command": "pytest tests/test_widget.py", "acceptance_check": "widget renders"},
        ],
    }


class TestCounts(unittest.TestCase):
    def test_pages_and_integrations_derived(self):
        plan = {
            "route": "B2", "plannedOutwardActions": ["send_email"],
            "chunks": [{"id": "C1", "files_allowed": ["src/pages/home.tsx",
                                                      "src/integrations/stripe_client.py"]}],
        }
        c = counts_from_plan(plan)
        self.assertEqual(c["pages"], 1)              # home.tsx matches /pages/
        self.assertGreaterEqual(c["integrations"], 2)  # stripe client file + send_email outward action


class TestBridge(unittest.TestCase):
    def test_small_additive_plan_passes_both(self):
        r = bridge_energy(_small_plan())
        self.assertTrue(r.ok)
        self.assertTrue(r.structural_ok and r.count_ok)

    def test_big_bang_chunk_blocks_structural(self):  # planted RED
        plan = {
            "route": "B4",
            "chunks": [{
                "id": "MONOLITH", "description": "rewrite everything",
                # many layers + contract edits + no tests + B4 (no implicit rollback) → high E_plan
                "files_allowed": ["src/ui/a.tsx", "src/api/b.py", "schema/c.sql",
                                  "migrations/d.sql", "Dockerfile", "src/api/e.py", "openapi.yaml"],
                "proof_command": "echo done", "acceptance_check": "works",
            }],
        }
        r = bridge_energy(plan)
        self.assertFalse(r.ok)
        self.assertFalse(r.structural_ok)
        self.assertEqual(r.worst_chunk, "MONOLITH")

    def test_surprising_integration_count_blocks_counts(self):  # planted RED
        # baseline integrations are small; 50 distinct integrations is a hard-cutoff BLOCK
        plan = {
            "route": "B2",
            "plannedOutwardActions": [f"integration_{i}" for i in range(50)],
            "chunks": [{"id": "C1", "files_allowed": ["src/feature/x.py", "tests/test_x.py"],
                        "proof_command": "pytest"}],
        }
        r = bridge_energy(plan)
        self.assertFalse(r.ok)
        self.assertFalse(r.count_ok)

    def test_b4_without_rollback_blocks_via_boolean_rule(self):  # planted RED
        plan = {
            "route": "B4",
            "chunks": [{"id": "C1", "files_allowed": ["src/feature/x.py", "tests/test_x.py"],
                        "proof_command": "pytest"}],  # B4 + no rollback keyword → has_rollback False
        }
        r = bridge_energy(plan)
        self.assertFalse(r.ok)  # boolean hard rule: missing rollback on B4


if __name__ == "__main__":
    unittest.main()
