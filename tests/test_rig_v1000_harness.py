from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from app_studio.checks.rig_v1000_harness import run_harness


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "rig-v1000-mission"


class RigV1000HarnessTests(unittest.TestCase):
    def test_example_mission_passes(self) -> None:
        result = run_harness(EXAMPLE)
        self.assertEqual(result.status, "PASS", result.failures)

    def test_missing_proofpacket_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mission = Path(tmp) / "mission"
            shutil.copytree(EXAMPLE, mission)
            (mission / "ProofPacket.json").unlink()

            result = run_harness(mission)

        self.assertEqual(result.status, "FAIL")
        self.assertTrue(any("ProofPacket.json: missing" in item for item in result.failures))

    def test_orphan_screen_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mission = Path(tmp) / "mission"
            shutil.copytree(EXAMPLE, mission)
            ux_path = mission / "UXWorkflowPacket.json"
            ux = json.loads(ux_path.read_text(encoding="utf-8"))
            ux["screens"].append({
                "id": "orphan-review",
                "name": "Orphan Review",
                "stateTransition": "reviewing -> blocked"
            })
            ux_path.write_text(json.dumps(ux, indent=2), encoding="utf-8")

            result = run_harness(mission)

        self.assertEqual(result.status, "FAIL")
        self.assertTrue(any("orphan screens" in item for item in result.failures))

    def test_outward_action_without_gate_d_approval_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mission = Path(tmp) / "mission"
            shutil.copytree(EXAMPLE, mission)
            evolve_path = mission / "EvolveRoutePacket.json"
            evolve = json.loads(evolve_path.read_text(encoding="utf-8"))
            evolve["plannedOutwardActions"] = ["deploy"]
            evolve_path.write_text(json.dumps(evolve, indent=2), encoding="utf-8")

            result = run_harness(mission)

        self.assertEqual(result.status, "FAIL")
        self.assertTrue(any("Gate-D" in item for item in result.failures))


if __name__ == "__main__":
    unittest.main()
