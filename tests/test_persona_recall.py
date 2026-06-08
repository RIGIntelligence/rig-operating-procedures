"""test_persona_recall — governed retrieval is scope-firewalled and source-grounded.

Ties spine + evidence: a spawned persona recalls ONLY within its harness memory_scope, every
returned claim is grounded, and unknown query routes fail. Non-vacuous — violations go RED.
"""
from __future__ import annotations

import unittest
from pathlib import Path

from app_studio.persona import (
    Claim,
    LocalEvidenceStore,
    PersonaRegistry,
    Source,
    UnknownQueryType,
    governed_recall,
    route_for,
    spawn,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"


def _src() -> Source:
    return Source.of("code", "repo://rig-app-studio/app_studio/proof.py", content=b"proof")


class TestGovernedRecall(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = PersonaRegistry.load(REGISTRY)
        self.persona = spawn("coder-generator", self.reg)
        self.store = LocalEvidenceStore()
        # seed a sourced claim inside the persona's own memory_scope
        self.scope = self.persona.harness.memory_scope
        self.store.put(self.scope, Claim("ProofPacket binds evidence by sha256", _src()))
        # and a claim in a sibling persona's scope it must NOT see
        self.store.put("experts/healthcare/experience_library", Claim("HIPAA rule", _src()))

    def test_recall_returns_grounded_in_scope(self) -> None:
        out = governed_recall(self.persona, self.store, "ProofPacket", query_type="build")
        self.assertEqual(len(out), 1)
        self.assertTrue(out[0].grounded)

    def test_recall_never_crosses_into_sibling_scope(self) -> None:
        # the persona's scope has no "HIPAA" claim; the sibling's is firewalled out -> empty
        out = governed_recall(self.persona, self.store, "HIPAA", query_type="fact_check")
        self.assertEqual(out, [])

    def test_unknown_query_type_rejected(self) -> None:
        with self.assertRaises(UnknownQueryType):
            governed_recall(self.persona, self.store, "x", query_type="telepathy")

    def test_routes_defined(self) -> None:
        self.assertEqual(route_for("strategy"), ("EvidenceGraph", "ForecastGraph", "DecisionGraph"))
        self.assertIn("CodeGraph", route_for("build"))


if __name__ == "__main__":
    unittest.main()
