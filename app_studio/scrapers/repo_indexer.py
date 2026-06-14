"""scrapers/repo_indexer.py — index LOCAL git clones into corpus PatternRecords.

This is the corpus source the design called "repo indexer rig-secrets HARD-BLOCK".
It walks a local clone (already on disk — no network, no `git clone` here), reads
source files, and emits PatternRecord rows for the corpus.

Two hard contracts, both proven by tests:

  1. rig-secrets HARD-BLOCK (the breach gate). BEFORE reading a single file the
     indexer calls ``secrets_guard.assert_not_blocked(repo)``. A denylisted repo
     (rig-secrets / RIG-Vault / a path containing a secret marker) raises
     ``BlockedRepoError`` and the indexer yields ZERO records. There is no bypass.

  2. READ-ONLY on clones. The indexer only ever OPENS files for read. It never
     writes, moves, deletes, or otherwise mutates the clone. The filesystem
     access is dependency-injected (``walk``/``read_text``) so tests inject an
     in-memory tree and a writer-free FS is provable by construction — the
     injected reader has no write surface at all.

Honesty / hermeticity (same posture as scrapers/github.py + recall/ingest.py):
  - No network. No `gh`, no clone, no HTTP. Pure local read.
  - The FS adapter is injected; the default adapter is a thin, read-only wrapper
    over ``os.walk`` + ``Path.read_text``. Tests pass a fake tree.
  - license is captured per-file when a LICENSE file is present in the clone root
    (best-effort, files-only); unknown → "UNKNOWN" sentinel, which p1's
    fail-closed LICENSE_WHITELIST correctly refuses to promote.
"""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable, Iterator, Optional

from .models import PatternRecord
from .miner import extract_hints
from .secrets_guard import assert_not_blocked, BlockedRepoError

logger = logging.getLogger(__name__)

# Only index source files that can carry UI patterns. Conservative allowlist.
_INDEXABLE_SUFFIXES = (".tsx", ".ts", ".jsx")

# Skip vendored / build dirs (they are noise, and node_modules can also smuggle
# secrets — the denylist segment match catches a nested `.env` regardless).
_SKIP_DIRS = frozenset({
    "node_modules", ".git", "dist", "build", ".next", "coverage", "__pycache__",
})

# Archetype inference by filename keyword (cheap, deterministic).
_ARCHETYPE_KEYWORDS: dict[str, str] = {
    "dashboard": "dashboard",
    "table": "datatable",
    "datatable": "datatable",
    "settings": "settings",
    "kanban": "kanban",
    "board": "kanban",
    "login": "auth",
    "signup": "auth",
    "auth": "auth",
}


# A WalkFn yields (dirpath, filenames) pairs — the same shape as os.walk's
# (root, dirs, files) reduced to what we read. ReadFn reads a file's text.
WalkFn = Callable[[str], Iterable[tuple[str, list[str]]]]
ReadFn = Callable[[str], str]


@dataclass(frozen=True)
class _FSReader:
    """Default READ-ONLY filesystem adapter. No method here can mutate the tree."""

    def walk(self, root: str) -> Iterator[tuple[str, list[str]]]:
        for dirpath, dirnames, filenames in os.walk(root):
            # Prune skip dirs in place so os.walk does not descend into them.
            dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS]
            yield dirpath, list(filenames)

    def read_text(self, path: str) -> str:
        # Read-only. errors='ignore' so a binary/odd file never crashes the walk.
        return Path(path).read_text(encoding="utf-8", errors="ignore")


def _infer_archetype(filename: str) -> str:
    low = filename.lower()
    for kw, arch in _ARCHETYPE_KEYWORDS.items():
        if kw in low:
            return arch
    return "generic"


def _capture_license(root: str, read_text: ReadFn, walk_pairs: list[tuple[str, list[str]]]) -> str:
    """Best-effort license capture from a LICENSE file at the clone root.

    Files-only (reads a LICENSE file if present). Returns a normalized hint string
    that p1's gev.license_ok can evaluate; "UNKNOWN" when no license file is found
    (fail-closed: p1 refuses to promote an UNKNOWN-licensed item).
    """
    license_names = {"license", "license.md", "license.txt", "licence", "copying"}
    for dirpath, filenames in walk_pairs:
        # Only consider the clone ROOT (where LICENSE conventionally lives).
        if os.path.abspath(dirpath) != os.path.abspath(root):
            continue
        for fn in filenames:
            if fn.lower() in license_names:
                try:
                    body = read_text(os.path.join(dirpath, fn))[:2000].lower()
                except Exception:
                    return "UNKNOWN"
                # Cheap SPDX-ish sniff; p1's _normalize_license does the real mapping.
                if "mit license" in body or "permission is hereby granted" in body:
                    return "MIT"
                if "apache license" in body and "2.0" in body:
                    return "Apache-2.0"
                if "bsd " in body and "redistribution" in body:
                    return "BSD-3-Clause"
                if "isc license" in body:
                    return "ISC"
                if "gnu general public" in body or "gpl" in body:
                    return "GPL-3.0"   # fail-closed: p1 blocks this
                return "UNKNOWN"
    return "UNKNOWN"


def index_repo(
    repo: str,
    root: str,
    *,
    walk: Optional[WalkFn] = None,
    read_text: Optional[ReadFn] = None,
    max_files: int = 200,
    max_bytes: int = 8000,
) -> list[PatternRecord]:
    """Index a single local clone into PatternRecords. HARD-BLOCKS rig-secrets.

    Parameters
    ----------
    repo:
        The repo identifier (name, org/repo, or path) — checked against the
        denylist FIRST. A blocked repo yields ZERO records (BlockedRepoError is
        caught and logged; callers can also call assert_not_blocked themselves).
    root:
        Local filesystem path of the clone to read.
    walk, read_text:
        Injected READ-ONLY FS adapter. Default is _FSReader (os.walk + read_text).
        Tests pass an in-memory tree — no real filesystem, no network.

    Returns
    -------
    list[PatternRecord] — one record per indexed source file (capped).
    """
    # 1) THE HARD GATE — before any file read. No bypass.
    try:
        assert_not_blocked(repo)
    except BlockedRepoError as exc:
        logger.warning("repo_indexer: %s", exc)
        return []

    reader = _FSReader()
    walk_fn = walk or reader.walk
    read_fn = read_text or reader.read_text

    # Materialize the walk once so we can both license-sniff and index from it.
    walk_pairs = [(dirpath, list(filenames)) for dirpath, filenames in walk_fn(root)]

    lic = _capture_license(root, read_fn, walk_pairs)

    records: list[PatternRecord] = []
    for dirpath, filenames in walk_pairs:
        for fn in filenames:
            if not fn.endswith(_INDEXABLE_SUFFIXES):
                continue
            full = os.path.join(dirpath, fn)

            # Defense in depth: a per-file path can itself be denylisted (a nested
            # `.env`, a `secrets/` subdir). Skip it rather than index a secret.
            if is_blocked_path(full):
                logger.info("repo_indexer: skipping secret-bearing path %s", full)
                continue

            try:
                content = read_fn(full)[:max_bytes]
            except Exception as exc:
                logger.debug("repo_indexer: unreadable %s (%s)", full, exc)
                continue

            archetype = _infer_archetype(fn)
            hints = extract_hints(content, archetype) if content else {}
            records.append(PatternRecord(
                domain="generic",
                archetype=archetype,
                keywords=hints.get("keywords", []),
                source="repo_indexer",
                source_url=f"file://{full}",
                license=lic,
                stars=0,
                hints={k: v for k, v in hints.items() if k != "keywords"},
                content=content[:4000],
            ))
            if len(records) >= max_files:
                return records
    return records


def is_blocked_path(path: str) -> bool:
    """True iff a per-file path is itself denylisted (nested secret markers)."""
    from .secrets_guard import is_blocked
    return is_blocked(path)


def index_repos(
    repos: list[tuple[str, str]],
    *,
    walk: Optional[WalkFn] = None,
    read_text: Optional[ReadFn] = None,
) -> list[PatternRecord]:
    """Index several (repo, root) clones. Blocked repos contribute nothing."""
    out: list[PatternRecord] = []
    for repo, root in repos:
        out.extend(index_repo(repo, root, walk=walk, read_text=read_text))
    return out


__all__ = ["index_repo", "index_repos", "is_blocked_path", "WalkFn", "ReadFn"]
