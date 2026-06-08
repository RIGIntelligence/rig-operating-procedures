"""test_persona_delivery — the output gate is non-vacuous.

No client-facing delivery ships unless every backing claim is grounded AND every declared
blocking gate passed; the sealed DeliveryProof is content-bound (tamper changes the seal).
"""
from __future__ import annotations

import unittest
from pathlib import Path

from app_studio.persona import (
    Claim,
    GateNotPassed,
    PersonaRegistry,
    Source,
    UngroundedDelivery,
    deliver,
    spawn,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"


def _src() -> Source:
    return Source.of("paper", "doi:test", content=b"x")


class TestDelivery(unittest.TestCase):
    def setUp(self) -> None:
        self.persona = spawn("coder-generator", PersonaRegistry.load(REGISTRY))

    def test_grounded_delivery_seals(self) -> None:
        proof = deliver(self.persona, "report body",
                        [Claim("fact a", _src()), Claim("fact b", _src())],
                        gate_results=(("py_compile", True), ("pytest", True)))
        self.assertEqual(proof.claim_count, 2)
        self.assertEqual(proof.gates_passed, ("py_compile", "pytest"))
        self.assertEqual(len(proof.evidence_sha256), 64)

    def test_ungrounded_claim_blocks_delivery(self) -> None:
        with self.assertRaises(UngroundedDelivery):
            deliver(self.persona, "report", [Claim("unsourced", None)])

    def test_failed_gate_blocks_delivery(self) -> None:
        with self.assertRaises(GateNotPassed):
            deliver(self.persona, "report", [Claim("fact", _src())],
                    gate_results=(("phi_leak_scan", False),))

    def test_tamper_changes_seal(self) -> None:
        c = [Claim("fact", _src())]
        a = deliver(self.persona, "body one", c)
        b = deliver(self.persona, "body two", c)
        self.assertNotEqual(a.artifact_sha256, b.artifact_sha256)
        self.assertNotEqual(a.evidence_sha256, b.evidence_sha256)


if __name__ == "__main__":
    unittest.main()
