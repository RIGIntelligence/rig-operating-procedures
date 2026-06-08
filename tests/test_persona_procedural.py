"""test_persona_procedural — L4 procedural memory makes a persona a methodology archetype.

A persona carries its modeled-on authority's actual ordered methods (from procedural.yaml in its
sealed harness). Absent the file, it has no procedural memory but still loads (graceful).
"""
from __future__ import annotations

import unittest
from pathlib import Path

from app_studio.persona import (
    PersonaRegistry,
    apply_method,
    load_methods,
    method_names,
    spawn,
)

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"


class TestProceduralMemory(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = PersonaRegistry.load(REGISTRY)

    def test_healthcare_carries_authority_methods(self) -> None:
        h = spawn("healthcare-systems-operator", self.reg)
        names = method_names(h)
        self.assertIn("IHI Triple Aim", names)
        self.assertIn("Little's Law", names)
        steps = apply_method(h, "Little's Law")
        self.assertEqual(steps[0], "measure arrival rate")
        self.assertIn("occupancy = rate x LOS", steps)

    def test_coder_carries_iqrsqpi(self) -> None:
        c = spawn("coder-generator", self.reg)
        self.assertIn("IQRSQPI slice", method_names(c))
        self.assertEqual(apply_method(c, "IQRSQPI slice")[0], "intent")

    def test_persona_without_procedural_is_empty_not_error(self) -> None:
        cos = spawn("chief-of-staff", self.reg)  # has no procedural.yaml
        self.assertEqual(load_methods(cos), ())
        self.assertEqual(method_names(cos), ())

    def test_unknown_method_returns_empty(self) -> None:
        h = spawn("healthcare-systems-operator", self.reg)
        self.assertEqual(apply_method(h, "Porter Five Forces"), ())


if __name__ == "__main__":
    unittest.main()
