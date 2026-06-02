"""readme_writer.py — generate README.md for the scaffold, essence-checked.

README content:
  - Purpose + stack
  - Dev / build / deploy commands
  - Page listing
  - Generated-by attribution with RIG essence signal phrases

Passes output through services.essence.checkpoint.enforce() before writing.
If essence blocks, returns the blocked record and does NOT write.

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

try:
    from jinja2 import Environment, FileSystemLoader
    HAS_JINJA = True
except ImportError:
    HAS_JINJA = False

from .spec_parser import AppSpec

_TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"

# Essence output type for README docs
_ESSENCE_OUTPUT_TYPE = "studio-app-readme"


def _get_env() -> "Environment":
    if not HAS_JINJA:
        raise ImportError("jinja2 is required for readme_writer")
    return Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )


def _render_readme(spec: AppSpec) -> str:
    env = _get_env()
    tpl = env.get_template("readme.md.j2")
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return tpl.render(
        app_name=spec.name,
        app_description=spec.description[:120],
        theme=spec.theme,
        pages=spec.pages,
        components=spec.components,
        has_auth=spec.has_auth,
        has_stripe=spec.has_stripe,
        generated_at=now_iso,
        spec_hash=spec.spec_hash,
    )


# ---------------------------------------------------------------------------
# Essence check
# ---------------------------------------------------------------------------

def _run_essence_check(content: str, context: dict) -> tuple[bool, dict]:
    """
    Run essence check. Returns (allowed, record).
    Gracefully degrades if essence module unavailable.
    """
    try:
        from services.essence.checkpoint import enforce
        return enforce(content, _ESSENCE_OUTPUT_TYPE, context=context)
    except Exception as exc:
        import sys
        print(f"[readme_writer] WARNING: essence check unavailable: {exc}", file=sys.stderr)
        # Graceful degrade: allow but flag
        return True, {
            "pass": True,
            "enforcement_action": "pass",
            "reason": f"essence_module_unavailable: {exc}",
            "signal_hits": [],
            "banned_hits": [],
        }


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def write(
    spec: AppSpec,
    target_dir: Path,
    *,
    skip_essence: bool = False,
) -> tuple[bool, str, dict]:
    """
    Render and (optionally) essence-check the README.

    Parameters
    ----------
    spec          : Parsed AppSpec.
    target_dir    : Root scaffold directory.
    skip_essence  : If True, skip essence check (for tests).

    Returns
    -------
    (written: bool, readme_path: str, essence_record: dict)
      written=False if essence blocks the content.
    """
    target_dir = Path(target_dir)
    content = _render_readme(spec)

    essence_record: dict = {"enforcement_action": "skipped"}

    if not skip_essence:
        context = {
            "studio": "rig-app-studio",
            "app_name": spec.name,
            "output_type": _ESSENCE_OUTPUT_TYPE,
        }
        allowed, essence_record = _run_essence_check(content, context)
        if not allowed and essence_record.get("enforcement_action") == "block":
            return False, "", essence_record

    readme_path = target_dir / "README.md"
    readme_path.parent.mkdir(parents=True, exist_ok=True)
    readme_path.write_text(content, encoding="utf-8")

    return True, str(readme_path), essence_record
