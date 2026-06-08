"""test_persona_workforce — the 3-layer workforce loads, seals, and stays firewalled.

Layer A (healthcare), Layer B (chief-of-staff, ghostwriter-voice-twin), Layer C (coder-generator):
all spawn under sealed harnesses, all three layers represented, and no persona can recall into
another's memory_scope — institutional isolation across the whole workforce.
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
EXPECTED = {"coder-generator", "healthcare-systems-operator", "chief-of-staff", "ghostwriter-voice-twin"}


class TestWorkforce(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = PersonaRegistry.load(REGISTRY)
        self.personas = {pid: spawn(pid, self.reg) for pid in self.reg.ids()}

    def test_all_registered(self) -> None:
        self.assertTrue(EXPECTED <= set(self.reg.ids()))

    def test_three_layers_present(self) -> None:
        layers = {p.harness.layer for p in self.personas.values()}
        self.assertEqual(layers, {"A", "B", "C"})

    def test_all_sealed(self) -> None:
        for p in self.personas.values():
            self.assertEqual(len(p.harness.harness_sha256), 64)
            self.assertEqual(p.proof.decision, "granted")

    def test_brand_layer_personas_have_no_outward_tools(self) -> None:
        # Layer-B (Mike's team) must not carry push/deploy/send authority by default
        for pid in ("chief-of-staff", "ghostwriter-voice-twin"):
            tools = self.personas[pid].harness.tool_allowlist
            self.assertFalse(any(t in tools for t in ("git_push", "deploy", "publish", "send")))

    def test_overreach_blocked_per_persona(self) -> None:
        with self.assertRaises(AuthorityOverreach):
            spawn("ghostwriter-voice-twin", self.reg, requested_tools=("publish",))

    def test_workforce_firewall(self) -> None:
        store = LocalEvidenceStore()
        src = Source.of("note", "n://x", content=b"x")
        for pid, p in self.personas.items():
            store.put(p.harness.memory_scope, Claim(f"secret of {pid}", src))
        # every persona recalls ONLY its own secret, never a peer's
        for pid, p in self.personas.items():
            mine = governed_recall(p, store, f"secret of {pid}", query_type="fact_check")
            self.assertEqual(len(mine), 1, pid)
            for other in self.personas:
                if other != pid:
                    self.assertEqual(governed_recall(p, store, f"secret of {other}",
                                                     query_type="fact_check"), [], f"{pid}->{other}")


if __name__ == "__main__":
    unittest.main()
