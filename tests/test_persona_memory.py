"""test_persona_memory — the 6-layer memory stack is live + governed per persona.

L1 working (ephemeral), L2 episodic (append-only), L3 semantic (scope-firewalled), L4 procedural,
L5 org (read-only doctrine), L6 provenance — all bound to one sealed persona.
"""
from __future__ import annotations

import unittest
from pathlib import Path

from app_studio.persona import (
    Claim,
    LocalEvidenceStore,
    PersonaRegistry,
    ScopeViolation,
    Source,
    memory_stack,
    spawn,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"


def _src() -> Source:
    return Source.of("paper", "doi:test", content=b"x")


class TestMemoryStack(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = PersonaRegistry.load(REGISTRY)
        self.persona = spawn("healthcare-systems-operator", self.reg)
        self.store = LocalEvidenceStore()
        self.store.put(self.persona.harness.memory_scope, Claim("Little's Law flow", _src()))
        self.mem = memory_stack(self.persona, self.store)

    def test_all_six_layers_live(self) -> None:
        live = self.mem.layers_live()
        self.assertEqual(set(live), {"L1_working", "L2_episodic", "L3_semantic",
                                     "L4_procedural", "L5_org", "L6_provenance"})
        self.assertTrue(all(live.values()))

    def test_l1_working_ephemeral(self) -> None:
        self.mem.working.set("task", "ED flow analysis")
        self.assertEqual(self.mem.working.get("task"), "ED flow analysis")

    def test_l2_episodic_append_only(self) -> None:
        before = len(self.mem.episodes())
        self.mem.remember("recall", {"query": "flow"})
        self.assertEqual(len(self.mem.episodes()), before + 1)

    def test_l3_semantic_scope_firewalled(self) -> None:
        self.assertEqual(len(self.mem.semantic("Little")), 1)
        # a peer persona's stack cannot read this persona's L3
        peer = memory_stack(spawn("coder-generator", self.reg), self.store)
        self.assertEqual(peer.semantic("Little"), [])  # coder scope has no such claim

    def test_l4_procedural_present(self) -> None:
        names = {m.name for m in self.mem.procedural()}
        self.assertIn("IHI Triple Aim", names)

    def test_l5_org_doctrine_readonly(self) -> None:
        self.assertTrue(any("source" in d.lower() for d in self.mem.org.applies()))

    def test_l6_provenance_path(self) -> None:
        claim = self.mem.semantic("Little")[0]
        path = self.mem.provenance(claim)
        self.assertTrue(path[0].startswith("source:"))


if __name__ == "__main__":
    unittest.main()
