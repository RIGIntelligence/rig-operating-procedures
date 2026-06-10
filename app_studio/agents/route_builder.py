"""route_builder.py — generate src/App.tsx + per-route page files from AppSpec.

Renders React Router v6 routes for all pages extracted from the spec.
Each route gets a real stub page component under src/pages/.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from pathlib import Path

try:
    from ..rag import retrieve_domain_hints as _retrieve_domain_hints
    _HAS_RAG = True
except Exception:  # pragma: no cover
    _HAS_RAG = False

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    HAS_JINJA = True
except ImportError:
    HAS_JINJA = False

from .spec_parser import AppSpec, PageSpec
# The component emitter writes domain-prefixed files (e.g. "TodoCard.tsx"), not generic
# "Card.tsx". Pages must import the SAME resolved names or tsc fails with TS2307.
from .component_emitter import _name_for_type, _COMP_TYPES

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def _get_env() -> "Environment":
    if not HAS_JINJA:
        raise ImportError("jinja2 is required for route_builder")
    return Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# App.tsx builder
# ---------------------------------------------------------------------------

def _build_app_tsx(spec: AppSpec) -> str:
    env = _get_env()
    # Build page context list
    pages_ctx = []
    for p in spec.pages:
        pages_ctx.append({
            "component_name": p.component_name,
            "route_path": p.route_path,
        })

    # Default route: dashboard if present, else first page
    default_route = "/dashboard"
    routes = [p.route_path for p in spec.pages]
    if "/dashboard" not in routes:
        default_route = routes[0] if routes else "/"

    # Remove auth from default
    if default_route in ("/login", "/signup"):
        non_auth = [r for r in routes if r not in ("/login", "/signup")]
        default_route = non_auth[0] if non_auth else routes[0]

    # A standalone AuthPage.tsx is written ONLY when auth is on AND there is no
    # /login|/signup page to double as it. App.tsx must import/route AuthPage on the
    # SAME condition, else it imports a file that was never written.
    has_standalone_auth = (
        spec.has_auth and "/login" not in routes and "/signup" not in routes
    )

    tpl = env.get_template("app.tsx.j2")
    return tpl.render(
        pages=pages_ctx,
        has_auth=spec.has_auth,
        has_standalone_auth=has_standalone_auth,
        default_route=default_route,
    )


# ---------------------------------------------------------------------------
# Per-route page builder
# ---------------------------------------------------------------------------

def _page_components_for(page: PageSpec, spec: AppSpec) -> list[str]:
    """Return which components this page uses."""
    used: list[str] = []
    name_lower = page.name.lower()
    comp_names = [c for c in spec.components]

    if "dashboard" in name_lower or "home" in name_lower:
        # Dashboard uses Card + Table
        if "Card" in comp_names:
            used.append("Card")
        if "Table" in comp_names:
            used.append("Table")
    elif "task" in name_lower or "list" in name_lower:
        if "Table" in comp_names:
            used.append("Table")
        if "Modal" in comp_names:
            used.append("Modal")
    elif "login" in name_lower or "auth" in name_lower or "sign" in name_lower:
        if "Form" in comp_names:
            used.append("Form")
        elif "Card" in comp_names:
            used.append("Card")
    elif "form" in name_lower or "create" in name_lower or "add" in name_lower:
        if "Form" in comp_names:
            used.append("Form")
    else:
        if "Card" in comp_names:
            used.append("Card")
    return used or (["Card"] if "Card" in comp_names else [])


_ARCHETYPE_TEMPLATES: dict[str, str] = {
    "dashboard": "route.dashboard.tsx.j2",
    "datatable": "route.datatable.tsx.j2",
    "settings": "route.settings.tsx.j2",
    "kanban": "route.kanban.tsx.j2",
    "auth": "route.auth.tsx.j2",
}


def _detect_archetype(page: PageSpec) -> str:
    """Classify a page into a layout archetype for template selection."""
    name = page.name.lower()
    title = page.title.lower()
    desc = (page.description or "").lower()
    combined = f"{name} {title} {desc}"

    # Auth detection (highest-specificity first — "login", "signup" must not bleed)
    if any(kw in combined for kw in ("login", "signin", "sign in", "signup",
                                     "sign up", "register", "auth",
                                     "forgot password", "reset password")):
        return "auth"

    # Settings / preferences detection
    if any(kw in combined for kw in ("settings", "preferences", "configuration",
                                     "account settings", "profile settings",
                                     "billing settings")):
        return "settings"

    # Dashboard detection BEFORE kanban — "dash*board*" contains "board" as a substring
    # so kanban must not be checked first.
    if any(kw in combined for kw in ("dashboard", "overview", "analytics",
                                     "metrics", "monitor", "reporting")):
        return "dashboard"

    # Kanban / board detection (checked after dashboard to avoid the "dashboard" substring match)
    if any(kw in combined for kw in ("kanban", "board", "swimlane", "swim lane", "drag")):
        return "kanban"

    # Data table / list detection — explicit table keywords
    _DATATABLE_KWS = {
        "users", "orders", "transactions", "records", "inventory",
        "data table", "spreadsheet",
        # Domain resource plurals — each is a typical list/table page
        "appointments", "patients", "prescriptions", "employees", "candidates",
        "courses", "lessons", "assignments", "grades", "students", "enrollments",
        "products", "invoices", "expenses", "tickets", "issues", "projects",
        "sprints", "milestones", "properties", "tenants", "leases", "requests",
        "volunteers", "donations", "campaigns", "reports", "integrations",
        "shipments", "deliveries", "routes", "drivers", "vehicles",
        "members", "events", "bookings", "reservations", "venues",
        "articles", "posts", "blogs", "feeds", "notifications",
        "payments", "subscriptions", "plans", "leads", "deals",
    }
    if any(kw in combined for kw in _DATATABLE_KWS):
        return "datatable"

    # Data table — page names that are pluralised resource lists
    name_words = set(name.replace("-", " ").split())
    if name_words & {"list", "table", "index", "all", "browse", "directory"}:
        return "datatable"

    # Heuristic: a page whose name is a bare plural noun (ends in 's', no spaces,
    # not a verb/adjective) is almost certainly a resource list → datatable.
    # Exclusions: auth/settings/kanban pages are already caught above.
    bare_name = name.replace("-", "").replace("_", "").replace(" ", "")
    if (bare_name.endswith("s")
            and len(bare_name) >= 5
            and not any(x in bare_name for x in ("setting", "analytics", "metrics",
                                                  "status", "address", "process"))):
        return "datatable"

    return "generic"


def _build_page_tsx(page: PageSpec, spec: AppSpec) -> str:
    env = _get_env()
    page_comps = _page_components_for(page, spec)            # generic types (Card/Form/Table/Modal)
    has_form = "Form" in page_comps or "Modal" in page_comps
    # modal state (modalOpen/useState + "Add New" button) belongs to a MODAL, not a Form —
    # tying it to has_form left modalOpen unused (TS6133) on form-only pages.
    has_modal = "Modal" in page_comps
    # map generic types → the ACTUAL emitted file/component names (e.g. Card → TodoCard),
    # so the page's imports resolve to files component_emitter actually wrote.
    emitted = [_name_for_type(_COMP_TYPES.get(t, "Card"), spec) for t in page_comps]

    archetype = _detect_archetype(page)
    template_name = _ARCHETYPE_TEMPLATES.get(archetype, "route.tsx.j2")
    # Fall back to generic template if archetype template is not found on disk
    try:
        tpl = env.get_template(template_name)
    except Exception:
        tpl = env.get_template("route.tsx.j2")

    # RAG: retrieve domain hints to ground archetype templates in the app's domain.
    # Fetch for ALL archetypes including generic — the generic template uses hints
    # for table_columns, form_fields, table_entity, empty_message etc. when present.
    rag_hints: dict = {}
    if _HAS_RAG:
        query = f"{spec.name} {spec.description or ''} {page.title} {page.description or ''}"
        # For generic pages query without archetype filter so we still get the best domain match
        _arch_filter = archetype if archetype != "generic" else None
        rag_hints = _retrieve_domain_hints(query, archetype=_arch_filter)

    return tpl.render(
        page_name=page.component_name,
        page_title=page.title,
        page_description=page.description,
        page_components=emitted,
        has_form_component=has_form,
        has_modal=has_modal,
        has_table_comp=any(c.endswith("Table") for c in emitted),
        has_form_comp=any(c.endswith("Form") for c in emitted),
        app_name=spec.name,
        rag=rag_hints,
    )


# ---------------------------------------------------------------------------
# Auth page fallback (rendered inline, not from template)
# ---------------------------------------------------------------------------

def _auth_page_tsx(spec: AppSpec, component_name: str = "Auth") -> str:
    return f"""\
import React, {{ useState }} from 'react'

export function {component_name}Page() {{
  const [mode, setMode] = useState<'login' | 'signup'>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {{
    e.preventDefault()
    setLoading(true)
    // TODO: implement auth logic
    setTimeout(() => setLoading(false), 1000)
  }}

  return (
    <div className="flex min-h-screen items-center justify-center bg-background px-4">
      <div className="w-full max-w-sm space-y-6">
        <div className="text-center">
          <h1 className="text-xl font-semibold text-foreground">{spec.name}</h1>
          <p className="mt-1 text-sm text-muted">
            {{mode === 'login' ? 'Sign in to your account' : 'Create a new account'}}
          </p>
        </div>
        <form onSubmit={{handleSubmit}} className="space-y-4">
          <div>
            <label className="block text-xs font-medium text-foreground mb-1">Email</label>
            <input
              type="email"
              value={{email}}
              onChange={{e => setEmail(e.target.value)}}
              required
              className="w-full rounded border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-foreground mb-1">Password</label>
            <input
              type="password"
              value={{password}}
              onChange={{e => setPassword(e.target.value)}}
              required
              className="w-full rounded border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
            />
          </div>
          <button
            type="submit"
            disabled={{loading}}
            className="w-full rounded bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-hover disabled:opacity-50 transition-colors"
          >
            {{loading ? 'Loading...' : mode === 'login' ? 'Sign In' : 'Sign Up'}}
          </button>
        </form>
        <p className="text-center text-xs text-muted">
          {{mode === 'login' ? "Don't have an account? " : 'Already have an account? '}}
          <button
            onClick={{() => setMode(m => m === 'login' ? 'signup' : 'login')}}
            className="text-primary hover:underline"
          >
            {{mode === 'login' ? 'Sign up' : 'Sign in'}}
          </button>
        </p>
      </div>
    </div>
  )
}}
"""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build(spec: AppSpec, target_dir: Path) -> list[str]:
    """
    Generate src/App.tsx and src/pages/*.tsx for all spec pages.

    Parameters
    ----------
    spec       : Parsed AppSpec.
    target_dir : Root scaffold directory.

    Returns
    -------
    List of relative paths written.
    """
    target_dir = Path(target_dir)
    files_written: list[str] = []

    def w(rel: str, content: str) -> None:
        path = target_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        files_written.append(rel)

    # App.tsx
    w("src/App.tsx", _build_app_tsx(spec))

    # Per-page files
    for page in spec.pages:
        if page.route_path in ("/login", "/signup") and spec.has_auth:
            # the login/signup page IS the auth page — export name must match the file
            # name and the App.tsx import ({component_name}Page), not a hardcoded AuthPage.
            w(f"src/pages/{page.component_name}Page.tsx", _auth_page_tsx(spec, page.component_name))
        else:
            w(f"src/pages/{page.component_name}Page.tsx", _build_page_tsx(page, spec))

    # Auth page (if auth integration and not already added via page list)
    auth_pages = {p.route_path for p in spec.pages}
    if spec.has_auth and "/login" not in auth_pages and "/signup" not in auth_pages:
        from .spec_parser import PageSpec as PS
        auth_page = PS(name="auth", title="Login", component_name="Auth", route_path="/auth")
        w("src/pages/AuthPage.tsx", _auth_page_tsx(spec, "Auth"))

    return files_written
