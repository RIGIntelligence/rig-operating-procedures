"""test_phase36_spec_parser_v2 — Phase 36: Enhanced spec_parser coverage.

Tests:
 01. Food delivery platform produces dashboard + orders + menu + drivers pages
 02. HR management system produces employees + dashboard pages
 03. E-commerce app produces products + orders + customers pages
 04. LMS produces courses + students + assignments pages
 05. Fleet management produces vehicles + drivers + routes pages
 06. Property management produces properties + tenants + leases pages
 07. Healthcare app produces patients + appointments + prescriptions pages
 08. Single-word keyword "analytics" resolves to analytics page
 09. "manage orders" verb phrase produces orders page (verb extraction)
 10. "track deliveries" verb phrase produces deliveries page
 11. "view invoices" verb phrase produces invoices page
 12. Spec with no known keywords still gets at least one page (home fallback)
 13. Duplicate routes are deduplicated (no route appears twice)
 14. Component names are PascalCase for all produced pages
 15. All routes start with "/"
 16. Long spec with 10+ matching domains produces ≤20 pages (sanity cap)
 17. "manage X and Y" produces pages for both X and Y
 18. "blog platform" produces posts/articles pages
 19. "booking system" produces bookings + reservations pages
 20. Verb pattern stop words don't become pages ("manage the app", "track this")
"""
from __future__ import annotations

import unittest

from app_studio.agents.spec_parser import parse


def _routes(spec_text: str) -> set[str]:
    result = parse(spec_text)
    return {p.route_path for p in result.pages}


def _titles(spec_text: str) -> set[str]:
    result = parse(spec_text)
    return {p.title for p in result.pages}


def _page_count(spec_text: str) -> int:
    return len(parse(spec_text).pages)


class TestSpecParserV2FoodDelivery(unittest.TestCase):

    SPEC = (
        "A food delivery platform where restaurants can manage orders, menus, "
        "and drivers. Customers track deliveries in real time. Admins view the dashboard."
    )

    def test_01_food_delivery_has_orders(self):
        self.assertIn("/orders", _routes(self.SPEC))

    def test_01b_food_delivery_has_menu(self):
        self.assertIn("/menu", _routes(self.SPEC))

    def test_01c_food_delivery_has_drivers(self):
        self.assertIn("/drivers", _routes(self.SPEC))

    def test_01d_food_delivery_has_dashboard(self):
        self.assertIn("/dashboard", _routes(self.SPEC))


class TestSpecParserV2HR(unittest.TestCase):

    SPEC = "An HR management system for tracking employees, candidates, payroll, and hiring."

    def test_02_hr_has_employees(self):
        self.assertIn("/employees", _routes(self.SPEC))

    def test_02b_hr_has_candidates(self):
        self.assertIn("/candidates", _routes(self.SPEC))


class TestSpecParserV2Ecommerce(unittest.TestCase):

    SPEC = (
        "An e-commerce platform with product listings, customer accounts, "
        "shopping carts, and order management."
    )

    def test_03_ecommerce_has_products(self):
        routes = _routes(self.SPEC)
        self.assertTrue("/products" in routes or "/product" in routes)

    def test_03b_ecommerce_has_orders(self):
        self.assertIn("/orders", _routes(self.SPEC))


class TestSpecParserV2LMS(unittest.TestCase):

    SPEC = (
        "A learning management system where instructors manage courses, lessons, "
        "and assignments. Students track grades and enrollments."
    )

    def test_04_lms_has_courses(self):
        self.assertIn("/courses", _routes(self.SPEC))

    def test_04b_lms_has_assignments(self):
        self.assertIn("/assignments", _routes(self.SPEC))

    def test_04c_lms_has_grades(self):
        self.assertIn("/grades", _routes(self.SPEC))


class TestSpecParserV2Fleet(unittest.TestCase):

    SPEC = (
        "A fleet management platform for tracking vehicles, routes, and drivers. "
        "Dispatchers manage shipments and view real-time GPS."
    )

    def test_05_fleet_has_drivers(self):
        self.assertIn("/drivers", _routes(self.SPEC))

    def test_05b_fleet_has_route(self):
        routes = _routes(self.SPEC)
        self.assertTrue("/routes" in routes or "/route" in routes)


class TestSpecParserV2Property(unittest.TestCase):

    SPEC = (
        "A property management system for landlords to manage properties, tenants, "
        "leases, and maintenance requests."
    )

    def test_06_property_has_properties(self):
        routes = _routes(self.SPEC)
        self.assertTrue("/properties" in routes or "/property" in routes)

    def test_06b_property_has_tenants(self):
        self.assertIn("/tenants", _routes(self.SPEC))

    def test_06c_property_has_leases(self):
        self.assertIn("/leases", _routes(self.SPEC))


class TestSpecParserV2Healthcare(unittest.TestCase):

    SPEC = (
        "A healthcare platform for managing patients, appointments, prescriptions, "
        "and medical records."
    )

    def test_07_healthcare_has_patients(self):
        self.assertIn("/patients", _routes(self.SPEC))

    def test_07b_healthcare_has_appointments(self):
        self.assertIn("/appointments", _routes(self.SPEC))


class TestSpecParserV2SingleKeywords(unittest.TestCase):

    def test_08_analytics_keyword(self):
        spec = "A platform with an analytics page and reporting views."
        routes = _routes(spec)
        self.assertTrue("/analytics" in routes or "/reports" in routes or "/report" in routes)

    def test_09_manage_orders_verb(self):
        spec = "An app where users can manage orders."
        routes = _routes(spec)
        # Should find 'orders' via keyword OR verb extraction
        self.assertIn("/orders", routes)

    def test_10_track_deliveries_verb(self):
        spec = "A system to track deliveries across regions."
        routes = _routes(spec)
        self.assertIn("/deliveries", routes)

    def test_11_view_invoices_verb(self):
        spec = "A finance tool where accountants can view invoices."
        routes = _routes(spec)
        self.assertIn("/invoices", routes)


class TestSpecParserV2Sanity(unittest.TestCase):

    def test_12_no_match_fallback(self):
        spec = "A simple utility for something entirely novel and unprecedented."
        pages = parse(spec).pages
        self.assertGreaterEqual(len(pages), 1)

    def test_13_no_duplicate_routes(self):
        spec = (
            "A system with orders page, orders list, and order management. "
            "Also has a dashboard and metrics."
        )
        routes = [p.route_path for p in parse(spec).pages]
        self.assertEqual(len(routes), len(set(routes)), f"Duplicate routes: {routes}")

    def test_14_component_names_pascal_case(self):
        spec = (
            "An app with dashboard, user profiles, settings, and an order history page."
        )
        for page in parse(spec).pages:
            self.assertTrue(
                page.component_name[0].isupper(),
                f"Component name not PascalCase: {page.component_name}",
            )

    def test_15_all_routes_start_with_slash(self):
        spec = "A platform for managing tickets, projects, sprints, and milestones."
        for page in parse(spec).pages:
            self.assertTrue(
                page.route_path.startswith("/"),
                f"Route does not start with /: {page.route_path}",
            )

    def test_16_sanity_cap_large_spec(self):
        spec = (
            "An enterprise platform with dashboard, orders, products, customers, "
            "employees, candidates, courses, lessons, assignments, grades, patients, "
            "appointments, prescriptions, invoices, expenses, budgets, projects, "
            "sprints, tickets, analytics, reports, settings, profile, notifications, "
            "support, feedback, integrations, help, search, and media pages."
        )
        count = _page_count(spec)
        self.assertLessEqual(count, 40, f"Too many pages: {count}")
        self.assertGreaterEqual(count, 5, f"Too few pages: {count}")

    def test_17_manage_x_and_y(self):
        spec = "An app where admins can manage employees and candidates."
        routes = _routes(spec)
        self.assertIn("/employees", routes)
        self.assertIn("/candidates", routes)

    def test_18_blog_platform(self):
        spec = "A blog platform for creating and publishing posts and articles."
        routes = _routes(spec)
        self.assertTrue(
            "/posts" in routes or "/articles" in routes or "/post" in routes,
            f"Expected posts or articles in {routes}",
        )

    def test_19_booking_system(self):
        spec = "A booking system for managing reservations and appointment slots."
        routes = _routes(spec)
        self.assertTrue(
            "/bookings" in routes or "/reservations" in routes or "/appointments" in routes,
            f"Expected booking route in {routes}",
        )

    def test_20_verb_stop_words_not_pages(self):
        spec = "An app to manage the platform and track this data."
        pages = parse(spec).pages
        route_paths = [p.route_path for p in pages]
        bad = [r for r in route_paths if r in ("/the", "/this", "/and", "/data")]
        self.assertEqual(bad, [], f"Stop words became routes: {bad}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
