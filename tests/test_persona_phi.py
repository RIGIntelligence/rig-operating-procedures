"""test_persona_phi — the PHI-leak gate fails closed and blocks delivery (synthetic breach).

Non-vacuous: clean text passes; each direct identifier is caught; and a PHI-bearing artifact
cannot be delivered by the healthcare persona (GateNotPassed).
"""
from __future__ import annotations

import unittest
from pathlib import Path

from app_studio.persona import Claim, GateNotPassed, PersonaRegistry, Source, deliver, spawn
from app_studio.persona.phi_gate import phi_leak_gate, phi_scan

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"

_CLEAN = "ED throughput improved 18% via Little's Law capacity rebalancing; payer mix shifted to VBC."
_PHI = "Patient John Doe SSN 123-45-6789, MRN 0099881, DOB: 03/14/1958, phone 555-867-5309."


class TestPhiGate(unittest.TestCase):
    def test_clean_passes(self) -> None:
        self.assertEqual(phi_leak_gate(_CLEAN), ("phi_leak_scan", True))
        self.assertEqual(phi_scan(_CLEAN), [])

    def test_phi_caught(self) -> None:
        kinds = {k for k, _ in phi_scan(_PHI)}
        self.assertTrue({"ssn", "mrn", "phone", "dob"} <= kinds, kinds)
        self.assertFalse(phi_leak_gate(_PHI)[1])

    def test_synthetic_breach_blocks_delivery(self) -> None:
        persona = spawn("healthcare-systems-operator", PersonaRegistry.load(REGISTRY))
        src = Source.of("paper", "doi:ihi", content=b"x")
        with self.assertRaises(GateNotPassed):
            deliver(persona, _PHI, [Claim("flow claim", src)], gate_results=(phi_leak_gate(_PHI),))

    def test_clean_artifact_delivers(self) -> None:
        persona = spawn("healthcare-systems-operator", PersonaRegistry.load(REGISTRY))
        src = Source.of("paper", "doi:ihi", content=b"x")
        proof = deliver(persona, _CLEAN, [Claim("flow claim", src)], gate_results=(phi_leak_gate(_CLEAN),))
        self.assertIn("phi_leak_scan", proof.gates_passed)


if __name__ == "__main__":
    unittest.main()
