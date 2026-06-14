"""Characterization tests for the rig_ops -> app_studio full-stack bridge.

Pins the bridge contract: app-building procedures produce real trees with the right
tiers; authoring procedures refuse to emit code. These assert the actual tree on disk,
not the generator's self-report.
"""
import tempfile
import unittest

from rig_ops.fullstack import (
    build_from_procedure,
    is_app_builder,
    compute_gate,
    PROCEDURE_ARCHETYPE,
    AUTHORING_ONLY,
)


class TestPhase4Gate(unittest.TestCase):
    """The FULL LOOP exit-test (compute_gate) — pure, no network/npm needed."""

    def test_fullstack_pass(self):
        ok, why = compute_gate({"ok": True, "fullstack": True, "frontend_present": True}, "a4", None)
        self.assertTrue(ok, why)

    def test_fullstack_archetype_but_no_backend_blocks(self):
        ok, why = compute_gate(
            {"ok": True, "fullstack": False, "backend_present": False, "frontend_present": True}, "a4", None)
        self.assertFalse(ok)
        self.assertIn("full-stack", why)

    def test_frontend_only_needs_frontend(self):
        ok, _ = compute_gate({"ok": True, "frontend_present": True}, None, None)
        self.assertTrue(ok)
        ok2, why2 = compute_gate({"ok": True, "frontend_present": False}, None, None)
        self.assertFalse(ok2)
        self.assertIn("frontend", why2)

    def test_failed_verify_blocks_even_if_tree_ok(self):
        ok, why = compute_gate({"ok": True, "fullstack": True, "frontend_present": True}, "a4", False)
        self.assertFalse(ok)
        self.assertIn("build verification", why)

    def test_generator_failure_blocks(self):
        ok, why = compute_gate({"ok": False, "status": "error", "error": "boom"}, "a4", None)
        self.assertFalse(ok)


class TestProcedureRouting(unittest.TestCase):
    def test_app_builders_and_authoring_are_disjoint(self):
        self.assertTrue(set(PROCEDURE_ARCHETYPE).isdisjoint(AUTHORING_ONLY))

    def test_is_app_builder(self):
        self.assertTrue(is_app_builder("app-arc"))
        self.assertTrue(is_app_builder("build-slice"))
        self.assertFalse(is_app_builder("strategy-run"))

    def test_authoring_procedure_refuses_codegen(self):
        with self.assertRaises(ValueError):
            build_from_procedure("strategy-run", "decide whether to expand")

    def test_unknown_procedure_raises(self):
        with self.assertRaises(ValueError):
            build_from_procedure("does-not-exist", "x")


class TestFullStackGeneration(unittest.TestCase):
    SPEC = ("A task tracker SaaS with users and tasks. Users sign up and log in. "
            "Each task has a title, status, and owner. Dashboard lists tasks.")

    def test_app_arc_produces_real_fullstack_tree(self):
        with tempfile.TemporaryDirectory() as d:
            res = build_from_procedure("app-arc", self.SPEC, out=d + "/app")
            self.assertTrue(res["ok"], msg=res.get("error"))
            self.assertEqual(res["archetype"], "a4")
            # Both tiers must really exist on disk — this is the full-stack proof.
            self.assertTrue(res["backend_present"], msg=f"no backend: {res}")
            self.assertTrue(res["frontend_present"], msg=f"no frontend: {res}")
            self.assertTrue(res["fullstack"])
            self.assertGreater(res["file_count"], 20)
            self.assertIsNotNone(res["output_hash"])

    def test_build_slice_produces_backend(self):
        with tempfile.TemporaryDirectory() as d:
            res = build_from_procedure("build-slice", self.SPEC, out=d + "/app")
            self.assertTrue(res["ok"], msg=res.get("error"))
            self.assertEqual(res["archetype"], "a1")
            self.assertTrue(res["backend_present"], msg=f"no backend: {res}")

    def test_output_hash_present(self):
        # The bridge surfaces the generator's content hash. Byte-determinism itself is
        # app_studio's contract (gate g05_determinism), not the bridge's to re-assert.
        with tempfile.TemporaryDirectory() as d:
            res = build_from_procedure("build-slice", self.SPEC, out=d + "/app")
            self.assertTrue(res["output_hash"])
            self.assertIsInstance(res["output_hash"], str)


if __name__ == "__main__":
    unittest.main()
