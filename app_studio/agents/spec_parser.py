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
from typing import Optional


# ---------------------------------------------------------------------------
# AppSpec dataclass
# ---------------------------------------------------------------------------

@dataclass
class PageSpec:
    name: str                      # raw extracted name
    title: str                     # human-readable title
    component_name: str            # PascalCase for React component
    route_path: str                # /path
    description: str = ""


@dataclass
class AppSpec:
    name: str                      # app name
    name_slug: str                 # kebab-case slug
    description: str               # cleaned spec text
    pages: list[PageSpec] = field(default_factory=list)
    components: list[str] = field(default_factory=list)   # PascalCase component names
    integrations: list[str] = field(default_factory=list) # e.g. ["auth", "stripe"]
    theme: str = "minimal"         # dark | minimal | playful
    has_auth: bool = False
    has_stripe: bool = False
    has_supabase: bool = False
    spec_hash: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        d["pages"] = [asdict(p) for p in self.pages]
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
    "login": ("Login", "/login", "Authentication screen"),
    "auth": ("Login", "/login", "Authentication screen"),
    "sign": ("Login", "/login", "Authentication screen"),
    "signup": ("Sign Up", "/signup", "New user registration"),
    "register": ("Sign Up", "/signup", "New user registration"),
    "dashboard": ("Dashboard", "/dashboard", "Main overview and metrics"),
    "home": ("Home", "/", "Landing view"),
    "landing": ("Home", "/", "Landing view"),
    "settings": ("Settings", "/settings", "User preferences and configuration"),
    "profile": ("Profile", "/profile", "User profile management"),
    "task": ("Tasks", "/tasks", "Task management view"),
    "todo": ("Tasks", "/tasks", "Task list and management"),
    "list": ("List", "/list", "Item listing view"),
    "detail": ("Detail", "/detail/:id", "Item detail view"),
    "form": ("Form", "/form", "Data entry form"),
    "reports": ("Reports", "/reports", "Analytics and reports"),
    "analytics": ("Analytics", "/analytics", "Analytics overview"),
    "admin": ("Admin", "/admin", "Administration panel"),
    "calendar": ("Calendar", "/calendar", "Calendar and scheduling"),
    "inbox": ("Inbox", "/inbox", "Messages and notifications"),
    "onboarding": ("Onboarding", "/onboarding", "New user onboarding flow"),
}


def _pascal(name: str) -> str:
    """Convert name to PascalCase."""
    parts = re.split(r"[\s\-_/]+", name.strip())
    return "".join(p.title() for p in parts if p)


def _extract_pages(text: str) -> list[PageSpec]:
    """Extract page specs from text."""
    pages: list[PageSpec] = []
    seen_routes: set[str] = set()

    text_lower = text.lower()

    # 1. Check for known page keywords
    for kw, (title, route, desc) in _COMMON_PAGES.items():
        if kw in text_lower and route not in seen_routes:
            comp = _pascal(title) if not title[0].isdigit() else "Page" + _pascal(title)
            pages.append(PageSpec(
                name=kw,
                title=title,
                component_name=comp,
                route_path=route,
                description=desc,
            ))
            seen_routes.add(route)

    # 2. Regex-based extraction for anything missed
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
    components = _extract_components(text)
    integrations = _extract_integrations(text)
    theme = _extract_theme(text)
    spec_hash = hashlib.sha256(text.encode()).hexdigest()[:12]

    return AppSpec(
        name=name,
        name_slug=slug,
        description=text[:200],
        pages=pages,
        components=components,
        integrations=integrations,
        theme=theme,
        has_auth="auth" in integrations,
        has_stripe="stripe" in integrations,
        has_supabase="supabase" in integrations,
        spec_hash=spec_hash,
    )
