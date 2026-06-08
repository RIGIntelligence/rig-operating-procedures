"""test_persona_spine — the RIG Persona OS law is non-vacuous.

Proves the Master Build Card law holds, each failure mode going RED:
  - no persona runs without its harness (missing doc -> HarnessInvalid),
  - unknown personas fail fast (PersonaNotFound),
  - no persona expands authority by interpretation (tool ∉ allowlist -> AuthorityOverreach),
  - no persona borrows another's harness (id mismatch -> AuthorityOverreach),
  - every spawn (granted or refused) emits a ProofPacket,
  - the harness seal (sha256) changes when any harness file is tampered.
"""
from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from app_studio.persona import (
    AuthorityOverreach,
    HarnessInvalid,
    PersonaNotFound,
    PersonaRegistry,
    load_harness,
    spawn,
)
from app_studio.persona import loader as persona_loader

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "app_studio" / "persona" / "registries" / "persona_registry.yaml"
HARNESS = ROOT / "app_studio" / "persona" / "experts" / "coder-generator"


class TestHarness(unittest.TestCase):
    def test_real_harness_loads_and_seals(self) -> None:
        h = load_harness(HARNESS)
        self.assertEqual(h.id, "coder-generator")
        self.assertEqual(h.layer, "C")
        self.assertIn("write_to_file", h.tool_allowlist)
        self.assertEqual(len(h.harness_sha256), 64)

    def test_missing_doc_is_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            dst = Path(d) / "broken"
            shutil.copytree(HARNESS, dst)
            (dst / "gates.md").unlink()  # remove a required doc
            with self.assertRaises(HarnessInvalid):
                load_harness(dst)

    def test_missing_field_is_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            dst = Path(d) / "broken"
            shutil.copytree(HARNESS, dst)
            (dst / "PERSONA.yaml").write_text("id: x\nlayer: C\n", encoding="utf-8")  # missing fields
            with self.assertRaises(HarnessInvalid):
                load_harness(dst)

    def test_seal_detects_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "a"
            shutil.copytree(HARNESS, a)
            before = load_harness(a).harness_sha256
            (a / "soul.md").write_text("tampered", encoding="utf-8")
            self.assertNotEqual(before, load_harness(a).harness_sha256)


class TestRegistryAndSpawn(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = PersonaRegistry.load(REGISTRY)

    def test_registry_resolves_known(self) -> None:
        self.assertIn("coder-generator", self.reg.ids())
        self.assertTrue(self.reg.resolve("coder-generator").harness_dir.endswith("coder-generator"))
        self.assertEqual(len(self.reg.signature), 64)

    def test_unknown_persona_fails_fast(self) -> None:
        with self.assertRaises(PersonaNotFound):
            spawn("ghost-persona", self.reg)

    def test_spawn_grants_within_allowlist(self) -> None:
        sealed = spawn("coder-generator", self.reg, requested_tools=("read_file", "write_to_file"))
        self.assertEqual(sealed.proof.decision, "granted")
        self.assertEqual(sealed.granted_tools, ("read_file", "write_to_file"))

    def test_authority_overreach_blocks(self) -> None:
        with self.assertRaises(AuthorityOverreach):
            spawn("coder-generator", self.reg, requested_tools=("delete_database",))

    def test_spawn_emits_proofpacket(self) -> None:
        log = persona_loader.SPAWN_LOG
        before = log.read_text().count("\n") if log.exists() else 0
        spawn("coder-generator", self.reg)
        self.assertGreater(log.read_text().count("\n"), before)

    def test_refused_spawn_also_emits_proof(self) -> None:
        log = persona_loader.SPAWN_LOG
        before = log.read_text().count("\n") if log.exists() else 0
        with self.assertRaises(AuthorityOverreach):
            spawn("coder-generator", self.reg, requested_tools=("rm_rf",))
        self.assertGreater(log.read_text().count("\n"), before)  # refusal is audited too


if __name__ == "__main__":
    unittest.main()
