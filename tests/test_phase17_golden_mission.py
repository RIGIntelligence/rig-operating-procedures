"""Phase 17 — the golden mission: the whole governed loop, all-green end to end.

This is the capstone for "verified, not counted". The golden mission's packet FILES are rebuilt into
a hash-chained mission (run_loop seals each through the guard), and `rigapp enforce` is ALL GREEN
across every gate. Non-vacuous: tampering a sealed packet flips the chain RED.

The chain is rebuilt in a temp copy so the test proves the mission is reproducibly green from its
source files (not dependent on a committed, possibly-stale, gitignored .rig artifact).
"""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from app_studio.process.enforce import enforce_mission
from app_studio.process.iqrsqpi import run_loop

GOLDEN = Path(__file__).resolve().parent.parent / "examples" / "golden-mission"


def _build_temp_copy() -> tempfile.TemporaryDirectory:
    tmp = tempfile.TemporaryDirectory()
    dest = Path(tmp.name) / "golden"
    shutil.copytree(GOLDEN, dest)
    shutil.rmtree(dest / ".rig", ignore_errors=True)
    shutil.rmtree(dest / "proof", ignore_errors=True)
    run_loop(dest)            # seals the chain from the files
    return tmp, dest


class TestGoldenMission(unittest.TestCase):
    def test_enforce_all_green(self):
        tmp, dest = _build_temp_copy()
        try:
            rep = enforce_mission(dest)
            statuses = {v.gate: v.status for v in rep.verdicts}
            for gate in ("chain", "harness", "doctrine", "self_verify", "governance", "energy_plan"):
                self.assertEqual(statuses[gate], "PASS", f"{gate} must be GREEN: {statuses}")
            self.assertTrue(rep.ok)
            self.assertEqual(rep.failed, [])
        finally:
            tmp.cleanup()

    def test_tamper_flips_chain_red(self):  # planted RED — content-bound chain
        tmp, dest = _build_temp_copy()
        try:
            spec = dest / "SpecPacket.json"
            d = json.loads(spec.read_text())
            d["missionId"] = "TAMPERED"
            spec.write_text(json.dumps(d), encoding="utf-8")
            rep = enforce_mission(dest)
            self.assertEqual(next(v for v in rep.verdicts if v.gate == "chain").status, "FAIL")
            self.assertFalse(rep.ok)
        finally:
            tmp.cleanup()

    def test_no_skips_remaining(self):
        # the golden mission exercises every STATIC gate — none should SKIP (provenance/route/plan
        # all present). The one exception is `visual`, which honestly requires a live Chromium seal
        # (run separately via `rigapp run full --serve`) and is UNAVAILABLE → SKIP in static CI. So
        # the only permitted skip is `visual`, and every non-visual gate must be GREEN.
        tmp, dest = _build_temp_copy()
        try:
            rep = enforce_mission(dest)
            self.assertLessEqual(set(rep.skipped), {"visual"}, f"unexpected SKIPs: {rep.skipped}")
            non_visual = [v for v in rep.verdicts if v.gate != "visual"]
            self.assertTrue(all(v.status == "PASS" for v in non_visual),
                            f"non-visual gates not all PASS: {[(v.gate, v.status) for v in non_visual]}")
        finally:
            tmp.cleanup()


if __name__ == "__main__":
    unittest.main()
