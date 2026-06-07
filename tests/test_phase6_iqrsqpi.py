"""Phase 6 — IQRSQPI v3 control-loop runner (end-to-end capstone, non-vacuity).

Proves the loop ENFORCES the chain (no skip), runs the real gates, and only seals on a verified
proof — and that the honest-unavailable visual path is a distinct non-pass, never a fake green.
The break arms (missing packet, broken critical test, tampered chain) all block.

Run: python3 -m unittest tests.test_phase6_iqrsqpi
"""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from app_studio.contracts.v1 import PACKET_BY_FILENAME
from app_studio.process.iqrsqpi import run_loop

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "rig-v1000-mission"


def _fake_capture(req):
    return (b"PNG::" + req.process_id.encode(), b'{"ok":true}')


def _mission(tmp: Path) -> Path:
    m = tmp / "m"
    m.mkdir(parents=True)
    for fn in PACKET_BY_FILENAME:
        shutil.copy(EXAMPLE / fn, m / fn)
    shutil.copy(EXAMPLE / "DoneContract.md", m / "DoneContract.md")
    (m / "mission.json").write_text(
        json.dumps({"missionId": "rig-v1000-local-process-pack", "objective": "loop"}), encoding="utf-8"
    )
    return m


class TestLoopSeals(unittest.TestCase):
    def test_full_seal_with_adapter(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            r = run_loop(_mission(Path(t)), capture_fn=_fake_capture)
            self.assertTrue(r.sealed_and_verified, r.detail)
            self.assertEqual(r.gates["harness"], "PASS")
            self.assertEqual(r.gates["chain"], "GREEN")
            self.assertTrue(r.gates["energy"]["ok"])
            self.assertEqual(r.gates["cps_prove"]["status"], "pass")
            self.assertEqual(sum(s.sealed for s in r.stages), len(r.stages))

    def test_all_ten_stages_sealed_in_order(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            r = run_loop(_mission(Path(t)), capture_fn=_fake_capture)
            from app_studio.process.rules import packet_order
            self.assertEqual([s.stage for s in r.stages], packet_order())


class TestHonestUnavailable(unittest.TestCase):
    def test_no_adapter_is_not_a_seal(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            r = run_loop(_mission(Path(t)))  # capture_fn=None
            # everything else green...
            self.assertEqual(r.gates["harness"], "PASS")
            self.assertEqual(r.gates["chain"], "GREEN")
            self.assertTrue(r.gates["energy"]["ok"])
            # ...but visual proof unavailable -> NOT verified (no fake green)
            self.assertFalse(r.sealed_and_verified)
            self.assertEqual(r.gates["cps_prove"]["status"], "visual_proof_unavailable")


class TestLoopBreakArms(unittest.TestCase):
    def test_missing_packet_halts_loop(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            m = _mission(Path(t))
            (m / "ProofPacket.json").unlink()
            r = run_loop(m, capture_fn=_fake_capture)
            self.assertFalse(r.sealed_and_verified)
            self.assertIn("ProofPacket.json missing", r.detail)

    def test_broken_critical_test_blocks_seal(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            m = _mission(Path(t))
            spec = json.loads((m / "SpecPacket.json").read_text())
            first = spec["criticalCapabilities"][0]["id"]
            r = run_loop(m, capture_fn=_fake_capture, critical_results={first: False})
            self.assertFalse(r.sealed_and_verified)
            self.assertEqual(r.gates["cps_prove"]["status"], "fail")

    def test_tampered_chain_blocks_seal(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            m = _mission(Path(t))
            run_loop(m, capture_fn=_fake_capture)          # seal once (writes the chain)
            p = m / "IntentPacket.json"
            d = json.loads(p.read_text())
            d["objective"] = "SILENT EDIT"
            p.write_text(json.dumps(d, indent=2), encoding="utf-8")
            r = run_loop(m, capture_fn=_fake_capture, seal_from_files=False)  # re-verify only
            self.assertFalse(r.sealed_and_verified)
            self.assertNotEqual(r.gates["chain"], "GREEN")


if __name__ == "__main__":
    unittest.main()
