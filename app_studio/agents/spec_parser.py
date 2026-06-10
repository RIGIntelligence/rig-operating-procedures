"""spec_parser.py — parse a 1-paragraph app spec into a structured AppSpec.

Keyword + regex extraction. No LLM call. Deterministic.
Extracts: app name, pages, components, integrations, theme.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

import re
import hashlib
import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional

# Backend data model (05 §3) — RIG-owned frozen dataclasses, isolated in their own
# module to keep this file under the 800-line cap. Re-exported below for back-compat
# (callers import FieldSpec/ModelSpec/EndpointSpec/BackendSpec/FieldType/EndpointKind
# from spec_parser per 05 §11).
from .backend_spec import (
    FieldType,
    EndpointKind,
    FieldSpec,
    ModelSpec,
    SchemaSpec,
    EndpointSpec,
    AuthSpec,
    BackendSpec,
    backend_to_dict as _backend_to_dict,
)
from .integration_spec import (
    IntegrationKind,
    IntegrationSpec,
    integration_to_dict as _integration_to_dict,
    integration_from_legacy_name,
)
from .runtime_ai_spec import (
    RuntimeAISpec,
    runtime_ai_to_dict as _runtime_ai_to_dict,
)
from .ai_slot import (
    SlotContract,
    AISlotSpec,
    ai_slot_to_dict as _ai_slot_to_dict,
)
from .stack_manifest import (
    StackManifest,
    SpecMeta,
    stack_manifest_to_dict as _stack_manifest_to_dict,
    spec_meta_to_dict as _spec_meta_to_dict,
)


# ---------------------------------------------------------------------------
# D7 — Archetype × Owner (05 §2). str-Enums so they serialize as their value.
# ---------------------------------------------------------------------------

class Archetype(str, Enum):
    """D7 CANONICAL app-type archetypes. str-Enum ⇒ serializes as its value."""
    A1_BACKEND    = "a1_backend"      # API / service backend — the FastAPI spine. BUILD FIRST.
    A2_AI_PRODUCT = "a2_ai_product"   # AI-native product (chat / RAG / agent). Owns a Z3 runtime-AI layer.
    A3_AUTOMATION = "a3_automation"   # Automation webapp — workflow / integration / scheduler / dashboard.
    A4_SAAS       = "a4_saas"         # Full-stack web app / SaaS — auth + DB + billing + portal CRUD.


class Owner(str, Enum):
    """D7 ORTHOGONAL FLAG — NOT a separate archetype."""
    RIG_INTERNAL = "rig_internal"     # RIG builds the product for itself.
    CLIENT       = "client"           # RIG builds it for a company: white-label + multi-tenant.


# ---------------------------------------------------------------------------
# AppSpec dataclass
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PageSpec:
    name: str                      # raw extracted name
    title: str                     # human-readable title
    component_name: str            # PascalCase for React component
    route_path: str                # /path
    description: str = ""
    # NEW (05 §2) — links a page to the data it renders (A3/A4 list/detail/CRUD):
    backing_model: Optional[str] = None    # ModelSpec.name this page is a view of
    page_kind: str = "static"              # static | list | detail | form | dashboard


# Default values for the NEW PageSpec fields. Used by to_dict() to decide whether a
# page is "frontend-only shape" (omit the new keys) or "extended" (emit them) — the
# Phase-0 byte-shape floor: a default page serializes to exactly the legacy 5 keys.
_PAGE_DEFAULTS = {"backing_model": None, "page_kind": "static"}


def _page_to_dict(p: "PageSpec") -> dict:
    """Canonical page dict (05 §9). Legacy 5-key shape when at defaults; new keys
    (backing_model, page_kind) emitted ONLY when non-default so frontend-only pages
    stay byte-identical to the pre-P1 output (test_010 floor)."""
    d = {
        "name": p.name,
        "title": p.title,
        "component_name": p.component_name,
        "route_path": p.route_path,
        "description": p.description,
    }
    if p.backing_model != _PAGE_DEFAULTS["backing_model"]:
        d["backing_model"] = p.backing_model
    if p.page_kind != _PAGE_DEFAULTS["page_kind"]:
        d["page_kind"] = p.page_kind
    return d


@dataclass(frozen=True)
class AppSpec:
    # --- existing fields (unchanged ordering for back-compat) ----------------
    name: str                      # app name
    name_slug: str                 # kebab-case slug
    description: str               # cleaned spec text
    pages: list[PageSpec] = field(default_factory=list)
    components: list[str] = field(default_factory=list)   # PascalCase component names
    integrations: tuple[IntegrationSpec, ...] = ()        # UPGRADED from list[str] (05 §4)
    theme: str = "minimal"         # dark | minimal | playful
    has_auth: bool = False
    has_stripe: bool = False
    has_supabase: bool = False
    spec_hash: str = ""
    # --- NEW fields (all default-valued ⇒ additive; serialize ONLY when set) --
    archetype: Archetype = Archetype.A1_BACKEND   # D7: default to the build-first substrate
    owner: Owner = Owner.RIG_INTERNAL             # D7: orthogonal owner flag
    stack: Optional[StackManifest] = None         # 05 §5 — pinned version anchor
    has_backend: bool = False                     # derived: True iff backend is present
    backend: Optional[BackendSpec] = None         # None only for a pure static frontend
    runtime_ai: Optional[RuntimeAISpec] = None    # D4/Z3 — the product for A2; opt-in for A1/A3/A4
    ai_slots: tuple[AISlotSpec, ...] = ()         # Z2 compile-time holes (05 §5)
    meta: Optional[SpecMeta] = None               # 05 §5 — spec_hash / canonical_stamp / source
    cloud_target: str = "fly"                     # P6 — PER-CARD cloud deploy target (golden path default)
    schema_version: str = "2.0.0"                 # bumped from implicit 1.x

    def __post_init__(self):
        """Validate the D7/D4 structural invariants at construction (05 §2, §4a).

        Frozen dataclass: validation only (no mutation). A2_AI_PRODUCT MUST carry a
        runtime_ai layer; a non-None runtime_ai MUST be fail-closed. These are hard
        rejects — an "AI product" with no runtime-AI layer is a contradiction, and
        there is no fail-open path.
        """
        if self.archetype == Archetype.A2_AI_PRODUCT and self.runtime_ai is None:
            raise ValueError(
                "A2_AI_PRODUCT requires a runtime_ai layer (05 §4a): an AI product "
                "with no runtime-AI feature is a contradiction."
            )
        if self.runtime_ai is not None and not self.runtime_ai.fail_closed_fallback:
            raise ValueError(
                "RuntimeAISpec.fail_closed_fallback must be non-empty (05 §4a): "
                "there is no fail-open path."
            )

    @property
    def legacy_integration_names(self) -> list[str]:
        """The old ["auth","stripe",...] list (05 §11.6) so package.json.j2 and the
        existing checks render byte-identically before/after the typed upgrade."""
        return [i.kind.value for i in self.integrations]

    def to_dict(self) -> dict:
        """Canonical serialization (05 §9).

        CRITICAL (Phase-0 determinism floor): a frontend-only AppSpec — defaults
        for archetype/owner/backend/stack/runtime_ai/ai_slots/meta — serializes to
        the EXACT legacy 11-key shape so test_010's byte-identical replay proof keeps
        passing. New fields are emitted ONLY when present/non-default
        (missing-when-default, not null-when-default), so byte-shape is preserved for
        the frontend lane. `integrations` always serializes as the legacy STRING list
        (05 §11.6) so the wire shape and the JSON schema are unchanged.
        """
        # Legacy frontend-only shape — byte-identical to the pre-P1 output.
        d = {
            "name": self.name,
            "name_slug": self.name_slug,
            "description": self.description,
            "pages": [_page_to_dict(p) for p in self.pages],
            "components": list(self.components),
            "integrations": self.legacy_integration_names,   # legacy string list (05 §11.6)
            "theme": self.theme,
            "has_auth": self.has_auth,
            "has_stripe": self.has_stripe,
            "has_supabase": self.has_supabase,
            "spec_hash": self.spec_hash,
        }
        # NEW fields: present only when non-default, so frontend-only stays byte-stable.
        if self.archetype != Archetype.A1_BACKEND:
            d["archetype"] = self.archetype.value
        if self.owner != Owner.RIG_INTERNAL:
            d["owner"] = self.owner.value
        if self.stack is not None:
            d["stack"] = _stack_manifest_to_dict(self.stack)
        if self.has_backend:
            d["has_backend"] = self.has_backend
        if self.backend is not None:
            d["backend"] = _backend_to_dict(self.backend)
        if self.runtime_ai is not None:
            d["runtime_ai"] = _runtime_ai_to_dict(self.runtime_ai)
        if self.ai_slots:
            d["ai_slots"] = [_ai_slot_to_dict(s) for s in self.ai_slots]
        if self.meta is not None:
            d["meta"] = _spec_meta_to_dict(self.meta)
        if self.cloud_target != "fly":
            d["cloud_target"] = self.cloud_target
        if self.schema_version != "2.0.0":
            d["schema_version"] = self.schema_version
        return d


# ---------------------------------------------------------------------------
# Name extraction helpers
# ---------------------------------------------------------------------------

_APP_NAME_PATTERNS = [
    r'(?:app(?:lication)?\s+(?:called|named|titled)\s+["\']?)([A-Z][A-Za-z0-9\s\-]+)',
    r'["\']([A-Z][A-Za-z0-9\s\-]{2,40})["\']',
    r'(?:build|create|make)\s+(?:a|an)\s+([A-Z][A-Za-z0-9\s\-]{2,30})',
    r'^([A-Z][A-Za-z0-9\s\-]{2,30})\s+(?:app|application|platform|tool|dashboard|tracker)',
]

_GENERIC_NAMES = {"app", "application", "platform", "tool", "dashboard", "tracker", "web"}


_LEADING_ARTICLES = re.compile(r'^(?:a|an|the)\s+', re.IGNORECASE)
_ADJECTIVE_STRIP = re.compile(
    r'^(?:simple|minimal|minimalist|basic|small|tiny|beautiful|modern|playful|clean|'
    r'full|full-stack|powerful|fast|quick|lightweight|robust)\s+',
    re.IGNORECASE,
)


def _clean_name(name: str) -> str:
    """Remove leading articles/adjectives from a candidate name."""
    n = _LEADING_ARTICLES.sub("", name.strip())
    n = _ADJECTIVE_STRIP.sub("", n)
    n = re.sub(r'\s+(?:app|application)$', '', n, flags=re.IGNORECASE).strip()
    return n.title() if n else name.title()


def _extract_app_name(text: str) -> str:
    """Extract app name from spec text. Falls back to 'MyApp'."""
    for pattern in _APP_NAME_PATTERNS:
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            raw = m.group(1).strip()
            candidate = _clean_name(raw)
            if candidate.lower() not in _GENERIC_NAMES and len(candidate) >= 3:
                return candidate

    # Last resort: pick the first non-generic capitalized word group
    words = text.split()
    for w in words:
        clean = re.sub(r'[^\w]', '', w)
        if clean and clean[0].isupper() and clean.lower() not in _GENERIC_NAMES and len(clean) >= 3:
            return clean.title()
    return "MyApp"


def _slugify(name: str) -> str:
    """Convert name to kebab-case slug."""
    slug = re.sub(r"[^\w\s\-]", "", name.lower())
    slug = re.sub(r"[\s_]+", "-", slug).strip("-")
    return slug or "my-app"


# ---------------------------------------------------------------------------
# Page extraction
# ---------------------------------------------------------------------------

_PAGE_KEYWORDS = [
    "page", "screen", "view", "route", "section",
    "panel", "tab", "step", "stage",
]

_PAGE_INDICATOR_RE = re.compile(
    r'(?:' + "|".join(_PAGE_KEYWORDS) + r')\s+(?:for\s+)?([a-z][a-z0-9\s\-/]{2,40})',
    re.IGNORECASE,
)

_NAMED_PAGE_RE = re.compile(
    r'([a-z][a-z0-9\s\-]{2,30})\s+(?:' + "|".join(_PAGE_KEYWORDS) + r')',
    re.IGNORECASE,
)

_COMMON_PAGES = {
    # ── Auth / Identity ───────────────────────────────────────────────
    "login": ("Login", "/login", "Authentication screen"),
    "auth": ("Login", "/login", "Authentication screen"),
    "sign": ("Login", "/login", "Authentication screen"),
    "signup": ("Sign Up", "/signup", "New user registration"),
    "register": ("Sign Up", "/signup", "New user registration"),
    "forgot": ("Forgot Password", "/forgot-password", "Password recovery"),
    "reset password": ("Reset Password", "/reset-password", "Set a new password"),

    # ── Core navigation ───────────────────────────────────────────────
    "dashboard": ("Dashboard", "/dashboard", "Main overview and metrics"),
    "overview": ("Dashboard", "/dashboard", "Main overview and metrics"),
    "home": ("Home", "/", "Landing view"),
    "landing": ("Home", "/", "Landing view"),
    "settings": ("Settings", "/settings", "User preferences and configuration"),
    "preferences": ("Settings", "/settings", "User preferences"),
    "profile": ("Profile", "/profile", "User profile management"),
    "account": ("Account", "/account", "Account management"),
    "admin": ("Admin", "/admin", "Administration panel"),
    "onboarding": ("Onboarding", "/onboarding", "New user onboarding flow"),
    "calendar": ("Calendar", "/calendar", "Calendar and scheduling"),
    "inbox": ("Inbox", "/inbox", "Messages and notifications"),
    "notifications": ("Notifications", "/notifications", "Notification center"),
    "reports": ("Reports", "/reports", "Analytics and reports"),
    "analytics": ("Analytics", "/analytics", "Analytics overview"),
    "search": ("Search", "/search", "Search results"),
    "help": ("Help", "/help", "Help center"),

    # ── Generic patterns ──────────────────────────────────────────────
    "task": ("Tasks", "/tasks", "Task management view"),
    "tasks": ("Tasks", "/tasks", "Task management view"),
    "todo": ("Tasks", "/tasks", "Task list and management"),
    "todos": ("Tasks", "/tasks", "Task list and management"),
    "kanban": ("Board", "/board", "Kanban board"),
    "board": ("Board", "/board", "Task board"),

    # ── E-commerce / Retail ───────────────────────────────────────────
    "order": ("Orders", "/orders", "Order management"),
    "orders": ("Orders", "/orders", "Order management"),
    "product": ("Products", "/products", "Product catalog"),
    "products": ("Products", "/products", "Product catalog"),
    "catalog": ("Catalog", "/catalog", "Product catalog"),
    "inventory": ("Inventory", "/inventory", "Inventory management"),
    "cart": ("Cart", "/cart", "Shopping cart"),
    "carts": ("Cart", "/cart", "Shopping cart"),
    "checkout": ("Checkout", "/checkout", "Checkout flow"),
    "shipping": ("Shipping", "/shipping", "Shipping management"),
    "payment": ("Payments", "/payments", "Payment processing"),
    "invoice": ("Invoices", "/invoices", "Invoice management"),
    "invoices": ("Invoices", "/invoices", "Invoice management"),
    "refund": ("Refunds", "/refunds", "Refund management"),

    # ── CRM / Sales ───────────────────────────────────────────────────
    "customer": ("Customers", "/customers", "Customer management"),
    "customers": ("Customers", "/customers", "Customer management"),
    "contact": ("Contacts", "/contacts", "Contact management"),
    "contacts": ("Contacts", "/contacts", "Contact management"),
    "lead": ("Leads", "/leads", "Lead management"),
    "leads": ("Leads", "/leads", "Lead management"),
    "deal": ("Deals", "/deals", "Deal pipeline"),
    "deals": ("Deals", "/deals", "Deal pipeline"),
    "pipeline": ("Pipeline", "/pipeline", "Sales pipeline"),
    "opportunity": ("Opportunities", "/opportunities", "Opportunity tracking"),

    # ── HR / People ───────────────────────────────────────────────────
    "employee": ("Employees", "/employees", "Employee management"),
    "employees": ("Employees", "/employees", "Employee management"),
    "team": ("Team", "/team", "Team management"),
    "staff": ("Staff", "/staff", "Staff management"),
    "candidate": ("Candidates", "/candidates", "Candidate tracking"),
    "candidates": ("Candidates", "/candidates", "Candidate tracking"),
    "applicant": ("Applicants", "/applicants", "Applicant management"),
    "payroll": ("Payroll", "/payroll", "Payroll management"),
    "leave": ("Leave", "/leave", "Leave management"),
    "attendance": ("Attendance", "/attendance", "Attendance tracking"),

    # ── Content / Blog ────────────────────────────────────────────────
    "article": ("Articles", "/articles", "Article management"),
    "articles": ("Articles", "/articles", "Article management"),
    "post": ("Posts", "/posts", "Post management"),
    "posts": ("Posts", "/posts", "Post management"),
    "blog": ("Blog", "/blog", "Blog management"),
    "blogs": ("Blog", "/blog", "Blog management"),
    "content": ("Content", "/content", "Content management"),
    "media": ("Media", "/media", "Media library"),

    # ── Health / Medical ──────────────────────────────────────────────
    "patient": ("Patients", "/patients", "Patient management"),
    "patients": ("Patients", "/patients", "Patient management"),
    "appointment": ("Appointments", "/appointments", "Appointment scheduling"),
    "appointments": ("Appointments", "/appointments", "Appointment scheduling"),
    "prescription": ("Prescriptions", "/prescriptions", "Prescription management"),
    "prescriptions": ("Prescriptions", "/prescriptions", "Prescription management"),
    "medical record": ("Records", "/records", "Medical records"),
    "medical records": ("Records", "/records", "Medical records"),

    # ── Delivery / Logistics ──────────────────────────────────────────
    "driver": ("Drivers", "/drivers", "Driver management"),
    "drivers": ("Drivers", "/drivers", "Driver management"),
    "delivery": ("Deliveries", "/deliveries", "Delivery tracking"),
    "deliveries": ("Deliveries", "/deliveries", "Delivery tracking"),
    "shipment": ("Shipments", "/shipments", "Shipment tracking"),
    "shipments": ("Shipments", "/shipments", "Shipment tracking"),
    "route": ("Routes", "/routes", "Route management"),
    "routes": ("Routes", "/routes", "Route management"),
    "dispatch": ("Dispatch", "/dispatch", "Dispatch management"),

    # ── Food / Restaurant ─────────────────────────────────────────────
    "menu": ("Menu", "/menu", "Menu management"),
    "menus": ("Menu", "/menu", "Menu management"),
    "restaurant": ("Restaurants", "/restaurants", "Restaurant management"),
    "reservation": ("Reservations", "/reservations", "Reservation management"),
    "reservations": ("Reservations", "/reservations", "Reservation management"),
    "table": ("Tables", "/tables", "Table management"),

    # ── Finance / Accounting ──────────────────────────────────────────
    "transaction": ("Transactions", "/transactions", "Transaction history"),
    "transactions": ("Transactions", "/transactions", "Transaction history"),
    "expense": ("Expenses", "/expenses", "Expense tracking"),
    "expenses": ("Expenses", "/expenses", "Expense tracking"),
    "budget": ("Budget", "/budget", "Budget management"),
    "revenue": ("Revenue", "/revenue", "Revenue analytics"),
    "subscription": ("Subscriptions", "/subscriptions", "Subscription management"),

    # ── Education / LMS ───────────────────────────────────────────────
    "course": ("Courses", "/courses", "Course management"),
    "courses": ("Courses", "/courses", "Course management"),
    "student": ("Students", "/students", "Student management"),
    "students": ("Students", "/students", "Student management"),
    "lesson": ("Lessons", "/lessons", "Lesson management"),
    "assignment": ("Assignments", "/assignments", "Assignment tracking"),
    "grade": ("Grades", "/grades", "Grade management"),
    "grades": ("Grades", "/grades", "Grade management"),
    "enrollment": ("Enrollment", "/enrollment", "Enrollment management"),
    "enrollments": ("Enrollment", "/enrollment", "Enrollment management"),

    # ── Project / Workspace ───────────────────────────────────────────
    "project": ("Projects", "/projects", "Project management"),
    "projects": ("Projects", "/projects", "Project management"),
    "sprint": ("Sprints", "/sprints", "Sprint planning"),
    "ticket": ("Tickets", "/tickets", "Ticket management"),
    "tickets": ("Tickets", "/tickets", "Ticket management"),
    "issue": ("Issues", "/issues", "Issue tracking"),
    "issues": ("Issues", "/issues", "Issue tracking"),
    "milestone": ("Milestones", "/milestones", "Milestone tracking"),
    "workspace": ("Workspace", "/workspace", "Workspace management"),

    # ── Real Estate / Property ────────────────────────────────────────
    "property": ("Properties", "/properties", "Property listings"),
    "properties": ("Properties", "/properties", "Property listings"),
    "tenant": ("Tenants", "/tenants", "Tenant management"),
    "tenants": ("Tenants", "/tenants", "Tenant management"),
    "lease": ("Leases", "/leases", "Lease management"),
    "leases": ("Leases", "/leases", "Lease management"),
    "listing": ("Listings", "/listings", "Listing management"),

    # ── Social / Community ────────────────────────────────────────────
    "member": ("Members", "/members", "Member management"),
    "members": ("Members", "/members", "Member management"),
    "community": ("Community", "/community", "Community hub"),
    "forum": ("Forum", "/forum", "Forum and discussions"),
    "message": ("Messages", "/messages", "Message center"),
    "chat": ("Chat", "/chat", "Chat interface"),
    "feed": ("Feed", "/feed", "Activity feed"),
    "follower": ("Followers", "/followers", "Follower management"),

    # ── Support / Service ─────────────────────────────────────────────
    "support": ("Support", "/support", "Customer support"),
    "request": ("Requests", "/requests", "Request management"),
    "requests": ("Requests", "/requests", "Request management"),
    "feedback": ("Feedback", "/feedback", "Feedback collection"),
    "survey": ("Surveys", "/surveys", "Survey management"),

    # ── Events / Booking ─────────────────────────────────────────────
    "event": ("Events", "/events", "Event management"),
    "events": ("Events", "/events", "Event management"),
    "booking": ("Bookings", "/bookings", "Booking management"),
    "bookings": ("Bookings", "/bookings", "Booking management"),
    "slot": ("Availability", "/availability", "Slot management"),
    "slots": ("Availability", "/availability", "Slot management"),
    "venue": ("Venues", "/venues", "Venue management"),
    "venues": ("Venues", "/venues", "Venue management"),

    # ── Gaming / Crypto ──────────────────────────────────────────────
    "player": ("Players", "/players", "Player management"),
    "players": ("Players", "/players", "Player management"),
    "leaderboard": ("Leaderboard", "/leaderboard", "Rankings and scores"),
    "achievement": ("Achievements", "/achievements", "Achievement system"),
    "achievements": ("Achievements", "/achievements", "Achievement system"),
    "wallet": ("Wallet", "/wallet", "Wallet management"),
    "asset": ("Assets", "/assets", "Asset management"),
    "assets": ("Assets", "/assets", "Asset management"),
    "nft": ("NFTs", "/nfts", "NFT collection"),
    "nfts": ("NFTs", "/nfts", "NFT collection"),

    # ── Fitness / Social ─────────────────────────────────────────────
    "workout": ("Workouts", "/workouts", "Workout tracking"),
    "workouts": ("Workouts", "/workouts", "Workout tracking"),
    "followers": ("Followers", "/followers", "Follower management"),
    "following": ("Following", "/following", "Following management"),
    "alert": ("Alerts", "/alerts", "Alert management"),
    "alerts": ("Alerts", "/alerts", "Alert management"),
    "notification": ("Notifications", "/notifications", "Notification center"),
    "notifications": ("Notifications", "/notifications", "Notification center"),

    # ── Nonprofit / Volunteer ────────────────────────────────────────
    "volunteer": ("Volunteers", "/volunteers", "Volunteer management"),
    "volunteers": ("Volunteers", "/volunteers", "Volunteer management"),
    "donation": ("Donations", "/donations", "Donation management"),
    "donations": ("Donations", "/donations", "Donation management"),

    # ── Marketing ────────────────────────────────────────────────────
    "campaign": ("Campaigns", "/campaigns", "Campaign management"),
    "campaigns": ("Campaigns", "/campaigns", "Campaign management"),
    "email": ("Email", "/email", "Email management"),
    "audience": ("Audience", "/audience", "Audience segmentation"),
    "report": ("Reports", "/reports", "Marketing reports"),
    "reports": ("Reports", "/reports", "Reports and analytics"),
    "integration": ("Integrations", "/integrations", "Third-party integrations"),
    "integrations": ("Integrations", "/integrations", "Third-party integrations"),

    # ── Messaging ────────────────────────────────────────────────────
    "messages": ("Messages", "/messages", "Message center"),
    "messaging": ("Messages", "/messages", "Messaging system"),
    "inbox": ("Inbox", "/inbox", "Message inbox"),
}


def _pascal(name: str) -> str:
    """Convert name to PascalCase."""
    parts = re.split(r"[\s\-_/]+", name.strip())
    return "".join(p.title() for p in parts if p)


_MANAGE_VERB_RE = re.compile(
    # Word-boundary anchors prevent matching inside longer words (e.g. "re-view" in "review")
    r'\b(?:manage|track|monitor|handle|browse|list|create|edit|add|share|upload|submit)\b\s+'
    r'(?:and\s+\w+\s+)?([a-z][a-z0-9\s\-]{2,30}?)(?:\s+(?:and|,|\.)|$)',
    re.IGNORECASE,
)


def _extract_pages(text: str) -> list[PageSpec]:
    """Extract page specs from text."""
    pages: list[PageSpec] = []
    seen_routes: set[str] = set()

    text_lower = text.lower()

    # Sort COMMON_PAGES keys by length descending so multi-word keys match first
    # (e.g. "medical record" before "record")
    sorted_kws = sorted(_COMMON_PAGES.keys(), key=len, reverse=True)

    # Short keywords (<= 5 chars) that commonly appear as substrings in unrelated words
    # get word-boundary matching; all others use fast substring matching.
    _BOUNDARY_KWS = frozenset(kw for kw in _COMMON_PAGES if len(kw) <= 5)
    _kw_patterns: dict[str, re.Pattern[str]] = {
        kw: re.compile(r'\b' + re.escape(kw) + r'\b', re.IGNORECASE)
        for kw in _BOUNDARY_KWS
    }

    # 1. Check for known page keywords (longest match first)
    for kw in sorted_kws:
        title, route, desc = _COMMON_PAGES[kw]
        if kw in _BOUNDARY_KWS:
            matched = bool(_kw_patterns[kw].search(text_lower))
        else:
            matched = kw in text_lower
        if matched and route not in seen_routes:
            comp = _pascal(title) if not title[0].isdigit() else "Page" + _pascal(title)
            pages.append(PageSpec(
                name=kw,
                title=title,
                component_name=comp,
                route_path=route,
                description=desc,
            ))
            seen_routes.add(route)

    # 2. "manage/track/view/list X" pattern — catches domain nouns not in COMMON_PAGES
    for m in _MANAGE_VERB_RE.finditer(text):
        raw = m.group(1).strip().lower()
        raw_clean = re.sub(r'\s+', ' ', raw).strip(",. ")
        if len(raw_clean) < 3:
            continue
        # Skip stop words and already-matched keywords
        stop = {"the", "and", "for", "this", "that", "their", "from", "with",
                "where", "when", "how", "what", "all", "any", "each", "them",
                "can", "will", "new", "old", "its", "app", "data", "user", "users"}
        if raw_clean in stop:
            continue
        # Check if this phrase maps to a known keyword
        matched_known = False
        for kw in sorted_kws:
            if raw_clean in kw or kw in raw_clean:
                matched_known = True
                break
        if matched_known:
            continue
        route = "/" + _slugify(raw_clean)
        if route not in seen_routes and len(route) > 2:
            title = raw_clean.title()
            pages.append(PageSpec(
                name=raw_clean,
                title=title,
                component_name=_pascal(title),
                route_path=route,
                description=f"{title} management",
            ))
            seen_routes.add(route)

    # 3. Regex-based extraction for anything missed (explicit page/screen/view keywords)
    for m in _PAGE_INDICATOR_RE.finditer(text):
        raw = m.group(1).strip().lower()
        raw_clean = re.sub(r'\s+', ' ', raw).strip(",. ")
        if len(raw_clean) < 3 or raw_clean in seen_routes:
            continue
        if any(raw_clean in kw or kw in raw_clean for kw in _COMMON_PAGES):
            continue
        title = raw_clean.title()
        route = "/" + _slugify(raw_clean)
        if route not in seen_routes:
            pages.append(PageSpec(
                name=raw_clean,
                title=title,
                component_name=_pascal(title),
                route_path=route,
                description=f"{title} view",
            ))
            seen_routes.add(route)

    # Ensure there is always at least one page
    if not pages:
        pages.append(PageSpec(
            name="home",
            title="Home",
            component_name="Home",
            route_path="/",
            description="Main view",
        ))

    # Sort: login first if present, then dashboard, then rest
    order = {"/login": 0, "/signup": 1, "/": 2, "/dashboard": 3}
    pages.sort(key=lambda p: order.get(p.route_path, 99))
    return pages


# ---------------------------------------------------------------------------
# Component extraction
# ---------------------------------------------------------------------------

_COMPONENT_MAP = {
    "card": "Card",
    "cards": "Card",
    "form": "Form",
    "table": "Table",
    "modal": "Modal",
    "dialog": "Modal",
    "popup": "Modal",
    "list": "Table",
    "grid": "Card",
    "sidebar": "Card",
    "panel": "Card",
    "chart": "Card",
    "graph": "Card",
    "widget": "Card",
    "input": "Form",
    "button": "Form",
}


def _extract_components(text: str) -> list[str]:
    """Extract component type names from spec. Returns unique PascalCase list."""
    text_lower = text.lower()
    found: list[str] = []
    seen: set[str] = set()
    for kw, comp_type in _COMPONENT_MAP.items():
        if kw in text_lower and comp_type not in seen:
            found.append(comp_type)
            seen.add(comp_type)
    return found if found else ["Card"]


# ---------------------------------------------------------------------------
# Integration extraction
# ---------------------------------------------------------------------------

_INTEGRATION_KEYWORDS = {
    "auth": ["auth", "login", "sign in", "sign up", "register", "authentication", "jwt", "session"],
    "stripe": ["stripe", "payment", "billing", "subscription", "checkout", "pricing"],
    "supabase": ["supabase", "postgres", "database", "db", "realtime"],
    "openai": ["openai", "gpt", "ai", "llm", "chatgpt"],
    "sendgrid": ["sendgrid", "email", "smtp", "send email"],
    "twilio": ["twilio", "sms", "text message", "phone"],
}


def _extract_integrations(text: str) -> list[str]:
    """Extract integration names from spec."""
    text_lower = text.lower()
    found: list[str] = []
    for integration, keywords in _INTEGRATION_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            found.append(integration)
    return found


# ---------------------------------------------------------------------------
# Theme extraction
# ---------------------------------------------------------------------------

def _extract_theme(text: str) -> str:
    """Extract theme from spec. Returns 'dark' | 'playful' | 'minimal'."""
    text_lower = text.lower()
    if any(w in text_lower for w in ["dark", "dark theme", "dark mode", "night", "black"]):
        return "dark"
    if any(w in text_lower for w in ["playful", "colorful", "fun", "bright", "vibrant", "bold"]):
        return "playful"
    return "minimal"


# ---------------------------------------------------------------------------
# Domain detection + page completion
# ---------------------------------------------------------------------------

# Domain signals: keyword sets that strongly indicate an app domain
_DOMAIN_SIGNALS: dict[str, frozenset[str]] = {
    "healthcare": frozenset(["patient", "doctor", "clinic", "hospital", "medical", "prescription",
                             "ehr", "emr", "appointment", "healthcare"]),
    "food_delivery": frozenset(["food delivery", "restaurant", "meal", "menu", "chef", "courier",
                                "food app", "delivery app", "order food"]),
    "fleet": frozenset(["fleet", "vehicle", "truck", "driver", "dispatch", "gps tracking",
                        "transportation", "logistics", "route management"]),
    "lms": frozenset(["lms", "e-learning", "elearning", "online learning", "learning management",
                      "course platform", "student portal", "lesson", "curriculum"]),
    "hiring": frozenset(["applicant tracking", "ats", "recruitment", "hiring platform",
                         "job board", "candidate management", "hr recruitment"]),
    "property": frozenset(["property management", "real estate", "tenant", "landlord",
                           "rental", "lease", "property portal"]),
    "gym": frozenset(["gym", "fitness center", "membership management", "personal trainer",
                      "workout tracking", "gym management"]),
    "crm": frozenset(["crm", "customer relationship", "sales pipeline", "lead management",
                      "sales platform", "prospect management"]),
}

# Domain → guaranteed page set (added when detected AND not already extracted)
_DOMAIN_PAGES: dict[str, list[tuple[str, str, str]]] = {
    # (name, title, description)
    "healthcare": [
        ("appointments", "Appointments", "Schedule and manage patient appointments"),
        ("patients", "Patients", "Patient registry and records"),
        ("dashboard", "Dashboard", "Healthcare overview and key metrics"),
    ],
    "food_delivery": [
        ("orders", "Orders", "Incoming and active orders"),
        ("menu", "Menu", "Restaurant menu management"),
        ("drivers", "Drivers", "Driver assignment and tracking"),
        ("dashboard", "Dashboard", "Live order overview and metrics"),
    ],
    "fleet": [
        ("vehicles", "Vehicles", "Fleet vehicle registry"),
        ("drivers", "Drivers", "Driver assignments and schedules"),
        ("routes", "Routes", "Route planning and tracking"),
        ("dashboard", "Dashboard", "Fleet status and dispatch overview"),
    ],
    "lms": [
        ("courses", "Courses", "Course catalog and management"),
        ("students", "Students", "Student roster and progress"),
        ("assignments", "Assignments", "Assignment management and grading"),
        ("dashboard", "Dashboard", "Learning progress overview"),
    ],
    "hiring": [
        ("candidates", "Candidates", "Applicant tracking and status"),
        ("jobs", "Jobs", "Open positions and job postings"),
        ("dashboard", "Dashboard", "Hiring pipeline overview"),
    ],
    "property": [
        ("properties", "Properties", "Property listings and management"),
        ("tenants", "Tenants", "Tenant information and leases"),
        ("leases", "Leases", "Lease agreements and renewals"),
        ("dashboard", "Dashboard", "Property portfolio overview"),
    ],
    "gym": [
        ("members", "Members", "Gym membership management"),
        ("classes", "Classes", "Group fitness classes and schedules"),
        ("dashboard", "Dashboard", "Membership and revenue overview"),
    ],
    "crm": [
        ("contacts", "Contacts", "Contact and lead management"),
        ("deals", "Deals", "Sales pipeline and deal tracking"),
        ("dashboard", "Dashboard", "Sales pipeline and revenue overview"),
    ],
}


def _detect_domain(text: str) -> Optional[str]:
    """Detect the app's primary domain from spec text. Returns None for generic/unknown apps."""
    text_lower = text.lower()
    scores: dict[str, int] = {}
    for domain, signals in _DOMAIN_SIGNALS.items():
        score = sum(1 for kw in signals if kw in text_lower)
        if score > 0:
            scores[domain] = score
    if not scores:
        return None
    return max(scores, key=lambda d: scores[d])


def _make_page_spec(name: str, title: str, description: str) -> "PageSpec":
    """Create a PageSpec from raw (name, title, description) — same logic as _extract_pages."""
    component_name = "".join(w.title() for w in re.split(r"[\s\-_]+", name) if w)
    route_path = "/" + re.sub(r"\s+", "-", name.lower().strip()).strip("/")
    return PageSpec(
        name=name,
        title=title,
        component_name=component_name,
        route_path=route_path,
        description=description,
    )


def _norm_name(name: str) -> str:
    """Normalize a page name for dedup comparison: lowercase + strip trailing 's'."""
    return name.lower().rstrip("s")


def _complete_domain_pages(
    pages: list["PageSpec"],
    domain: str,
) -> list["PageSpec"]:
    """Add domain-standard pages that are missing from the extracted page set.

    Preserves all already-extracted pages. Only adds pages whose route_path
    doesn't already exist in the set. Uses stem-normalized names so "patient"
    blocks "patients" and vice versa. Dashboard is only added when no other
    dashboard-like page already exists.
    """
    if domain not in _DOMAIN_PAGES:
        return pages

    existing_routes = {p.route_path for p in pages}
    existing_stems = {_norm_name(p.name) for p in pages}

    result = list(pages)
    for name, title, description in _DOMAIN_PAGES[domain]:
        route = "/" + re.sub(r"\s+", "-", name.lower().strip())
        # Skip if this page (or its singular/plural variant) is already present
        if route in existing_routes or _norm_name(name) in existing_stems:
            continue
        # Dashboard: only add if no dashboard-like page exists
        if name == "dashboard":
            if any(kw in n for n in existing_stems for kw in ("dashboard", "home", "overview")):
                continue
        result.append(_make_page_spec(name, title, description))
    return result


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse(spec_text: str, override_name: Optional[str] = None) -> AppSpec:
    """
    Parse a 1-paragraph app spec into a structured AppSpec.

    Parameters
    ----------
    spec_text     : Free-form natural language spec.
    override_name : Optional explicit app name override.

    Returns
    -------
    AppSpec with extracted name, pages, components, integrations, theme.
    """
    if not isinstance(spec_text, str) or not spec_text.strip():
        raise ValueError("spec_text must be a non-empty string")

    text = spec_text.strip()
    name = override_name or _extract_app_name(text)
    slug = _slugify(name)
    pages = _extract_pages(text)

    # Domain inference: detect app domain and add any missing standard pages.
    detected_domain = _detect_domain(text)
    if detected_domain:
        pages = _complete_domain_pages(pages, detected_domain)

    components = _extract_components(text)
    integration_names = _extract_integrations(text)   # legacy bare-string detection
    theme = _extract_theme(text)
    spec_hash = hashlib.sha256(text.encode()).hexdigest()[:12]

    # 05 §4 / §11.6 — upgrade detected names to typed IntegrationSpec at the boundary.
    integrations = tuple(
        integration_from_legacy_name(n) for n in integration_names
    )

    return AppSpec(
        name=name,
        name_slug=slug,
        description=text[:200],
        pages=pages,
        components=components,
        integrations=integrations,
        theme=theme,
        has_auth="auth" in integration_names,
        has_stripe="stripe" in integration_names,
        has_supabase="supabase" in integration_names,
        spec_hash=spec_hash,
    )


# ---------------------------------------------------------------------------
# v1 → v2 adapter (05 §11.3) — load any persisted v1 spec JSON.
# Missing fields → defaults; absent archetype → A1_BACKEND, absent owner → RIG_INTERNAL.
# The v1 wire shape (integrations as a string list) round-trips: strings → typed.
# ---------------------------------------------------------------------------

def from_v1_dict(data: dict) -> "AppSpec":
    """Load a persisted v1 (or v2) AppSpec dict, filling new fields with defaults.

    v1 stored `integrations` as a bare string list; this adapter re-types them.
    Absent archetype/owner default to the D7 build-first substrate / RIG-internal.
    """
    if not isinstance(data, dict):
        raise ValueError("from_v1_dict requires a dict")

    pages = tuple(
        PageSpec(
            name=p["name"],
            title=p["title"],
            component_name=p["component_name"],
            route_path=p["route_path"],
            description=p.get("description", ""),
            backing_model=p.get("backing_model"),
            page_kind=p.get("page_kind", "static"),
        )
        for p in data.get("pages", [])
    )
    integrations = tuple(
        integration_from_legacy_name(n) for n in data.get("integrations", [])
    )
    archetype = Archetype(data["archetype"]) if data.get("archetype") else Archetype.A1_BACKEND
    owner = Owner(data["owner"]) if data.get("owner") else Owner.RIG_INTERNAL

    return AppSpec(
        name=data["name"],
        name_slug=data["name_slug"],
        description=data["description"],
        pages=list(pages),
        components=list(data.get("components", [])),
        integrations=integrations,
        theme=data.get("theme", "minimal"),
        has_auth=data.get("has_auth", False),
        has_stripe=data.get("has_stripe", False),
        has_supabase=data.get("has_supabase", False),
        spec_hash=data.get("spec_hash", ""),
        archetype=archetype,
        owner=owner,
        cloud_target=data.get("cloud_target", "fly"),
    )


__all__ = [
    # public API
    "parse",
    "from_v1_dict",
    # root + page
    "AppSpec",
    "PageSpec",
    # D7 enums
    "Archetype",
    "Owner",
    # backend data model (re-exported from backend_spec)
    "FieldType",
    "EndpointKind",
    "FieldSpec",
    "ModelSpec",
    "SchemaSpec",
    "EndpointSpec",
    "AuthSpec",
    "BackendSpec",
    # integrations
    "IntegrationKind",
    "IntegrationSpec",
    # runtime-AI (Z3) + compile-time AI (Z2)
    "RuntimeAISpec",
    "SlotContract",
    "AISlotSpec",
    # determinism anchors
    "StackManifest",
    "SpecMeta",
]
