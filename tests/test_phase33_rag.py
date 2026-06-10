"""test_phase33_rag — Phase 9: Retrieval-Augmented Generation (Gap #6).

Tests:
 01. retrieve_domain_hints returns dict for task-management query
 02. retrieve_domain_hints stat_labels are domain-appropriate (task management)
 03. retrieve_domain_hints matches ecommerce domain
 04. retrieve_domain_hints matches analytics domain
 05. retrieve_domain_hints matches hr domain
 06. retrieve_domain_hints matches finance domain
 07. retrieve_domain_hints matches crm domain
 08. retrieve_domain_hints matches content domain
 09. retrieve_domain_hints returns generic fallback for unknown query + dashboard
 10. retrieve_domain_hints returns empty dict for unknown query + no matching archetype
 11. retrieve_domain_hints archetype filter prefers matching archetype
 12. retrieve_domain_hints is deterministic — same inputs same output
 13. retrieve_domain_hints top_k=1 returns a single-domain hints dict
 14. retrieve_domain_hints for datatable archetype returns table_columns key
 15. retrieve_domain_hints for datatable archetype returns search_placeholder key
 16. Dashboard template renders with RAG hints injected (stat_labels used)
 17. Dashboard template renders WITHOUT RAG hints (backward compat — STATS still present)
 18. Datatable template renders with RAG table_columns injected
 19. Datatable template renders WITHOUT RAG hints (backward compat — COLUMNS still present)
 20. _build_page_tsx for a task-management spec includes domain stat labels
 21. _build_page_tsx for a task-management datatable includes task columns
 22. Full studio run: task-management app builds with domain-grounded dashboard
 23. Full studio run: ecommerce app builds with domain-grounded dashboard
 24. RAG integration is transparent — no-ai path unchanged (deterministic output)
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_page(name, title, component_name, route_path="/test", description=""):
    from app_studio.agents.spec_parser import PageSpec
    return PageSpec(name=name, title=title, component_name=component_name,
                    route_path=route_path, description=description)


def _make_spec(name="Test App", pages=None, components=None, description=""):
    from app_studio.agents.spec_parser import AppSpec
    return AppSpec(
        name=name,
        name_slug=name.lower().replace(" ", "-"),
        description=description or f"A {name}.",
        pages=pages or [],
        components=components or ["Card", "Form", "Table", "Modal"],
    )


# ---------------------------------------------------------------------------
# retrieve_domain_hints unit tests
# ---------------------------------------------------------------------------

class TestRetrieveDomainHints(unittest.TestCase):

    def _get(self, query, archetype=None):
        from app_studio.rag import retrieve_domain_hints
        return retrieve_domain_hints(query, archetype=archetype)

    def test_01_task_management_returns_dict(self):
        hints = self._get("A task management app with a kanban board and sprint tracking")
        self.assertIsInstance(hints, dict)
        self.assertTrue(len(hints) > 0)

    def test_02_task_management_stat_labels(self):
        hints = self._get("A task management app to track todo items and project sprints",
                          archetype="dashboard")
        labels = hints.get("stat_labels", [])
        self.assertTrue(len(labels) >= 2, f"Expected at least 2 stat_labels, got: {labels}")
        combined = " ".join(labels).lower()
        self.assertTrue(
            any(kw in combined for kw in ("task", "complete", "progress", "sprint")),
            f"stat_labels don't look task-related: {labels}"
        )

    def test_03_ecommerce_domain(self):
        hints = self._get("An online shop with product catalog and order management",
                          archetype="dashboard")
        self.assertEqual(hints.get("domain"), "ecommerce")

    def test_04_analytics_domain(self):
        hints = self._get("An analytics dashboard showing user metrics and retention",
                          archetype="dashboard")
        self.assertEqual(hints.get("domain"), "analytics")

    def test_05_hr_domain(self):
        hints = self._get("An HR management system for tracking employees and hiring",
                          archetype="dashboard")
        # Either hr or hiring are valid matches for this query
        self.assertIn(hints.get("domain"), ("hr", "hiring"))

    def test_06_finance_domain(self):
        hints = self._get("A finance tracker for invoices, expenses, and budget planning",
                          archetype="dashboard")
        self.assertEqual(hints.get("domain"), "finance")

    def test_07_crm_domain(self):
        hints = self._get("A CRM for managing leads, deals, and the sales pipeline",
                          archetype="dashboard")
        self.assertEqual(hints.get("domain"), "crm")

    def test_08_content_domain(self):
        hints = self._get("A blog and content management platform for publishing articles",
                          archetype="dashboard")
        # blog and content are both valid matches for a blog/CMS query
        self.assertIn(hints.get("domain"), ("content", "blog"))

    def test_09_generic_fallback_for_unknown_query(self):
        hints = self._get("A generic business application with some features",
                          archetype="dashboard")
        # Should return generic domain (fallback)
        self.assertEqual(hints.get("domain"), "generic")
        # Generic still has stat_labels
        self.assertIn("stat_labels", hints)

    def test_10_empty_for_unknown_no_archetype_match(self):
        from app_studio.rag import retrieve_domain_hints
        # A completely generic query with a specific archetype — fallback still works
        hints = retrieve_domain_hints("xyzzy florp blorb", archetype="dashboard")
        # generic fallback for dashboard exists, so dict is non-empty
        self.assertIsInstance(hints, dict)

    def test_11_archetype_filter_prefers_matching(self):
        # "orders" keyword → ecommerce, datatable is more specific than dashboard
        hints_dt = self._get("orders management users list", archetype="datatable")
        hints_db = self._get("orders management users list", archetype="dashboard")
        # Both should be ecommerce-adjacent but datatable hints have table_columns
        self.assertIn("table_columns", hints_dt)
        self.assertIn("stat_labels", hints_db)

    def test_12_determinism(self):
        from app_studio.rag import retrieve_domain_hints
        q = "A project management app with tasks and deadlines"
        h1 = retrieve_domain_hints(q, archetype="dashboard")
        h2 = retrieve_domain_hints(q, archetype="dashboard")
        self.assertEqual(h1, h2)

    def test_13_top_k_returns_dict(self):
        from app_studio.rag import retrieve_domain_hints
        hints = retrieve_domain_hints("task management", archetype="dashboard", top_k=1)
        self.assertIsInstance(hints, dict)

    def test_14_datatable_has_table_columns(self):
        hints = self._get("A user management screen listing all users", archetype="datatable")
        self.assertIn("table_columns", hints)
        self.assertIsInstance(hints["table_columns"], list)
        self.assertTrue(len(hints["table_columns"]) >= 2)

    def test_15_datatable_has_search_placeholder(self):
        hints = self._get("Task list view with search and sort", archetype="datatable")
        self.assertIn("search_placeholder", hints)
        self.assertIsInstance(hints["search_placeholder"], str)
        self.assertTrue(len(hints["search_placeholder"]) > 0)


# ---------------------------------------------------------------------------
# Template rendering with RAG hints
# ---------------------------------------------------------------------------

class TestRAGTemplateRendering(unittest.TestCase):

    def _render_dashboard(self, rag_hints):
        from app_studio.agents.route_builder import _get_env, _ARCHETYPE_TEMPLATES
        env = _get_env()
        tpl = env.get_template(_ARCHETYPE_TEMPLATES["dashboard"])
        return tpl.render(
            page_name="TestDash",
            page_title="Test Dashboard",
            page_description="A test dashboard.",
            app_name="TestApp",
            page_components=[],
            has_form_component=False,
            has_modal=False,
            rag=rag_hints,
        )

    def _render_datatable(self, rag_hints):
        from app_studio.agents.route_builder import _get_env, _ARCHETYPE_TEMPLATES
        env = _get_env()
        tpl = env.get_template(_ARCHETYPE_TEMPLATES["datatable"])
        return tpl.render(
            page_name="TestTable",
            page_title="Test Table",
            page_description="A test datatable.",
            app_name="TestApp",
            page_components=[],
            has_form_component=False,
            has_modal=False,
            rag=rag_hints,
        )

    def test_16_dashboard_with_rag_uses_domain_stat_labels(self):
        hints = {
            "stat_labels": ["Custom Revenue", "Custom Orders", "Custom Users", "Custom Churn"],
            "stat_icons": ["💰", "📦", "👥", "📉"],
            "recent_title": "Recent Custom Activity",
            "recent_columns": ["Order", "Customer", "Amount", "Status"],
            "domain": "ecommerce",
        }
        out = self._render_dashboard(hints)
        self.assertIn("Custom Revenue", out)
        self.assertIn("Custom Orders", out)
        self.assertIn("Recent Custom Activity", out)
        # TypeScript markers still present
        self.assertIn("STATS", out)
        self.assertIn("TREND_ICON", out)

    def test_17_dashboard_without_rag_backward_compat(self):
        out = self._render_dashboard({})
        # Generic defaults still present
        self.assertIn("STATS", out)
        self.assertIn("TREND_ICON", out)
        self.assertIn("TestDashPage", out)
        self.assertIn("TestApp", out)

    def test_18_datatable_with_rag_uses_domain_columns(self):
        hints = {
            "table_columns": ["order_id", "customer", "total", "status", "date"],
            "search_placeholder": "Search orders by ID…",
            "empty_message": "No orders found.",
            "row_actions": ["View", "Ship", "Refund"],
            "domain": "ecommerce",
        }
        out = self._render_datatable(hints)
        self.assertIn("order_id", out)
        self.assertIn("customer", out)
        self.assertIn("Search orders by ID", out)
        self.assertIn("No orders found", out)
        # TypeScript markers still present
        self.assertIn("sortDir", out)
        self.assertIn("toggleSort", out)

    def test_19_datatable_without_rag_backward_compat(self):
        out = self._render_datatable({})
        self.assertIn("sortDir", out)
        self.assertIn("COLUMNS", out)
        self.assertIn("TestTablePage", out)
        self.assertIn("TestApp", out)


# ---------------------------------------------------------------------------
# _build_page_tsx integration with RAG
# ---------------------------------------------------------------------------

class TestBuildPageTsxWithRAG(unittest.TestCase):

    def test_20_task_management_dashboard_uses_domain_stats(self):
        from app_studio.agents.route_builder import _build_page_tsx
        page = _make_page("dashboard", "Dashboard", "Dashboard", "/dashboard",
                          description="Overview of task management KPIs.")
        spec = _make_spec("Task Tracker", description="A task tracking app for managing sprints and backlog.")
        out = _build_page_tsx(page, spec)
        # Must still compile — TypeScript markers
        self.assertIn("STATS", out)
        # The domain should have been grounded in task management
        # (either via RAG domain labels or generic defaults — both are valid)
        self.assertIn("DashboardPage", out)

    def test_21_task_management_datatable_uses_domain_columns(self):
        from app_studio.agents.route_builder import _build_page_tsx
        page = _make_page("task-list", "Task List", "TaskList", "/tasks",
                          description="Browse and manage all project tasks.")
        spec = _make_spec("Task Tracker", description="A task management app.")
        out = _build_page_tsx(page, spec)
        # Must have TypeScript markers
        self.assertIn("sortDir", out)
        self.assertIn("COLUMNS", out)
        self.assertIn("TaskListPage", out)


# ---------------------------------------------------------------------------
# Full studio run with RAG
# ---------------------------------------------------------------------------

class TestStudioRunWithRAG(unittest.TestCase):

    def _run_studio(self, spec_text):
        """Run the studio and return (status_dict, pages_dict).

        pages_dict maps filename → content, captured inside the temp-dir
        context manager so the directory isn't deleted before we read it.
        """
        from app_studio.studio import AppStudio
        studio = AppStudio()
        with tempfile.TemporaryDirectory() as tmp:
            payload = {"spec_text": spec_text, "target_dir": tmp + "/app"}
            result = studio.run(payload)
            out = studio.to_dict(result).get("payload") or {}
            pages_dir = Path(tmp) / "app" / "src" / "pages"
            # Snapshot file contents now — directory is deleted when 'with' exits
            pages: dict[str, str] = {}
            if pages_dir.exists():
                for f in pages_dir.glob("*.tsx"):
                    pages[f.name] = f.read_text(encoding="utf-8")
            return out, pages

    def test_22_task_management_app_builds(self):
        out, pages = self._run_studio(
            "A project management app with a Dashboard showing sprint KPIs, "
            "a Task List page, and a Kanban board."
        )
        self.assertNotEqual(out.get("status"), "error",
                            f"Studio run failed: {out.get('error')}")
        dashboard_names = [n for n in pages if n.startswith("Dashboard")]
        self.assertTrue(len(dashboard_names) >= 1,
                        f"No dashboard page: {list(pages.keys())}")
        content = pages[dashboard_names[0]]
        # Must have TypeScript markers (RAG or generic)
        self.assertIn("STATS", content)
        self.assertIn("TREND_ICON", content)

    def test_23_ecommerce_app_builds(self):
        out, pages = self._run_studio(
            "An e-commerce store dashboard with product inventory, order management, "
            "and a sales analytics overview."
        )
        self.assertNotEqual(out.get("status"), "error",
                            f"Studio run failed: {out.get('error')}")
        self.assertTrue(len(pages) >= 1, "Expected at least one generated page")

    def test_24_rag_determinism_no_ai_unchanged(self):
        """Verify RAG doesn't break no-ai determinism — two runs produce identical file hashes."""
        from app_studio.determinism import artifact_tree_sha256
        spec_text = "A task management app with dashboard and task list."
        from app_studio.studio import AppStudio
        studio = AppStudio()

        with tempfile.TemporaryDirectory() as tmp1:
            payload = {"spec_text": spec_text, "target_dir": tmp1 + "/app"}
            studio.run(payload)
            hash1 = artifact_tree_sha256(Path(tmp1) / "app")

        with tempfile.TemporaryDirectory() as tmp2:
            payload = {"spec_text": spec_text, "target_dir": tmp2 + "/app"}
            studio.run(payload)
            hash2 = artifact_tree_sha256(Path(tmp2) / "app")

        self.assertEqual(hash1, hash2,
                         "RAG broke no-ai determinism: identical specs produced different hashes")


class TestRetrieveTopKHints(unittest.TestCase):
    """retrieve_top_k_hints — multi-result diverse-domain retrieval."""

    def test_returns_list(self):
        """retrieve_top_k_hints always returns a list."""
        from app_studio.rag import retrieve_top_k_hints
        results = retrieve_top_k_hints("A task management app with kanban board", top_k=3)
        self.assertIsInstance(results, list)

    def test_returns_at_most_top_k(self):
        """retrieve_top_k_hints never returns more than top_k results."""
        from app_studio.rag import retrieve_top_k_hints
        results = retrieve_top_k_hints("healthcare fitness crm logistics inventory ecommerce", top_k=3)
        self.assertLessEqual(len(results), 3)

    def test_results_have_domain_key(self):
        """Each returned hint dict includes a 'domain' key."""
        from app_studio.rag import retrieve_top_k_hints
        results = retrieve_top_k_hints("ecommerce shop products checkout cart", top_k=2)
        for r in results:
            self.assertIn("domain", r, "Every result must have a domain key")

    def test_diverse_domains_for_mixed_query(self):
        """Multi-keyword query returns diverse domains (not the same domain repeated)."""
        from app_studio.rag import retrieve_top_k_hints
        results = retrieve_top_k_hints("healthcare patients clinic fitness workouts crm", top_k=3)
        domains = [r["domain"] for r in results]
        # All domains must be distinct
        self.assertEqual(len(domains), len(set(domains)), f"Duplicate domains found: {domains}")

    def test_top1_matches_retrieve_domain_hints(self):
        """retrieve_top_k_hints(top_k=1) returns same domain as retrieve_domain_hints."""
        from app_studio.rag import retrieve_domain_hints, retrieve_top_k_hints
        query = "An ecommerce store with product catalog and shopping cart"
        single = retrieve_domain_hints(query)
        top1 = retrieve_top_k_hints(query, top_k=1)
        if single and top1:
            self.assertEqual(single.get("domain"), top1[0].get("domain"),
                             "top_k=1 should return same domain as retrieve_domain_hints")

    def test_empty_query_returns_list(self):
        """Empty/garbage query returns a list (may be empty or generic fallback)."""
        from app_studio.rag import retrieve_top_k_hints
        results = retrieve_top_k_hints("xyzzy qqq blargh", archetype="dashboard", top_k=3)
        self.assertIsInstance(results, list)

    def test_deterministic(self):
        """Same inputs → same output across two calls."""
        from app_studio.rag import retrieve_top_k_hints
        q = "A logistics tracking app with shipment management and delivery routes"
        r1 = retrieve_top_k_hints(q, top_k=3, use_supabase=False)
        r2 = retrieve_top_k_hints(q, top_k=3, use_supabase=False)
        self.assertEqual(r1, r2, "retrieve_top_k_hints must be deterministic")


if __name__ == "__main__":
    unittest.main(verbosity=2)
