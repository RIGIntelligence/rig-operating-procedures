"""Phase 2 — rigapp CLI smoke + guard wiring (non-vacuity).

Proves the CLI wraps the library faithfully: mission new/status/next work, a guard-denied seal
exits 2 (RED) with a reason, an unknown packet exits 2, and verify wires chain + harness.

Run: python3 -m unittest tests.test_rigapp_cli
"""
from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from app_studio.contracts.v1 import IntentPacket, PACKET_BY_FILENAME
from app_studio.rigapp.cli import main

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "rig-v1000-mission"


def _run(argv):
    """Run the CLI, capture exit code + parsed JSON stdout."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = main(argv)
    out = buf.getvalue().strip()
    parsed = json.loads(out) if out else None
    return code, parsed


def _write_packet(path: Path, filename: str) -> Path:
    """Re-emit an example packet through its typed model to a file."""
    model = PACKET_BY_FILENAME[filename]
    obj = model.model_validate(json.loads((EXAMPLE / filename).read_text()))
    fp = path / filename
    fp.write_text(json.dumps(obj.to_packet_dict(), indent=2), encoding="utf-8")
    return fp


class TestRigappCli(unittest.TestCase):
    def test_mission_new_and_next(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mdir = str(Path(tmp) / "m")
            code, out = _run(["mission", "new", "--dir", mdir, "--id", "demo", "--objective", "x"])
            self.assertEqual(code, 0)
            self.assertTrue((Path(mdir) / "mission.json").exists())
            code, nxt = _run(["next", "--dir", mdir])
            self.assertEqual(code, 0)
            self.assertEqual(nxt["stage"], "IntentPacket.json")

    def test_seal_intent_then_status(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mdir = Path(tmp) / "m"
            _run(["mission", "new", "--dir", str(mdir), "--id", "demo", "--objective", "x"])
            f = _write_packet(Path(tmp), "IntentPacket.json")
            code, out = _run(["packet", "seal", "--dir", str(mdir), "--file", str(f)])
            self.assertEqual(code, 0, out)
            self.assertTrue(out["ok"])
            self.assertEqual(out["next"], "QuestionLedgerPacket.json")

    def test_out_of_order_seal_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mdir = Path(tmp) / "m"
            _run(["mission", "new", "--dir", str(mdir), "--id", "demo", "--objective", "x"])
            f = _write_packet(Path(tmp), "ProofPacket.json")  # not the first stage
            code, out = _run(["packet", "seal", "--dir", str(mdir), "--file", str(f)])
            self.assertEqual(code, 2)
            self.assertIn("out of order", out["denied"])

    def test_unknown_packet_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mdir = Path(tmp) / "m"
            _run(["mission", "new", "--dir", str(mdir), "--id", "demo", "--objective", "x"])
            bad = Path(tmp) / "bad.json"
            bad.write_text(json.dumps({"packet": "NopePacket", "missionId": "x"}), encoding="utf-8")
            code, out = _run(["packet", "seal", "--dir", str(mdir), "--file", str(bad)])
            self.assertEqual(code, 2)
            self.assertFalse(out["ok"])

    def test_verify_incomplete_mission_is_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mdir = Path(tmp) / "m"
            _run(["mission", "new", "--dir", str(mdir), "--id", "demo", "--objective", "x"])
            f = _write_packet(Path(tmp), "IntentPacket.json")
            _run(["packet", "seal", "--dir", str(mdir), "--file", str(f)])
            code, out = _run(["packet", "verify", "--dir", str(mdir)])
            self.assertEqual(code, 1)            # harness fails: incomplete chain
            self.assertEqual(out["chain"], "GREEN")  # but the (partial) chain is intact


if __name__ == "__main__":
    unittest.main()
