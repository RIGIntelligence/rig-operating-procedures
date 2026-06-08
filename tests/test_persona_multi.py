"""test_persona_multi — two real personas, real namespace firewall.

With coder-generator (Layer C) and healthcare-systems-operator (Layer A) both registered:
each spawns under its own sealed harness, and governed recall never crosses between their
memory_scopes — institutional isolation by construction, not by convention.
"""
from __future__ import annotations

import unittest
from pathlib import Path

from app_studio.persona import (
    AuthorityOverreach,
    Claim,
    LocalEvidenceStore,
    PersonaRegistry,
    Source,
    governed_recall,
    spawn,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"


def _src() -> Source:
    return Source.of("paper", "doi:test", content=b"x")


class TestTwoPersonas(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = PersonaRegistry.load(REGISTRY)
        self.coder = spawn("coder-generator", self.reg)
        self.health = spawn("healthcare-systems-operator", self.reg)
        self.store = LocalEvidenceStore()
        self.store.put(self.coder.harness.memory_scope, Claim("worktree isolation", _src()))
        self.store.put(self.health.harness.memory_scope, Claim("ED patient flow Little's Law", _src()))

    def test_both_registered(self) -> None:
        self.assertTrue({"coder-generator", "healthcare-systems-operator"} <= set(self.reg.ids()))

    def test_layers(self) -> None:
        self.assertEqual(self.coder.harness.layer, "C")
        self.assertEqual(self.health.harness.layer, "A")

    def test_healthcare_overreach_blocked(self) -> None:
        with self.assertRaises(AuthorityOverreach):
            spawn("healthcare-systems-operator", self.reg, requested_tools=("git_push",))

    def test_firewall_coder_cannot_read_healthcare(self) -> None:
        # coder recalling a healthcare term returns nothing — its scope has no such claim,
        # and the healthcare scope is firewalled out of its recall.
        out = governed_recall(self.coder, self.store, "patient flow", query_type="build")
        self.assertEqual(out, [])

    def test_firewall_healthcare_cannot_read_coder(self) -> None:
        out = governed_recall(self.health, self.store, "worktree", query_type="strategy")
        self.assertEqual(out, [])

    def test_each_reads_its_own(self) -> None:
        self.assertEqual(len(governed_recall(self.coder, self.store, "worktree", query_type="build")), 1)
        self.assertEqual(len(governed_recall(self.health, self.store, "flow", query_type="strategy")), 1)


if __name__ == "__main__":
    unittest.main()
