"""Non-vacuity tests for the typed packet spine (contracts/v1 + packet_store).

Proves four things actually bite:
  1. ONE SYSTEM — every example packet loads into its typed model, and a mission re-emitted
     from typed packets passes the v1000 harness (typed -> JSON -> harness GREEN), including
     the ProofPacket's self-verifying hashChain.
  2. STRICT — extra fields, out-of-range confidence, and missing required fields are rejected
     at construction.
  3. WIRE AGREEMENT — contracts/v1 CriticalCapability/CriticalResult serialize byte-identically
     to the critical/ dataclasses the gate uses.
  4. TAMPER -> RED — the append-only hash chain flips RED on packet-content tamper, on
     ledger-entry tamper, and refuses a re-appended packet name.

Pure stdlib + pydantic. Run: python3 -m unittest tests.test_packet_spine
"""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from pydantic import ValidationError

from app_studio.checks.rig_v1000_harness import run_harness
from app_studio.contracts.packet_store import PacketStore
from app_studio.contracts.v1 import (
    PACKET_BY_FILENAME,
    Claim,
    CriticalCapability,
    CriticalResult,
    IntentPacket,
    SpecPacket,
)
from app_studio.critical import CriticalCapability as DCap
from app_studio.critical import CriticalResult as DRes
from app_studio.proof import _canonical_json

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "rig-v1000-mission"


def _intent(mission_id: str = "store-test") -> IntentPacket:
    return IntentPacket(
        mission_id=mission_id,
        owner="RIG",
        objective="prove the chain",
        success_criteria=["chain verifies", "tamper goes red"],
    )


def _spec(mission_id: str = "store-test") -> SpecPacket:
    return SpecPacket(
        mission_id=mission_id,
        acceptance_criteria=["spec accepts"],
        deterministic_boundary={"deterministic": ["x"], "agentic": []},
    )


class TestOneSystem(unittest.TestCase):
    def test_every_example_packet_loads_into_its_model(self) -> None:
        for filename, model in PACKET_BY_FILENAME.items():
            data = json.loads((EXAMPLE / filename).read_text(encoding="utf-8"))
            obj = model.model_validate(data)  # raises if the typed layer rejects a real packet
            self.assertEqual(obj.packet, filename[: -len(".json")])

    def test_typed_mission_passes_harness(self) -> None:
        """Re-emit every example packet THROUGH the typed models, then run the harness on the
        rebuilt mission. Proves typed -> JSON is byte-faithful enough that the harness — incl.
        the ProofPacket hashChain self-check and the critical-set gate — stays GREEN."""
        with tempfile.TemporaryDirectory() as tmp:
            mission = Path(tmp) / "mission"
            mission.mkdir()
            for filename, model in PACKET_BY_FILENAME.items():
                data = json.loads((EXAMPLE / filename).read_text(encoding="utf-8"))
                obj = model.model_validate(data)
                (mission / filename).write_text(
                    json.dumps(obj.to_packet_dict(), indent=2), encoding="utf-8"
                )
            shutil.copy(EXAMPLE / "DoneContract.md", mission / "DoneContract.md")

            result = run_harness(mission)

        self.assertEqual(result.status, "PASS", result.failures)

    def test_transition_from_to_aliases_round_trip(self) -> None:
        ux = json.loads((EXAMPLE / "UXWorkflowPacket.json").read_text(encoding="utf-8"))
        obj = PACKET_BY_FILENAME["UXWorkflowPacket.json"].model_validate(ux)
        dumped = obj.to_packet_dict()
        first = dumped["workflows"][0]["transitions"][0]
        self.assertIn("from", first)
        self.assertIn("to", first)
        self.assertNotIn("from_", first)


class TestStrict(unittest.TestCase):
    def test_extra_field_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            IntentPacket(
                mission_id="m", owner="o", objective="x",
                success_criteria=["a"], bogus=1,  # type: ignore[call-arg]
            )

    def test_confidence_out_of_range_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            Claim(claim="c", source="s", confidence=2.0)

    def test_missing_required_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            IntentPacket(mission_id="m")  # type: ignore[call-arg]


class TestWireAgreement(unittest.TestCase):
    def test_critical_capability_wire_matches_gate_dataclass(self) -> None:
        typed = CriticalCapability(id="x", statement="s", verify_command="c").model_dump(by_alias=True)
        gate = DCap(id="x", statement="s", verify_command="c").to_dict()
        self.assertEqual(typed, gate)

    def test_critical_result_wire_matches_gate_dataclass(self) -> None:
        typed = CriticalResult(id="x", passed=True, exit_code=0, evidence_sha256="ab").model_dump(by_alias=True)
        gate = DRes(id="x", passed=True, exit_code=0, evidence_sha256="ab").to_dict()
        self.assertEqual(typed, gate)


class TestStoreReusesProofCanonical(unittest.TestCase):
    def test_canonical_is_proof_canonical(self) -> None:
        p = _intent()
        self.assertEqual(p.to_canonical(), _canonical_json(p.to_packet_dict()))


class TestStoreChain(unittest.TestCase):
    def test_append_then_verify_green(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = PacketStore(Path(tmp) / "m")
            store.append(_intent())
            store.append(_spec())
            self.assertEqual(store.packet_names(), ["IntentPacket", "SpecPacket"])
            self.assertEqual(store.verify_chain(), [])

    def test_packet_content_tamper_is_red(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mission = Path(tmp) / "m"
            store = PacketStore(mission)
            store.append(_intent())
            store.append(_spec())
            # Mutate a value in a sealed packet file (valid shape, different content).
            target = mission / "IntentPacket.json"
            data = json.loads(target.read_text(encoding="utf-8"))
            data["objective"] = "SILENTLY CHANGED"
            target.write_text(json.dumps(data, indent=2), encoding="utf-8")

            failures = store.verify_chain()
            self.assertTrue(failures, "tampered packet must not verify GREEN")
            self.assertTrue(any("tampered" in f for f in failures), failures)

    def test_ledger_entry_tamper_is_red(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mission = Path(tmp) / "m"
            store = PacketStore(mission)
            store.append(_intent())
            ledger_path = mission / ".rig" / "packet_chain.json"
            ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
            ledger["entries"][0]["packetSha256"] = "0" * 64  # forge the recorded hash
            ledger_path.write_text(json.dumps(ledger, indent=2), encoding="utf-8")

            failures = store.verify_chain()
            self.assertTrue(any("tampered" in f for f in failures), failures)

    def test_append_only_refuses_duplicate_packet(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = PacketStore(Path(tmp) / "m")
            store.append(_intent())
            with self.assertRaises(ValueError):
                store.append(_intent())


if __name__ == "__main__":
    unittest.main()
