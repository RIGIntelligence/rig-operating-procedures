"""Tests for the rig_ops CLI + MCP surface (Phase 3)."""
import json
import tempfile
import unittest

from rig_ops import registry
from rig_ops.cli import main as cli_main
from rig_ops import mcp


class TestRegistry(unittest.TestCase):
    def test_builders_and_authors_partition_all(self):
        self.assertEqual(
            len(registry.builders()) + len(registry.authors()),
            len(registry.PROCEDURES),
        )

    def test_every_builder_routes_in_fullstack(self):
        from rig_ops.fullstack import PROCEDURE_ARCHETYPE
        for p in registry.builders():
            self.assertIn(p.name, PROCEDURE_ARCHETYPE)

    def test_authors_match_fullstack_authoring_set(self):
        from rig_ops.fullstack import AUTHORING_ONLY
        for p in registry.authors():
            self.assertIn(p.name, AUTHORING_ONLY)


class TestCLI(unittest.TestCase):
    def test_list_json(self):
        self.assertEqual(cli_main(["list", "--json"]), 0)

    def test_build_rejects_author(self):
        # strategy-run is an author; building it must fail with a clear code.
        self.assertEqual(cli_main(["build", "strategy-run", "x"]), 2)

    def test_doctrine_unknown(self):
        self.assertEqual(cli_main(["doctrine", "nope"]), 2)


class TestMCPLogic(unittest.TestCase):
    def test_list_returns_json(self):
        data = json.loads(mcp._list())
        self.assertIn("builders", data)
        self.assertIn("authors", data)

    def test_build_author_refused(self):
        data = json.loads(mcp._build("gtm-run", "x"))
        self.assertFalse(data["ok"])

    def test_doctrine_known(self):
        text = mcp._doctrine("strategy-run")
        self.assertIn("strategy", text.lower())

    def test_build_builder_emits_fullstack(self):
        with tempfile.TemporaryDirectory() as d:
            data = json.loads(mcp._build("app-arc",
                "A task app with users and tasks. Each task has title, status, owner.",
                out=d + "/app"))
            self.assertTrue(data["ok"], msg=data.get("error"))
            self.assertTrue(data["fullstack"])


if __name__ == "__main__":
    unittest.main()
