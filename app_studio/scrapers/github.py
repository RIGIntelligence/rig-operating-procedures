"""scrapers/github.py — GitHub code search for TSX UI components.

Uses `gh search code` (GitHub CLI, already installed). Searches for
TSX components by archetype keyword, filters by language=TypeScript,
extracts the source URL and file content via the API.

Rate limit: gh search code is limited to 10 req/min unauthenticated,
30 req/min with auth. We sleep between requests and cache results.

Returns list[PatternRecord].
"""
from __future__ import annotations

import json
import logging
import os
import subprocess
import time
from pathlib import Path
from typing import Iterator

from .models import PatternRecord
from .miner import extract_hints

logger = logging.getLogger(__name__)

_CACHE_DIR = Path.home() / ".rig" / "scraper_cache" / "github"
_SLEEP_S = 2.5  # between API calls to respect rate limits

# Archetype → search queries
_ARCHETYPE_QUERIES: dict[str, list[str]] = {
    "dashboard": [
        "react dashboard stat card KPI typescript",
        "react admin dashboard overview tailwind typescript",
    ],
    "datatable": [
        "react data table sortable pagination typescript tailwind",
        "tanstack table react typescript",
    ],
    "settings": [
        "react settings page sidebar tabs typescript tailwind",
        "react profile settings form typescript",
    ],
    "kanban": [
        "react kanban board drag drop typescript tailwind",
        "react kanban drag drop DnD typescript",
    ],
    "auth": [
        "react login signup form typescript tailwind",
        "react authentication form typescript supabase",
    ],
}

# Domain classification by keyword presence in file path / content
_DOMAIN_HINTS: dict[str, list[str]] = {
    "finance": ["invoice", "payment", "finance", "budget", "bank", "revenue", "expense"],
    "crm": ["crm", "customer", "contact", "lead", "pipeline", "deal", "account"],
    "hr": ["employee", "hr", "payroll", "onboarding", "leave", "attendance"],
    "project": ["project", "task", "sprint", "milestone", "backlog", "issue"],
    "ecommerce": ["product", "cart", "order", "checkout", "catalog", "shop"],
    "analytics": ["analytics", "chart", "graph", "metric", "report", "insight"],
    "health": ["health", "medical", "patient", "appointment", "clinic"],
    "education": ["course", "student", "grade", "lesson", "quiz", "class"],
}


def _cache_path(query: str, page: int) -> Path:
    import hashlib
    key = hashlib.md5(f"{query}:{page}".encode()).hexdigest()
    return _CACHE_DIR / f"{key}.json"


def _search_cached(query: str, page: int = 1, per_page: int = 10) -> list[dict]:
    cp = _cache_path(query, page)
    if cp.exists():
        try:
            return json.loads(cp.read_text())
        except Exception:
            pass
    _CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        "gh", "search", "code",
        "--language", "TypeScript",
        "--limit", str(per_page),
        "--json", "path,repository,url",
        query,
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode != 0:
            logger.warning("gh search failed: %s", result.stderr[:200])
            return []
        items = json.loads(result.stdout or "[]")
        cp.write_text(json.dumps(items))
        time.sleep(_SLEEP_S)
        return items
    except Exception as exc:
        logger.warning("gh search error: %s", exc)
        return []


def _classify_domain(text: str) -> str:
    text_lower = text.lower()
    for domain, hints in _DOMAIN_HINTS.items():
        if any(h in text_lower for h in hints):
            return domain
    return "generic"


def _fetch_license(repo: str) -> str:
    """Capture a repo's SPDX license id via `gh api repos/<repo>/license`.

    Returns the SPDX id (e.g. "MIT", "Apache-2.0") on success, or the "UNKNOWN"
    sentinel on any failure / missing license. UNKNOWN is intentional and SAFE:
    p1's LICENSE_WHITELIST is fail-closed, so an UNKNOWN-licensed item is correctly
    refused promotion rather than silently treated as permissive.

    Cached per-repo to respect the gh rate limit. Network-isolated in tests:
    scrape_archetype injects a fake fetch_license, so this real `gh` call never
    runs under the suite.
    """
    if not repo:
        return "UNKNOWN"
    import hashlib
    cp = _CACHE_DIR / f"license_{hashlib.md5(repo.encode()).hexdigest()}.txt"
    if cp.exists():
        try:
            return cp.read_text().strip() or "UNKNOWN"
        except Exception:
            return "UNKNOWN"
    cmd = ["gh", "api", f"repos/{repo}/license", "--jq", ".license.spdx_id"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        if result.returncode == 0:
            spdx = (result.stdout or "").strip()
            # gh returns "NOASSERTION" / "null" / "" when the license is unknown.
            if spdx and spdx not in ("null", "NOASSERTION", "NONE"):
                _CACHE_DIR.mkdir(parents=True, exist_ok=True)
                cp.write_text(spdx)
                time.sleep(_SLEEP_S)
                return spdx
    except Exception as exc:
        logger.debug("gh license fetch error for %s: %s", repo, exc)
    return "UNKNOWN"


def _fetch_file_content(repo: str, path: str) -> str:
    """Fetch raw file content via gh api."""
    cache_key = f"{repo}:{path}"
    import hashlib
    cp = _CACHE_DIR / f"content_{hashlib.md5(cache_key.encode()).hexdigest()}.tsx"
    if cp.exists():
        return cp.read_text()
    cmd = ["gh", "api", f"repos/{repo}/contents/{path}",
           "--jq", ".content", "--header", "Accept: application/vnd.github.raw"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        if result.returncode == 0 and result.stdout.strip():
            content = result.stdout[:8000]  # cap at 8KB per file
            cp.write_text(content)
            time.sleep(_SLEEP_S)
            return content
    except Exception:
        pass
    return ""


def scrape_archetype(
    archetype: str,
    max_per_query: int = 5,
    *,
    fetch_license=None,
) -> Iterator[PatternRecord]:
    """Yield PatternRecord objects for a given archetype.

    ``fetch_license`` is dependency-injected (repo -> SPDX id). It defaults to the
    real ``_fetch_license`` (gh api) but is mocked in tests so the suite makes no
    network call. License is captured ONCE per repo (cached in-loop) so multiple
    files from one repo do not re-hit the API.
    """
    fetch_license = fetch_license or _fetch_license
    queries = _ARCHETYPE_QUERIES.get(archetype, [])
    seen_urls: set[str] = set()
    license_by_repo: dict[str, str] = {}
    for query in queries:
        items = _search_cached(query, per_page=max_per_query)
        for item in items:
            url = item.get("url", "")
            if url in seen_urls:
                continue
            seen_urls.add(url)
            repo = item.get("repository", {}).get("nameWithOwner", "")
            path = item.get("path", "")
            # Only process .tsx files
            if not path.endswith((".tsx", ".ts")):
                continue
            content = _fetch_file_content(repo, path) if repo and path else ""
            domain = _classify_domain(f"{path} {content[:500]}")
            hints = extract_hints(content, archetype) if content else {}
            # Capture license per repo (cached). UNKNOWN sentinel on failure —
            # p1's fail-closed whitelist refuses to promote it, never a free pass.
            if repo not in license_by_repo:
                license_by_repo[repo] = fetch_license(repo) if repo else "UNKNOWN"
            yield PatternRecord(
                domain=domain,
                archetype=archetype,
                keywords=hints.get("keywords", []),
                source="github",
                source_url=url,
                license=license_by_repo[repo],
                stars=0,
                hints={k: v for k, v in hints.items() if k != "keywords"},
                content=content[:4000],  # cap stored content
            )


def scrape_all(
    archetypes: list[str] | None = None,
    *,
    fetch_license=None,
) -> list[PatternRecord]:
    """Scrape all archetypes and return a deduplicated list.

    ``fetch_license`` is forwarded to scrape_archetype (injected/mockable).
    """
    if archetypes is None:
        archetypes = list(_ARCHETYPE_QUERIES.keys())
    results: list[PatternRecord] = []
    for arch in archetypes:
        logger.info("github scraper: scraping archetype=%s", arch)
        for rec in scrape_archetype(arch, fetch_license=fetch_license):
            results.append(rec)
    return results


__all__ = ["scrape_archetype", "scrape_all", "_fetch_license"]
