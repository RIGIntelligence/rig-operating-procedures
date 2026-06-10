"""test_phase32_archetype_templates — Phase 8: archetype-aware page templates.

Tests:
 01. _detect_archetype → 'dashboard' for dashboard keywords
 02. _detect_archetype → 'kanban' for board/kanban keywords
 03. _detect_archetype → 'auth' for login/signup keywords
 04. _detect_archetype → 'settings' for settings/preferences keywords
 05. _detect_archetype → 'datatable' for users/orders/list keywords
 06. _detect_archetype → 'generic' for unrecognised pages
 07. Dashboard template renders without error; contains page name
 08. Datatable template renders without error; contains page name
 09. Settings template renders without error; contains page name
 10. Kanban template renders without error; contains page name
 11. Auth template renders without error; contains page name
 12. Dashboard output contains stat-card markers (TREND_ICON arrows)
 13. Datatable output contains sort-direction markers (sortDir)
 14. Settings output contains tab navigation (TABS)
 15. Kanban output contains column structure (COLUMNS / ColId)
 16. Auth output contains email/password field ids
 17. _build_page_tsx selects archetype template for a dashboard spec
 18. _build_page_tsx falls back to generic for an unknown page name
 19. Determinism: identical spec → identical rendered page text (dashboard)
 20. Integration: generated app with dashboard spec emits archetype page
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_page(
    name: str,
    title: str,
    component_name: str,
    route_path: str = "/test",
    description: str = "",
):
    from app_studio.agents.spec_parser import PageSpec
    return PageSpec(
        name=name,
        title=title,
        component_name=component_name,
        route_path=route_path,
        description=description,
    )


def _make_spec(name: str = "Test App", pages=None, components=None):
    from app_studio.agents.spec_parser import AppSpec
    return AppSpec(
        name=name,
        name_slug=name.lower().replace(" ", "-"),
        description=f"A {name}.",
        pages=pages or [],
        components=components or ["Card", "Form", "Table", "Modal"],
    )


# ---------------------------------------------------------------------------
# _detect_archetype unit tests
# ---------------------------------------------------------------------------

class TestDetectArchetype(unittest.TestCase):

    def _detect(self, name: str, title: str = "", desc: str = "") -> str:
        from app_studio.agents.route_builder import _detect_archetype
        page = _make_page(name=name, title=title or name.title(), component_name=name.title(), description=desc)
        return _detect_archetype(page)

    def test_01_dashboard_by_name(self):
        self.assertEqual(self._detect("dashboard"), "dashboard")

    def test_01b_dashboard_by_desc(self):
        self.assertEqual(self._detect("home", desc="The analytics overview and metrics"), "dashboard")

    def test_02_kanban_by_name(self):
        self.assertEqual(self._detect("kanban"), "kanban")

    def test_02b_board_by_name(self):
        self.assertEqual(self._detect("taskboard", title="Task Board"), "kanban")

    def test_02c_drag_by_desc(self):
        self.assertEqual(self._detect("projects", desc="drag and drop project management"), "kanban")

    def test_03_auth_login(self):
        self.assertEqual(self._detect("login"), "auth")

    def test_03b_auth_signup(self):
        self.assertEqual(self._detect("signup"), "auth")

    def test_03c_auth_by_desc(self):
        self.assertEqual(self._detect("entry", desc="user authentication and register flow"), "auth")

    def test_04_settings_by_name(self):
        self.assertEqual(self._detect("settings"), "settings")

    def test_04b_preferences_by_name(self):
        self.assertEqual(self._detect("preferences"), "settings")

    def test_05_datatable_users(self):
        self.assertEqual(self._detect("users"), "datatable")

    def test_05b_datatable_orders(self):
        self.assertEqual(self._detect("orders"), "datatable")

    def test_05c_datatable_list_word(self):
        self.assertEqual(self._detect("task-list", title="Task List"), "datatable")

    def test_06_generic_unknown(self):
        self.assertEqual(self._detect("profile"), "generic")

    def test_06b_generic_about(self):
        self.assertEqual(self._detect("about"), "generic")


# ---------------------------------------------------------------------------
# Template render smoke tests (no AppStudio run required)
# ---------------------------------------------------------------------------

class TestArchetypeTemplateRender(unittest.TestCase):
    """Each archetype template renders to non-empty text with the right vars."""

    def _render(self, archetype: str) -> str:
        from app_studio.agents.route_builder import _ARCHETYPE_TEMPLATES, _get_env
        env = _get_env()
        template_name = _ARCHETYPE_TEMPLATES[archetype]
        tpl = env.get_template(template_name)
        return tpl.render(
            page_name="TestPage",
            page_title="Test Page",
            page_description="A generated test page.",
            app_name="TestApp",
            page_components=[],
            has_form_component=False,
            has_modal=False,
        )

    def test_07_dashboard_renders(self):
        out = self._render("dashboard")
        self.assertIn("TestPagePage", out)
        self.assertIn("TestApp", out)

    def test_08_datatable_renders(self):
        out = self._render("datatable")
        self.assertIn("TestPagePage", out)
        self.assertIn("TestApp", out)

    def test_09_settings_renders(self):
        out = self._render("settings")
        self.assertIn("TestPagePage", out)
        self.assertIn("TestApp", out)

    def test_10_kanban_renders(self):
        out = self._render("kanban")
        self.assertIn("TestPagePage", out)
        self.assertIn("TestApp", out)

    def test_11_auth_renders(self):
        out = self._render("auth")
        self.assertIn("TestPagePage", out)
        self.assertIn("TestApp", out)

    # ── Content-marker tests: confirm archetype-specific code was written ──

    def test_12_dashboard_has_trend_icons(self):
        out = self._render("dashboard")
        self.assertIn("TREND_ICON", out)
        self.assertIn("STATS", out)

    def test_13_datatable_has_sort(self):
        out = self._render("datatable")
        self.assertIn("sortDir", out)
        self.assertIn("toggleSort", out)

    def test_14_settings_has_tabs(self):
        out = self._render("settings")
        self.assertIn("TABS", out)
        self.assertIn("activeTab", out)

    def test_15_kanban_has_columns(self):
        out = self._render("kanban")
        # Template uses COLUMN_DEFS (RAG-aware dynamic columns) or COLUMNS (legacy)
        self.assertTrue("COLUMN_DEFS" in out or "COLUMNS" in out)
        self.assertIn("KanbanCard", out)

    def test_16_auth_has_email_password(self):
        out = self._render("auth")
        self.assertIn("auth-email", out)
        self.assertIn("auth-password", out)

    def test_16b_auth_has_function_export(self):
        out = self._render("auth")
        self.assertIn("export function TestPagePage", out)


# ---------------------------------------------------------------------------
# _build_page_tsx integration tests
# ---------------------------------------------------------------------------

class TestBuildPageTsx(unittest.TestCase):

    def test_17_dashboard_spec_uses_archetype_template(self):
        from app_studio.agents.route_builder import _build_page_tsx
        page = _make_page("dashboard", "Dashboard", "Dashboard", "/dashboard",
                          description="The main analytics overview.")
        spec = _make_spec("My App")
        out = _build_page_tsx(page, spec)
        # Archetype dashboard template contains STATS
        self.assertIn("STATS", out)
        self.assertIn("DashboardPage", out)

    def test_18_generic_fallback_for_unknown_page(self):
        from app_studio.agents.route_builder import _build_page_tsx
        page = _make_page("profile", "Profile", "Profile", "/profile",
                          description="User profile view.")
        spec = _make_spec("My App")
        out = _build_page_tsx(page, spec)
        # Generic template does NOT contain archetype-specific STATS/COLUMNS/TABS
        self.assertNotIn("TREND_ICON", out)
        self.assertNotIn("COLUMNS", out)
        self.assertNotIn("activeTab", out)
        # But it does contain the page function
        self.assertIn("ProfilePage", out)

    def test_19_determinism_dashboard(self):
        from app_studio.agents.route_builder import _build_page_tsx
        page = _make_page("dashboard", "Dashboard", "Dashboard", "/dashboard")
        spec = _make_spec("DeterminismApp")
        out1 = _build_page_tsx(page, spec)
        out2 = _build_page_tsx(page, spec)
        self.assertEqual(out1, out2)


# ---------------------------------------------------------------------------
# Integration test: full studio run selects archetype page
# ---------------------------------------------------------------------------

class TestArchetypeIntegration(unittest.TestCase):

    def test_20_full_run_dashboard_page_uses_archetype(self):
        from app_studio.studio import AppStudio
        spec_text = "A project management app with a Dashboard page showing KPIs and a Tasks list page."
        studio = AppStudio()
        with tempfile.TemporaryDirectory() as tmp:
            payload = {"spec_text": spec_text, "target_dir": tmp + "/app"}
            result = studio.run(payload)
            out = studio.to_dict(result).get("payload") or {}
            app_root = Path(tmp) / "app"
            pages_dir = app_root / "src" / "pages"
            # Find the dashboard page
            dashboard_files = list(pages_dir.glob("Dashboard*.tsx"))
            self.assertTrue(
                len(dashboard_files) >= 1,
                f"Expected a DashboardPage.tsx but got: {[f.name for f in pages_dir.glob('*.tsx')]}",
            )
            content = dashboard_files[0].read_text()
            # Archetype dashboard template has STATS constant
            self.assertIn("STATS", content, "Dashboard page should use archetype template with STATS")
            # Status must be non-error
            self.assertNotEqual(out.get("status"), "error")


if __name__ == "__main__":
    unittest.main(verbosity=2)
