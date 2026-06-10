"""test_phase35_corpus_expansion.py — Validates the expanded domain corpus (104 patterns).

Tests:
  01. Total pattern count >= 100
  02. All new domains present: social, blog, booking, subscription, gaming, marketplace
  03. food_delivery, property_management, nonprofit, crypto, lms, fleet, hiring
  04. All patterns have required keys: id, domain, keywords, archetype, hints
  05. No duplicate IDs
  06. Retriever finds social domain for social queries
  07. Retriever finds blog domain for blog/CMS queries
  08. Retriever finds booking domain for reservation queries
  09. Retriever finds gaming domain for game/leaderboard queries
  10. Retriever finds hiring domain for ATS/candidate queries
  11. Kanban template uses COLUMN_DEFS (RAG-aware)
  12. RAG-grounded kanban uses column_labels when available
  13. retrieve_top_k_hints returns diverse domains (no duplicates)
  14. All kanban patterns have column_labels hint
  15. retrieve_domain_hints is consistent with retrieve_top_k_hints top-1
"""
from __future__ import annotations

import unittest
from pathlib import Path

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "app_studio" / "templates"


class TestCorpusExpansion(unittest.TestCase):

    def setUp(self):
        from app_studio.rag.corpus import PATTERNS
        self.patterns = PATTERNS

    def test_01_total_count(self):
        self.assertGreaterEqual(len(self.patterns), 100)

    def test_02_new_domains_present(self):
        domains = {p["domain"] for p in self.patterns}
        required = {"social", "blog", "booking", "subscription", "gaming",
                    "marketplace", "food_delivery", "property_management",
                    "nonprofit", "crypto", "lms", "fleet", "hiring"}
        missing = required - domains
        self.assertFalse(missing, f"Missing domains: {missing}")

    def test_03_all_patterns_have_required_keys(self):
        required = {"id", "domain", "keywords", "archetype", "hints"}
        for p in self.patterns:
            missing = required - set(p.keys())
            self.assertFalse(missing, f"Pattern {p.get('id')} missing keys: {missing}")

    def test_04_no_duplicate_ids(self):
        ids = [p["id"] for p in self.patterns]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate pattern IDs found")

    def test_05_all_archetypes_valid(self):
        valid = {"dashboard", "datatable", "kanban", "settings", "auth", "generic"}
        for p in self.patterns:
            arch = p.get("archetype")
            self.assertIn(arch, valid, f"Pattern {p.get('id')} has invalid archetype: {arch}")

    def test_06_social_domain_retrieval(self):
        from app_studio.rag import retrieve_domain_hints
        hints = retrieve_domain_hints("social media feed posts comments followers", archetype="dashboard")
        self.assertEqual(hints.get("domain"), "social")

    def test_07_blog_domain_retrieval(self):
        from app_studio.rag import retrieve_domain_hints
        hints = retrieve_domain_hints("blog content management publishing articles writer", archetype="dashboard")
        self.assertIn(hints.get("domain"), ("blog", "content"))

    def test_08_booking_domain_retrieval(self):
        from app_studio.rag import retrieve_domain_hints
        hints = retrieve_domain_hints("appointment booking reservation scheduling calendar", archetype="dashboard")
        self.assertEqual(hints.get("domain"), "booking")

    def test_09_gaming_domain_retrieval(self):
        from app_studio.rag import retrieve_domain_hints
        hints = retrieve_domain_hints("game player leaderboard score achievement level", archetype="dashboard")
        self.assertEqual(hints.get("domain"), "gaming")

    def test_10_hiring_domain_retrieval(self):
        from app_studio.rag import retrieve_domain_hints
        hints = retrieve_domain_hints("candidate hiring ats applicant interview offer position", archetype="dashboard")
        self.assertIn(hints.get("domain"), ("hiring", "hr"))

    def test_11_kanban_template_uses_column_defs(self):
        tpl_path = _TEMPLATES_DIR / "route.kanban.tsx.j2"
        content = tpl_path.read_text()
        self.assertIn("COLUMN_DEFS", content)

    def test_12_kanban_template_uses_rag_column_labels(self):
        tpl_path = _TEMPLATES_DIR / "route.kanban.tsx.j2"
        content = tpl_path.read_text()
        self.assertIn("rag.column_labels", content)

    def test_13_top_k_returns_diverse_domains(self):
        from app_studio.rag import retrieve_top_k_hints
        results = retrieve_top_k_hints(
            "employee management payroll onboarding training performance review",
            archetype="dashboard",
            top_k=3,
        )
        domains = [r["domain"] for r in results]
        self.assertEqual(len(domains), len(set(domains)), "Domains must be unique")

    def test_14_kanban_patterns_have_column_labels(self):
        kanban = [p for p in self.patterns if p["archetype"] == "kanban"]
        self.assertGreater(len(kanban), 0)
        for p in kanban:
            self.assertIn("column_labels", p["hints"],
                          f"Kanban pattern {p['id']} missing column_labels hint")

    def test_15_top1_consistent_with_retrieve_domain_hints(self):
        from app_studio.rag import retrieve_domain_hints, retrieve_top_k_hints
        query = "crm pipeline deal opportunity lead sales funnel"
        single = retrieve_domain_hints(query, archetype="dashboard")
        top1 = retrieve_top_k_hints(query, archetype="dashboard", top_k=1)
        if top1:
            self.assertEqual(single.get("domain"), top1[0].get("domain"))


if __name__ == "__main__":
    unittest.main()
