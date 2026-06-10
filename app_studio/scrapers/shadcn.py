"""scrapers/shadcn.py — shadcn/ui public registry scraper.

Fetches the shadcn/ui component registry JSON and extracts
PatternRecord objects with hints pre-populated from component metadata.

The registry is public at:
  https://ui.shadcn.com/registry/index.json

We cache the JSON to avoid repeated fetches. Each component maps to
one or more archetypes based on its name and category.
"""
from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Iterator

from .models import PatternRecord
from .miner import extract_hints_from_name

logger = logging.getLogger(__name__)

_REGISTRY_URL = "https://raw.githubusercontent.com/shadcn-ui/ui/main/apps/v4/public/r/index.json"
_CACHE_PATH = Path.home() / ".rig" / "scraper_cache" / "shadcn_registry.json"
_CACHE_TTL_DAYS = 7

# Component name → archetype mapping
_COMPONENT_ARCHETYPE: dict[str, str] = {
    "data-table": "datatable",
    "table": "datatable",
    "pagination": "datatable",
    "calendar": "datatable",
    "dashboard": "dashboard",
    "card": "dashboard",
    "stat": "dashboard",
    "chart": "dashboard",
    "kanban": "kanban",
    "board": "kanban",
    "form": "settings",
    "input": "settings",
    "settings": "settings",
    "login": "auth",
    "auth": "auth",
    "sign-in": "auth",
    "sign-up": "auth",
}


def _fetch_registry() -> dict:
    """Fetch or load cached registry JSON."""
    if _CACHE_PATH.exists():
        try:
            age_days = (time.time() - _CACHE_PATH.stat().st_mtime) / 86400
            if age_days < _CACHE_TTL_DAYS:
                return json.loads(_CACHE_PATH.read_text())
        except Exception:
            pass
    _CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        import urllib.request
        with urllib.request.urlopen(_REGISTRY_URL, timeout=10) as resp:
            data = json.loads(resp.read())
        # Normalise: wrap list response into {"items": [...]}
        if isinstance(data, list):
            data = {"items": data}
        _CACHE_PATH.write_text(json.dumps(data))
        logger.info("shadcn: fetched registry (%d items)", len(data.get("items", [])))
        return data
    except Exception as exc:
        logger.warning("shadcn: registry fetch failed: %s", exc)
        return {}


def _classify_archetype(name: str, category: str) -> str:
    name_lower = name.lower()
    for key, arch in _COMPONENT_ARCHETYPE.items():
        if key in name_lower:
            return arch
    if "table" in category.lower() or "data" in category.lower():
        return "datatable"
    if "form" in category.lower() or "input" in category.lower():
        return "settings"
    return "dashboard"  # generic UI default


def iter_components() -> Iterator[PatternRecord]:
    """Yield PatternRecord for each shadcn component."""
    registry = _fetch_registry()
    # Registry is either a list directly or {"items": [...]}
    if isinstance(registry, list):
        items = registry
    else:
        items = registry.get("items", [])
    for item in items:
        name = item.get("name", "")
        if not name:
            continue
        category = item.get("type", item.get("category", ""))
        archetype = _classify_archetype(name, category)
        hints = extract_hints_from_name(name, archetype)
        yield PatternRecord(
            domain="generic",
            archetype=archetype,
            keywords=hints.get("keywords", [name]),
            source="shadcn",
            source_url=f"https://ui.shadcn.com/docs/components/{name}",
            license="MIT",
            stars=0,
            hints={k: v for k, v in hints.items() if k != "keywords"},
            content="",
        )


def scrape_all() -> list[PatternRecord]:
    """Return all shadcn components as PatternRecords."""
    return list(iter_components())


__all__ = ["iter_components", "scrape_all"]
