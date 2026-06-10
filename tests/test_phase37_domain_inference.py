"""test_phase37_domain_inference.py — domain detection + page completion in spec_parser."""
from __future__ import annotations

import unittest

from app_studio.agents.spec_parser import (
    _complete_domain_pages,
    _detect_domain,
    _make_page_spec,
    parse,
)


class TestDetectDomain(unittest.TestCase):
    """Tests for _detect_domain() signal matching."""

    def test_healthcare_explicit(self):
        self.assertEqual(_detect_domain("A patient portal for appointments and doctors"), "healthcare")

    def test_healthcare_clinical(self):
        self.assertEqual(_detect_domain("EMR for hospital use — prescriptions, clinic records"), "healthcare")

    def test_food_delivery(self):
        self.assertEqual(_detect_domain("Food delivery app with restaurant orders and courier tracking"), "food_delivery")

    def test_fleet_management(self):
        self.assertEqual(_detect_domain("Fleet management system with truck dispatch and driver assignments"), "fleet")

    def test_lms(self):
        self.assertEqual(_detect_domain("Learning management system for online courses and assignments"), "lms")

    def test_hiring(self):
        self.assertEqual(_detect_domain("Applicant tracking system for recruitment and candidate management"), "hiring")

    def test_property(self):
        self.assertEqual(_detect_domain("Property management portal for landlords, tenants, and leases"), "property")

    def test_gym(self):
        self.assertEqual(_detect_domain("Gym membership management system for fitness centers"), "gym")

    def test_crm(self):
        self.assertEqual(_detect_domain("CRM platform with sales pipeline and lead management"), "crm")

    def test_generic_returns_none(self):
        self.assertIsNone(_detect_domain("A simple todo app with tasks"))

    def test_empty_returns_none(self):
        self.assertIsNone(_detect_domain("Build me something"))

    def test_strongest_signal_wins(self):
        # "patient" (healthcare) + "fleet" — healthcare has more signals
        result = _detect_domain("Hospital patient portal with appointment scheduling and clinic fleet")
        self.assertEqual(result, "healthcare")


class TestCompleteDomainPages(unittest.TestCase):
    """Tests for _complete_domain_pages() page augmentation."""

    def test_healthcare_adds_missing_pages(self):
        pages = [_make_page_spec("dashboard", "Dashboard", "Overview")]
        result = _complete_domain_pages(pages, "healthcare")
        names = {p.name for p in result}
        # Should have added appointments and patients
        self.assertIn("appointments", names)
        self.assertIn("patients", names)
        # Dashboard already existed — no duplicate
        self.assertEqual(sum(1 for p in result if p.name == "dashboard"), 1)

    def test_healthcare_no_duplicates_if_all_exist(self):
        existing = [
            _make_page_spec("appointments", "Appointments", "desc"),
            _make_page_spec("patients", "Patients", "desc"),
            _make_page_spec("dashboard", "Dashboard", "desc"),
        ]
        result = _complete_domain_pages(existing, "healthcare")
        self.assertEqual(len(result), 3)  # nothing added

    def test_fleet_adds_vehicles_drivers_routes(self):
        pages = []
        result = _complete_domain_pages(pages, "fleet")
        names = {p.name for p in result}
        self.assertIn("vehicles", names)
        self.assertIn("drivers", names)
        self.assertIn("routes", names)

    def test_lms_adds_courses_students_assignments(self):
        pages = []
        result = _complete_domain_pages(pages, "lms")
        names = {p.name for p in result}
        self.assertIn("courses", names)
        self.assertIn("students", names)
        self.assertIn("assignments", names)

    def test_crm_adds_contacts_deals(self):
        pages = []
        result = _complete_domain_pages(pages, "crm")
        names = {p.name for p in result}
        self.assertIn("contacts", names)
        self.assertIn("deals", names)

    def test_existing_pages_preserved(self):
        # User explicitly specified a custom page — it must survive
        pages = [_make_page_spec("analytics", "Analytics", "Custom page")]
        result = _complete_domain_pages(pages, "healthcare")
        names = {p.name for p in result}
        self.assertIn("analytics", names)

    def test_unknown_domain_noop(self):
        pages = [_make_page_spec("tasks", "Tasks", "todo")]
        result = _complete_domain_pages(pages, "unknown_domain_xyz")
        self.assertEqual(len(result), 1)

    def test_dashboard_not_added_when_home_exists(self):
        pages = [_make_page_spec("home", "Home", "Landing page")]
        result = _complete_domain_pages(pages, "healthcare")
        # "home" satisfies the dashboard check — dashboard should not be added
        dashboard_count = sum(1 for p in result if "dashboard" in p.name.lower())
        self.assertEqual(dashboard_count, 0)

    def test_route_paths_are_valid(self):
        pages = []
        result = _complete_domain_pages(pages, "fleet")
        for p in result:
            self.assertTrue(p.route_path.startswith("/"), f"Bad route: {p.route_path}")
            self.assertNotIn(" ", p.route_path, f"Space in route: {p.route_path}")


class TestParseWithDomainInference(unittest.TestCase):
    """Integration tests: parse() wires domain inference end-to-end."""

    def test_healthcare_spec_gets_core_pages(self):
        spec = "A patient portal for scheduling appointments with doctors at our clinic"
        result = parse(spec)
        names = {p.name for p in result.pages}
        # appointments extracted directly; patients (or patient singular) covered by domain
        self.assertIn("appointments", names)
        # Either "patients" (domain-added) or "patient" (spec-extracted) should be present
        self.assertTrue("patients" in names or "patient" in names, f"No patient page in: {names}")

    def test_fleet_spec_gets_core_pages(self):
        spec = "A fleet management system to track trucks and manage driver dispatch"
        result = parse(spec)
        names = {p.name for p in result.pages}
        self.assertIn("vehicles", names)
        # Either "drivers" (domain) or "driver" (extracted singular) should be present
        self.assertTrue("drivers" in names or "driver" in names, f"No driver page in: {names}")

    def test_food_delivery_spec_gets_core_pages(self):
        spec = "A food delivery platform for restaurants with order management and courier tracking"
        result = parse(spec)
        names = {p.name for p in result.pages}
        # Either "orders" (domain) or "order" (extracted singular) should be present
        self.assertTrue("orders" in names or "order" in names, f"No order page in: {names}")

    def test_generic_spec_unchanged_count(self):
        # A pure task-management spec should not grow via domain inference
        spec = "A simple todo app with a Tasks page and a Dashboard"
        before = parse(spec)
        # No domain should fire for a generic todo app
        domain = _detect_domain(spec)
        self.assertIsNone(domain)
        # Pages extracted normally
        self.assertGreaterEqual(len(before.pages), 1)

    def test_no_page_duplicates_after_inference(self):
        spec = "A patient portal with appointments, patients, and doctor search"
        result = parse(spec)
        names = [p.name for p in result.pages]
        self.assertEqual(len(names), len(set(names)), f"Duplicate pages: {names}")

    def test_lms_spec_completeness(self):
        spec = "An LMS for managing online learning courses and student assignments"
        result = parse(spec)
        names = {p.name for p in result.pages}
        self.assertIn("courses", names)

    def test_crm_spec_completeness(self):
        spec = "A CRM with a sales pipeline for managing leads and contacts"
        result = parse(spec)
        names = {p.name for p in result.pages}
        self.assertIn("contacts", names)


if __name__ == "__main__":
    unittest.main()
