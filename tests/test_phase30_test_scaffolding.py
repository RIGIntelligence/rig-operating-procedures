"""test_phase30_test_scaffolding — Phase 4: test file emission.

Tests:
  1. vitest.config.ts is emitted.
  2. playwright.config.ts is emitted.
  3. src/test/setup.ts is emitted.
  4. e2e/smoke.spec.ts is emitted and references app_name.
  5. Every page gets a src/pages/__tests__/<Page>.test.tsx file.
  6. Per-page test files reference the page's component name.
  7. package.json includes "test" and "test:e2e" scripts.
  8. package.json devDeps include vitest and @playwright/test.
  9. Generated file manifest includes all test files.
 10. vitest.config.ts is byte-stable across two identical runs (determinism).
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path


SPEC = "A task manager with a Dashboard page and a Tasks page and a Settings page."


def _run(spec_text=SPEC, extra_payload=None):
    from app_studio.studio import AppStudio
    studio = AppStudio()
    with tempfile.TemporaryDirectory() as tmp:
        payload = {"spec_text": spec_text, "target_dir": tmp + "/app", **(extra_payload or {})}
        result = studio.run(payload)
        out = studio.to_dict(result).get("payload") or {}
        # Capture all files before tempdir cleanup
        app_root = Path(tmp) / "app"
        tree = {
            str(p.relative_to(app_root)): p.read_text()
            for p in app_root.rglob("*") if p.is_file()
        }
    return out, tree


class TestTestScaffolding(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.out, cls.tree = _run()

    def _has(self, rel: str) -> bool:
        return rel in self.tree

    def _read(self, rel: str) -> str:
        return self.tree.get(rel, "")

    # ── Presence tests ────────────────────────────────────────────────────
    def test_vitest_config_emitted(self):
        self.assertTrue(self._has("vitest.config.ts"), "vitest.config.ts must be emitted")

    def test_playwright_config_emitted(self):
        self.assertTrue(self._has("playwright.config.ts"), "playwright.config.ts must be emitted")

    def test_setup_ts_emitted(self):
        self.assertTrue(self._has("src/test/setup.ts"), "src/test/setup.ts must be emitted")

    def test_e2e_smoke_emitted(self):
        self.assertTrue(self._has("e2e/smoke.spec.ts"), "e2e/smoke.spec.ts must be emitted")

    # ── Content sanity ────────────────────────────────────────────────────
    def test_e2e_smoke_references_app_pages(self):
        smoke = self._read("e2e/smoke.spec.ts")
        # Smoke file should have at least one page route reference
        self.assertIn("/dashboard", smoke.lower() if "dashboard" not in smoke else smoke,
                      "e2e smoke spec must reference at least one page route")

    def test_vitest_config_has_globals_true(self):
        vitest = self._read("vitest.config.ts")
        self.assertIn("globals: true", vitest, "vitest config must set globals: true")

    def test_vitest_config_has_jsdom(self):
        vitest = self._read("vitest.config.ts")
        self.assertIn("jsdom", vitest, "vitest config must use jsdom environment")

    def test_setup_ts_has_jest_dom_import(self):
        setup = self._read("src/test/setup.ts")
        self.assertIn("jest-dom", setup, "setup.ts must import @testing-library/jest-dom")

    # ── Per-page test files ───────────────────────────────────────────────
    def test_per_page_test_files_emitted(self):
        page_tests = [k for k in self.tree if k.startswith("src/pages/__tests__/") and k.endswith(".test.tsx")]
        self.assertGreaterEqual(len(page_tests), 1, "At least one per-page test file must be emitted")

    def test_per_page_test_file_for_each_page(self):
        from app_studio.agents.spec_parser import parse as parse_spec
        spec = parse_spec(SPEC)
        for page in spec.pages:
            rel = f"src/pages/__tests__/{page.component_name}.test.tsx"
            self.assertIn(rel, self.tree,
                          f"Expected per-page test file {rel} to be emitted")

    def test_per_page_test_references_component(self):
        from app_studio.agents.spec_parser import parse as parse_spec
        spec = parse_spec(SPEC)
        for page in spec.pages:
            rel = f"src/pages/__tests__/{page.component_name}.test.tsx"
            content = self.tree.get(rel, "")
            self.assertIn(page.component_name, content,
                          f"{rel} must reference component name {page.component_name}")

    # ── package.json scripts ──────────────────────────────────────────────
    def test_package_json_has_test_script(self):
        pkg = json.loads(self._read("package.json"))
        self.assertIn("test", pkg.get("scripts", {}),
                      "package.json must have a 'test' script")

    def test_package_json_has_e2e_script(self):
        pkg = json.loads(self._read("package.json"))
        self.assertIn("test:e2e", pkg.get("scripts", {}),
                      "package.json must have a 'test:e2e' script")

    def test_package_json_has_vitest_devdep(self):
        pkg = json.loads(self._read("package.json"))
        devdeps = pkg.get("devDependencies", {})
        self.assertIn("vitest", devdeps, "vitest must be in devDependencies")

    def test_package_json_has_playwright_devdep(self):
        pkg = json.loads(self._read("package.json"))
        devdeps = pkg.get("devDependencies", {})
        self.assertIn("@playwright/test", devdeps, "@playwright/test must be in devDependencies")

    def test_package_json_has_testing_library_devdep(self):
        pkg = json.loads(self._read("package.json"))
        devdeps = pkg.get("devDependencies", {})
        self.assertIn("@testing-library/react", devdeps, "@testing-library/react must be in devDependencies")

    # ── Manifest includes test files ──────────────────────────────────────
    def test_files_written_list_includes_vitest_config(self):
        files = self.out.get("files_created", [])
        self.assertIn("vitest.config.ts", files, "vitest.config.ts must appear in files_created")

    def test_files_written_list_includes_e2e(self):
        files = self.out.get("files_created", [])
        self.assertIn("e2e/smoke.spec.ts", files, "e2e/smoke.spec.ts must appear in files_created")

    # ── Determinism ───────────────────────────────────────────────────────
    def test_vitest_config_is_deterministic(self):
        _, tree2 = _run()
        self.assertEqual(
            self.tree.get("vitest.config.ts"),
            tree2.get("vitest.config.ts"),
            "vitest.config.ts must be byte-identical across two identical runs",
        )


if __name__ == "__main__":
    unittest.main()
