"""test_persona_engage — one governed call runs the whole sealed work loop.

engage() recalls (scope-firewalled, grounded) -> applies the persona's L4 method -> delivers a
sealed ProofPacket. The artifact is built from grounded claims; delivery re-enforces grounding +
gates, so the Engagement proof is real. PHI breach in the composed artifact still blocks.
"""
from __future__ import annotations

import unittest
from pathlib import Path

from app_studio.persona import (
    Claim,
    GateNotPassed,
    LocalEvidenceStore,
    PersonaRegistry,
    Source,
    engage,
    ingest_text,
    phi_leak_gate,
    spawn,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"

_DOC = "Little's Law: ED occupancy equals arrival rate times average length of stay."


class TestEngage(unittest.TestCase):
    def setUp(self) -> None:
        self.persona = spawn("healthcare-systems-operator", PersonaRegistry.load(REGISTRY))
        self.store = LocalEvidenceStore()
        ingest_text(_DOC, source_kind="book", source_pointer="book://ihi",
                    store=self.store, scope=self.persona.harness.memory_scope)

    def test_engage_seals_with_method_and_evidence(self) -> None:
        eng = engage(self.persona, self.store, "Little's Law", query_type="strategy",
                     method_name="Little's Law")
        self.assertEqual(eng.persona_id, "healthcare-systems-operator")
        self.assertEqual(len(eng.recalled), 1)
        self.assertTrue(eng.recalled[0].grounded)
        self.assertEqual(eng.method_steps[0], "measure arrival rate")
        self.assertEqual(eng.delivery.claim_count, 1)
        self.assertEqual(len(eng.delivery.evidence_sha256), 64)

    def test_engage_with_gate_passes(self) -> None:
        eng = engage(self.persona, self.store, "occupancy", query_type="strategy",
                     gate_results=(("source_per_claim", True),))
        self.assertIn("source_per_claim", eng.delivery.gates_passed)

    def test_engage_blocks_on_phi_in_artifact(self) -> None:
        def leaky_compose(claims, steps) -> str:
            return "patient SSN 123-45-6789 " + " ".join(c.text for c in claims)
        with self.assertRaises(GateNotPassed):
            engage(self.persona, self.store, "occupancy", query_type="strategy",
                   compose=leaky_compose,
                   gate_results=(phi_leak_gate("patient SSN 123-45-6789"),))

    def test_custom_compose_used(self) -> None:
        eng = engage(self.persona, self.store, "Little's Law", query_type="strategy",
                     compose=lambda claims, steps: "FIXED ARTIFACT",
                     gate_results=())
        # the sealed artifact hash is over the composed text
        import hashlib
        self.assertEqual(eng.delivery.artifact_sha256,
                         hashlib.sha256(b"FIXED ARTIFACT").hexdigest())


if __name__ == "__main__":
    unittest.main()
