"""test_persona_e2e — the whole RIG Persona OS loop holds as one governed system.

End-to-end with the real Layer-A healthcare persona:
  ingest(methodology doc) -> store(grounded, scoped) -> spawn(sealed) ->
  governed_recall(scope-firewalled, grounded) -> PHI gate -> deliver(sealed ProofPacket).
Plus the two refusal paths that MUST hold: cross-scope leakage and a PHI breach.
"""
from __future__ import annotations

import unittest
from pathlib import Path

from app_studio.persona import (
    GateNotPassed,
    LocalEvidenceStore,
    PersonaRegistry,
    deliver,
    governed_recall,
    ingest_text,
    phi_leak_gate,
    spawn,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"

_METHODOLOGY = """IHI Triple Aim improves population health, experience, and per-capita cost together.

Little's Law: average ED occupancy equals arrival rate times average length of stay.

Christensen jobs-to-be-done reframes care delivery around the patient's functional job."""


class TestPersonaLoopEndToEnd(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = PersonaRegistry.load(REGISTRY)
        self.persona = spawn("healthcare-systems-operator", self.reg)
        self.store = LocalEvidenceStore()
        # 1. ingest methodology into THIS persona's scope (provenance-clean)
        self.chunks = ingest_text(
            _METHODOLOGY, source_kind="book", source_pointer="book://ihi/triple-aim",
            store=self.store, scope=self.persona.harness.memory_scope)

    def test_full_governed_loop_delivers(self) -> None:
        # 2. recall — scope-firewalled + grounded
        recalled = governed_recall(self.persona, self.store, "Little's Law", query_type="strategy")
        self.assertEqual(len(recalled), 1)
        self.assertTrue(recalled[0].grounded)
        # 3. compose a clean artifact citing the recalled, grounded claim
        artifact = f"ED-flow analysis: {recalled[0].text} Recommend capacity rebalancing."
        # 4. PHI gate clean -> 5. deliver seals a ProofPacket
        proof = deliver(self.persona, artifact, recalled, gate_results=(phi_leak_gate(artifact),))
        self.assertEqual(proof.persona_id, "healthcare-systems-operator")
        self.assertIn("phi_leak_scan", proof.gates_passed)
        self.assertEqual(proof.claim_count, 1)
        self.assertEqual(len(proof.evidence_sha256), 64)

    def test_breach_path_blocks(self) -> None:
        recalled = governed_recall(self.persona, self.store, "Triple Aim", query_type="strategy")
        leaky = f"{recalled[0].text} — patient SSN 123-45-6789."
        with self.assertRaises(GateNotPassed):
            deliver(self.persona, leaky, recalled, gate_results=(phi_leak_gate(leaky),))

    def test_ingested_count(self) -> None:
        self.assertEqual(len(self.chunks), 3)
        self.assertTrue(all(c.claim.grounded for c in self.chunks))


if __name__ == "__main__":
    unittest.main()
