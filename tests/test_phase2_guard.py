"""Phase 2 — fail-closed guard + derived mission state (non-vacuity).

Proves every refusal arm bites: unknown stage, re-seal, skip, and out-of-order all DENY; only
the exact next stage is allowed. And that a mission's state is derived from the sealed chain,
with a full example walk reaching harness PASS.

Run: python3 -m unittest tests.test_phase2_guard
"""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from app_studio.checks.rig_v1000_harness import run_harness
from app_studio.contracts.v1 import PACKET_BY_FILENAME
from app_studio.mission import GuardDenied, Mission
from app_studio.process import Guard, packet_order
from app_studio.process.next_action import next_action

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "rig-v1000-mission"
ORDER = packet_order()  # the production stage order


class TestGuard(unittest.TestCase):
    def test_unknown_stage_denied(self) -> None:
        self.assertFalse(Guard().can_seal("BogusPacket.json", []).allowed)

    def test_first_stage_allowed_on_empty(self) -> None:
        d = Guard().can_seal(ORDER[0], [])
        self.assertTrue(d.allowed, d.reason)

    def test_out_of_order_denied(self) -> None:
        # sealing ProofPacket first (skipping everything) must be refused
        d = Guard().can_seal("ProofPacket.json", [])
        self.assertFalse(d.allowed)
        self.assertEqual(d.expected, ORDER[0])

    def test_skip_denied(self) -> None:
        # Intent sealed, then jump to Spec (skipping QuestionLedger + Research) -> deny
        d = Guard().can_seal("SpecPacket.json", ["IntentPacket.json"])
        self.assertFalse(d.allowed)
        self.assertEqual(d.expected, "QuestionLedgerPacket.json")

    def test_reseal_denied(self) -> None:
        d = Guard().can_seal("IntentPacket.json", ["IntentPacket.json"])
        self.assertFalse(d.allowed)
        self.assertIn("append-only", d.reason)

    def test_full_order_walks_green(self) -> None:
        guard, sealed = Guard(), []
        for stage in ORDER:
            self.assertTrue(guard.can_seal(stage, sealed).allowed, f"{stage} should be next")
            sealed.append(stage)
        self.assertIsNone(guard.next_stage(sealed))  # chain complete

    def test_next_action_progression(self) -> None:
        self.assertEqual(next_action([]).stage, ORDER[0])
        self.assertIsNone(next_action(list(ORDER)).stage)


class TestMissionState(unittest.TestCase):
    def test_new_then_empty_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            m = Mission.new(Path(tmp) / "m", "demo", "prove it")
            st = m.state()
            self.assertEqual(st["missionId"], "demo")
            self.assertEqual(st["sealedStages"], [])
            self.assertEqual(st["next"], "IntentPacket.json")

    def test_seal_intent_advances_state(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            m = Mission.new(Path(tmp) / "m", "demo", "prove it")
            intent = PACKET_BY_FILENAME["IntentPacket.json"].model_validate(
                json.loads((EXAMPLE / "IntentPacket.json").read_text())
            )
            m.seal_packet(intent)
            st = m.state()
            self.assertEqual(st["sealedStages"], ["IntentPacket.json"])
            self.assertEqual(st["next"], "QuestionLedgerPacket.json")
            self.assertTrue(st["chainOk"])

    def test_seal_out_of_order_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            m = Mission.new(Path(tmp) / "m", "demo", "prove it")
            proof = PACKET_BY_FILENAME["ProofPacket.json"].model_validate(
                json.loads((EXAMPLE / "ProofPacket.json").read_text())
            )
            with self.assertRaises(GuardDenied):
                m.seal_packet(proof)

    def test_full_example_walk_reaches_harness_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mdir = Path(tmp) / "m"
            m = Mission.new(mdir, "rig-v1000-local-process-pack", "walk the chain")
            for fn, model in PACKET_BY_FILENAME.items():  # dict preserves packetOrder
                pkt = model.model_validate(json.loads((EXAMPLE / fn).read_text()))
                m.seal_packet(pkt)
            shutil.copy(EXAMPLE / "DoneContract.md", mdir / "DoneContract.md")

            self.assertEqual(m.store.verify_chain(), [])
            self.assertEqual(m.sealed_stages(), list(ORDER))
            self.assertEqual(run_harness(mdir).status, "PASS")


if __name__ == "__main__":
    unittest.main()
