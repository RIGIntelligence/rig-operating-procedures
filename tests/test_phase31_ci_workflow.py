"""test_phase31_ci_workflow — Phase 5: CI workflow emission.

Tests:
  1. .github/workflows/ci.yml is emitted.
  2. The emitted YAML is valid (parseable by PyYAML).
  3. The YAML contains a 'test' job.
  4. The YAML contains a 'build' job.
  5. .github/workflows/ci.yml appears in files_created.
  6. The file is byte-stable across two identical builds (deterministic).
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path


SPEC = "An inventory manager with a Products page and an Orders page."


def _build(spec_text=SPEC):
    from app_studio.studio import AppStudio
    studio = AppStudio()
    with tempfile.TemporaryDirectory() as tmp:
        result = studio.run({"spec_text": spec_text, "target_dir": tmp + "/app"})
        out = studio.to_dict(result).get("payload") or {}
        app_root = Path(tmp) / "app"
        tree = {
            str(p.relative_to(app_root)): p.read_text()
            for p in app_root.rglob("*") if p.is_file()
        }
    return out, tree


class TestCIWorkflow(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.out, cls.tree = _build()

    CI_PATH = ".github/workflows/ci.yml"

    def _ci(self) -> str:
        return self.tree.get(self.CI_PATH, "")

    def test_ci_yml_emitted(self):
        self.assertIn(self.CI_PATH, self.tree, ".github/workflows/ci.yml must be emitted")

    def test_ci_yml_is_valid_yaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        content = self._ci()
        parsed = yaml.safe_load(content)
        self.assertIsInstance(parsed, dict, "ci.yml must be valid YAML that parses to a dict")

    def test_ci_yml_has_test_job(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        parsed = yaml.safe_load(self._ci())
        jobs = parsed.get("jobs", {})
        self.assertIn("test", jobs, "ci.yml must contain a 'test' job")

    def test_ci_yml_has_build_job(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        parsed = yaml.safe_load(self._ci())
        jobs = parsed.get("jobs", {})
        self.assertIn("build", jobs, "ci.yml must contain a 'build' job")

    def test_ci_yml_in_files_created(self):
        files = self.out.get("files_created", [])
        self.assertIn(self.CI_PATH, files,
                      ".github/workflows/ci.yml must appear in files_created")

    def test_ci_yml_is_deterministic(self):
        _, tree2 = _build()
        self.assertEqual(
            self.tree.get(self.CI_PATH),
            tree2.get(self.CI_PATH),
            ".github/workflows/ci.yml must be byte-identical across two identical runs",
        )


if __name__ == "__main__":
    unittest.main()
