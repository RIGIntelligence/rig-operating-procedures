"""scaffold_generator.py — render Jinja2 templates into a real Vite + TS scaffold.

Given an AppSpec, writes:
  - package.json
  - vite.config.ts
  - tailwind.config.ts
  - postcss.config.js
  - tsconfig.json
  - index.html
  - src/main.tsx
  - src/index.css

All files are real, working configs.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

try:
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    HAS_JINJA = True
except ImportError:
    HAS_JINJA = False

from .spec_parser import AppSpec

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


# ---------------------------------------------------------------------------
# Jinja2 env
# ---------------------------------------------------------------------------

def _get_env() -> "Environment":
    if not HAS_JINJA:
        raise ImportError("jinja2 is required for scaffold_generator")
    return Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )


# ---------------------------------------------------------------------------
# Template rendering helpers
# ---------------------------------------------------------------------------

def _render(env: "Environment", template_name: str, context: dict) -> str:
    """Render a Jinja2 template by filename. Returns rendered string."""
    tpl = env.get_template(template_name)
    return tpl.render(**context)


def _write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


# ---------------------------------------------------------------------------
# Non-template generated files (small, simpler as f-strings)
# ---------------------------------------------------------------------------

def _tsconfig() -> str:
    return json.dumps({
        "compilerOptions": {
            "target": "ES2020",
            "useDefineForClassFields": True,
            "lib": ["ES2020", "DOM", "DOM.Iterable"],
            "module": "ESNext",
            "skipLibCheck": True,
            "moduleResolution": "bundler",
            "allowImportingTsExtensions": True,
            "resolveJsonModule": True,
            "isolatedModules": True,
            "noEmit": True,
            "jsx": "react-jsx",
            "strict": True,
            "noUnusedLocals": True,
            "noUnusedParameters": True,
            "noFallthroughCasesInSwitch": True,
            "baseUrl": ".",
            "paths": {"@/*": ["./src/*"]}
        },
        "include": ["src"],
        "references": [{"path": "./tsconfig.node.json"}]
    }, indent=2)


def _tsconfig_node() -> str:
    return json.dumps({
        "compilerOptions": {
            "composite": True,
            "skipLibCheck": True,
            "module": "ESNext",
            "moduleResolution": "bundler",
            "allowSyntheticDefaultImports": True,
        },
        "include": ["vite.config.ts", "tailwind.config.ts"]
    }, indent=2)


def _postcss_config() -> str:
    return """\
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
"""


def _main_tsx(spec: AppSpec) -> str:
    return f"""\
import React from 'react'
import ReactDOM from 'react-dom/client'
import {{ App }} from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
"""


def _index_css(theme: str) -> str:
    if theme == "dark":
        bg, fg = "#0f0f0f", "#f5f5f5"
    elif theme == "playful":
        bg, fg = "#fefce8", "#1c1917"
    else:
        bg, fg = "#ffffff", "#111827"
    return f"""\
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {{
  --background: {bg};
  --foreground: {fg};
}}

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

body {{
  background-color: var(--background);
  color: var(--foreground);
  font-family: Inter, system-ui, sans-serif;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}}

a {{
  color: inherit;
  text-decoration: none;
}}
"""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def create(spec: AppSpec, target_dir: Path) -> list[str]:
    """
    Render all scaffold files into target_dir.

    Parameters
    ----------
    spec       : Parsed AppSpec.
    target_dir : Root directory for the generated scaffold.

    Returns
    -------
    List of relative file paths written (relative to target_dir).
    """
    target_dir = Path(target_dir)
    env = _get_env()

    context = {
        "app_name": spec.name,
        "app_name_slug": spec.name_slug,
        "app_description": spec.description[:120],
        "theme": spec.theme,
        "has_auth": spec.has_auth,
        "has_stripe": spec.has_stripe,
        "has_supabase": spec.has_supabase,
        "has_query": getattr(spec, "has_query", False),
        "has_forms": getattr(spec, "has_forms", False),
        "has_icons": True,  # lucide-react always included
        "primary_color": getattr(spec, "primary_color", "#6366f1"),
        "pages": spec.pages,
        "components": spec.components,
        "has_standalone_auth": spec.has_auth,
        "default_route": (
            f"/{spec.pages[0].route_path.lstrip('/')}" if spec.pages else "/dashboard"
        ),
    }

    files_written: list[str] = []

    def w(rel: str, content: str) -> None:
        _write_file(target_dir / rel, content)
        files_written.append(rel)

    # Jinja2 templates
    w("package.json", _render(env, "package.json.j2", context))
    w("vite.config.ts", _render(env, "vite.config.ts.j2", context))
    w("tailwind.config.ts", _render(env, "tailwind.config.ts.j2", context))
    w("index.html", _render(env, "index.html.j2", context))

    # Non-template files
    w("tsconfig.json", _tsconfig())
    w("tsconfig.node.json", _tsconfig_node())
    w("postcss.config.js", _postcss_config())
    w("src/main.tsx", _main_tsx(spec))
    w("src/index.css", _index_css(spec.theme))

    # Design system: complete UI component library
    # Generated as src/components/ui/index.tsx — import from '@/components/ui'
    w("src/components/ui/index.tsx", _render(env, "design_system.tsx.j2", context))

    # App router — imports all page components and wires react-router-dom Routes
    w("src/App.tsx", _render(env, "app.tsx.j2", context))

    # .gitignore for generated scaffold
    w(".gitignore", "node_modules/\ndist/\n.env\n.env.local\n")

    # favicon placeholder
    w("public/favicon.svg", (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        'stroke="#6366f1" stroke-width="2"><circle cx="12" cy="12" r="10"/></svg>\n'
    ))

    return files_written
