"""test_persona_evidence — the EvidenceGraph law is non-vacuous.

Proves "no claim ships without a source" and the substrate guardrails go RED on violation:
  - unsourced claim is rejected (ground / store.put),
  - the memory write gate rejects a write missing any mandatory provenance field,
  - the namespace firewall blocks a persona reading outside its memory_scope,
  - a sourced claim yields a source -> claim -> evidence provenance path.
"""
from __future__ import annotations

import unittest

from app_studio.persona import (
    BeliefWriteRejected,
    Claim,
    LocalEvidenceStore,
    ScopeViolation,
    Source,
    UnsourcedClaim,
    ground,
    provenance_path,
    read_scoped,
    write_belief,
)
from app_studio.persona.evidence import WRITE_GATE_FIELDS


def _src() -> Source:
    return Source.of("paper", "doi:10.1/porter-five-forces", content=b"five forces")


class TestSourcePerClaim(unittest.TestCase):
    def test_unsourced_claim_rejected(self) -> None:
        with self.assertRaises(UnsourcedClaim):
            ground(Claim(text="market is great", source=None))

    def test_sourced_claim_passes_and_has_provenance(self) -> None:
        c = ground(Claim(text="rivalry is high", source=_src(), confidence=0.8))
        path = provenance_path(c)
        self.assertTrue(path[0].startswith("source:paper:"))
        self.assertIn("claim:rivalry is high", path[1])
        self.assertTrue(path[2].startswith("evidence:sha256:"))

    def test_store_refuses_unsourced(self) -> None:
        store = LocalEvidenceStore()
        with self.assertRaises(UnsourcedClaim):
            store.put("experts/x", Claim(text="vibes", source=None))


class TestWriteGate(unittest.TestCase):
    def _full(self) -> dict:
        return {k: "v" for k in WRITE_GATE_FIELDS}

    def test_full_write_passes(self) -> None:
        self.assertEqual(write_belief(self._full())["source"], "v")

    def test_missing_field_rejected(self) -> None:
        for drop in ("source", "confidence", "rollback_id", "contradiction_status"):
            bad = self._full()
            del bad[drop]
            with self.assertRaises(BeliefWriteRejected):
                write_belief(bad)


class TestNamespaceFirewall(unittest.TestCase):
    def setUp(self) -> None:
        self.store = LocalEvidenceStore()
        self.store.put("experts/coder-generator", Claim("uses TDD", _src()))
        self.store.put("experts/healthcare", Claim("HIPAA bound", _src()))

    def test_in_scope_read_ok(self) -> None:
        out = read_scoped(self.store, "experts/coder-generator", "experts/coder-generator", "TDD")
        self.assertEqual(len(out), 1)

    def test_nested_scope_read_ok(self) -> None:
        self.store.put("experts/coder-generator/experience_library", Claim("pattern X", _src()))
        out = read_scoped(self.store, "experts/coder-generator",
                          "experts/coder-generator/experience_library", "pattern")
        self.assertEqual(len(out), 1)

    def test_cross_persona_read_blocked(self) -> None:
        with self.assertRaises(ScopeViolation):
            read_scoped(self.store, "experts/coder-generator", "experts/healthcare", "HIPAA")


if __name__ == "__main__":
    unittest.main()
