"""scrapers/agent_indexer.py — index LOCAL agent/workflow/persona DEFINITIONS.

The sibling of ``repo_indexer`` for Mike's AGENT FLEET. Where repo_indexer captures
``.tsx`` UI components, this indexer captures the things that DEFINE the agents and
workflows themselves — so the corpus "knows what agents/workflows Mike has built":

  - agent cards  — ``.md`` with YAML frontmatter carrying ``name:`` + (``role:`` |
    ``description:`` | ``tools:``)                                  → kind='agent'
  - agent/squad classes — ``.py`` with ``class X(Squad)`` / ``(Worker)`` / ``*Agent``
                                                                     → kind='agent'
  - workflows — ``.yaml`` / ``.yml`` / ``.json`` with a top-level ``steps:`` or
    ``trigger:`` (yaml) / ``steps``/``trigger`` key (json)          → kind='workflow'
  - agent registries — ``.yaml`` with a top-level ``agents:`` map    → kind='agent'
  - personas — ``.json`` with ``archetype`` + ``psychographics``     → kind='persona'

It is NOT a UI indexer: ``.tsx`` / ``.ts`` / ``.jsx`` are explicitly OUT of scope
(repo_indexer owns those). Bare READMEs and configs (package.json, tsconfig) are
noise and produce ZERO records — only agent-SHAPED files are captured.

Two hard contracts, REUSED verbatim from repo_indexer (no forked logic):

  1. rig-secrets HARD-BLOCK. BEFORE reading a single file from a root the indexer
     calls ``secrets_guard.assert_not_blocked(name)``. A denylisted root yields
     ZERO records. Per-file paths are re-checked with ``is_blocked_path`` (a nested
     ``.env`` / ``secrets/`` is skipped). No bypass.

  2. READ-ONLY on clones. The FS access is dependency-injected (``walk``/``read_text``)
     exactly like repo_indexer — the default adapter is repo_indexer's own
     ``_FSReader`` (os.walk + Path.read_text, no write surface at all). Tests inject
     an in-memory tree; the real run reads on-disk roots.

Honesty / hermeticity:
  - No network. No clone, no `gh`, no HTTP. Pure local read.
  - The ``kind`` is carried in the PatternRecord's ``archetype`` field so it flows,
    without a schema change, to BOTH the writer's ``kind`` column (writer/job_runner
    set ``kind = rec.archetype``) AND the GEV artifact. license is "UNKNOWN" (these
    are Mike's own un-licensed internal files) — which is exactly why the source
    must be wired ``trusted=True`` to promote, the same as repo_indexer.
"""
from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path
from typing import Optional

from .models import PatternRecord
from .repo_indexer import _FSReader, WalkFn, ReadFn, is_blocked_path
from .secrets_guard import assert_not_blocked, BlockedRepoError

logger = logging.getLogger(__name__)

# Definition file suffixes we even consider opening. UI suffixes are DELIBERATELY
# absent — .tsx/.ts/.jsx are repo_indexer's surface, never this indexer's.
_DEF_SUFFIXES = (".md", ".yaml", ".yml", ".json", ".py")

# Filenames that are noise even with a def suffix (configs, lockfiles, manifests).
_NOISE_FILENAMES = frozenset({
    "package.json", "package-lock.json", "tsconfig.json", "composer.json",
    "manifest.json", "settings.json", "config.json", "tsconfig.base.json",
})

# Per-kind classification result. None means "not an agent/workflow/persona def".
KIND_AGENT = "agent"
KIND_WORKFLOW = "workflow"
KIND_PERSONA = "persona"

# A YAML frontmatter block is delimited by --- ... --- at the very top of a .md.
_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

# Cheap top-level key sniffers (avoid a YAML dependency; these are deterministic).
# A "top-level" yaml key sits at column 0 followed by a colon.
def _yaml_top_level_keys(text: str) -> set[str]:
    keys: set[str] = set()
    for line in text.splitlines():
        if not line or line[0] in " \t#-":
            continue
        m = re.match(r"([A-Za-z_][\w-]*)\s*:", line)
        if m:
            keys.add(m.group(1).lower())
    return keys


def _frontmatter_block(text: str) -> Optional[str]:
    m = _FRONTMATTER_RE.match(text)
    return m.group(1) if m else None


# ── classification (pure, deterministic; same input → same kind) ─────────────

def _classify_md(text: str) -> Optional[str]:
    """An agent card: a .md whose frontmatter has name: AND (role:|description:|tools:)."""
    fm = _frontmatter_block(text)
    if fm is None:
        return None
    keys = _yaml_top_level_keys(fm)
    if "name" in keys and ({"role", "description", "tools"} & keys):
        return KIND_AGENT
    return None


def _classify_yaml(text: str) -> Optional[str]:
    """A workflow (top-level steps:|trigger:) or an agent registry (top-level agents:)."""
    keys = _yaml_top_level_keys(text)
    if "steps" in keys or "trigger" in keys:
        return KIND_WORKFLOW
    if "agents" in keys:
        return KIND_AGENT
    return None


def _classify_json(text: str) -> Optional[str]:
    """A persona (archetype+psychographics) or a workflow (steps/trigger) JSON."""
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    keys = {str(k).lower() for k in data.keys()}
    if "archetype" in keys and "psychographics" in keys:
        return KIND_PERSONA
    if "steps" in keys or "trigger" in keys:
        return KIND_WORKFLOW
    if "agents" in keys:
        return KIND_AGENT
    return None


_PY_AGENT_CLASS_RE = re.compile(
    r"^\s*class\s+\w+\s*\(\s*(?:[\w.]+\s*,\s*)*(?:Squad|Worker|\w*Agent)\b",
    re.MULTILINE,
)


def _classify_py(text: str) -> Optional[str]:
    """An agent/squad class: .py defining `class X(Squad|Worker|...Agent)`."""
    if _PY_AGENT_CLASS_RE.search(text):
        return KIND_AGENT
    return None


def _classify(filename: str, text: str) -> Optional[str]:
    """Deterministically classify a definition file by suffix + shape. None = skip."""
    low = filename.lower()
    if low in _NOISE_FILENAMES:
        return None
    if low.endswith(".md"):
        return _classify_md(text)
    if low.endswith((".yaml", ".yml")):
        return _classify_yaml(text)
    if low.endswith(".json"):
        return _classify_json(text)
    if low.endswith(".py"):
        return _classify_py(text)
    return None


# ── keyword / domain extraction (cheap, deterministic) ───────────────────────

def _extract_name(kind: str, filename: str, text: str) -> str:
    """Best-effort definition name: frontmatter/yaml `name:` else the filename stem."""
    m = re.search(r"^name\s*:\s*[\"']?([\w .-]+?)[\"']?\s*$", text, re.MULTILINE)
    if m:
        return m.group(1).strip()
    return Path(filename).stem


def _extract_keywords(kind: str, filename: str, text: str) -> list[str]:
    """A small, stable keyword set: the kind, the name, and a few shape hints."""
    kws: list[str] = [kind]
    name = _extract_name(kind, filename, text)
    if name:
        kws.append(name.lower())
    if kind == KIND_WORKFLOW:
        for k in ("steps", "trigger"):
            if re.search(rf"^\s*{k}\s*:", text, re.MULTILINE) or f'"{k}"' in text:
                kws.append(k)
    if kind == KIND_AGENT and "tools" in text:
        kws.append("tools")
    # de-dup, preserve order
    seen: set[str] = set()
    out: list[str] = []
    for k in kws:
        if k and k not in seen:
            seen.add(k)
            out.append(k)
    return out


def _infer_domain(kind: str, text: str) -> str:
    """Domain from a frontmatter `department:`/`role:` when present, else the kind."""
    m = re.search(r"^department\s*:\s*[\"']?([\w-]+)", text, re.MULTILINE)
    if m:
        return m.group(1).strip().lower()
    m = re.search(r"^role\s*:\s*[\"']?([\w-]+)", text, re.MULTILINE)
    if m:
        return m.group(1).strip().lower()
    return kind


def index_agent_root(
    name: str,
    root: str,
    *,
    walk: Optional[WalkFn] = None,
    read_text: Optional[ReadFn] = None,
    max_files: int = 500,
    max_bytes: int = 16000,
) -> list[PatternRecord]:
    """Index ONE local root into agent/workflow/persona PatternRecords.

    HARD-BLOCKS rig-secrets before any read. READ-ONLY on the tree (injected FS).
    Returns one record per captured definition file (capped at ``max_files``).
    """
    # 1) THE HARD GATE — before any file read. No bypass.
    try:
        assert_not_blocked(name)
        assert_not_blocked(root)
    except BlockedRepoError as exc:
        logger.warning("agent_indexer: %s", exc)
        return []

    reader = _FSReader()
    walk_fn = walk or reader.walk
    read_fn = read_text or reader.read_text

    records: list[PatternRecord] = []
    for dirpath, filenames in walk_fn(root):
        for fn in sorted(filenames):
            if not fn.lower().endswith(_DEF_SUFFIXES):
                continue
            full = os.path.join(dirpath, fn)

            # Defense in depth: a per-file path can itself be denylisted (a nested
            # `.env`, a `secrets/` subdir). Skip it rather than index a secret.
            if is_blocked_path(full):
                logger.info("agent_indexer: skipping secret-bearing path %s", full)
                continue

            try:
                content = read_fn(full)
            except Exception as exc:
                logger.debug("agent_indexer: unreadable %s (%s)", full, exc)
                continue

            kind = _classify(fn, content)
            if kind is None:
                continue  # not an agent/workflow/persona definition — skip (noise/UI)

            body = content[:max_bytes]
            records.append(PatternRecord(
                domain=_infer_domain(kind, body),
                archetype=kind,                      # kind carried here → writer kind col
                keywords=_extract_keywords(kind, fn, body),
                source="agent_indexer",
                source_url=f"file://{full}",
                license="UNKNOWN",                   # Mike's own internal files → trusted promote
                stars=0,
                hints={"kind": kind},
                content=body[:8000],
            ))
            if len(records) >= max_files:
                return records
    return records


def index_agent_roots(
    roots: list[tuple[str, str]],
    *,
    walk: Optional[WalkFn] = None,
    read_text: Optional[ReadFn] = None,
    max_files: int = 500,
) -> list[PatternRecord]:
    """Index several (name, root) agent roots. Blocked roots contribute nothing.

    ``max_files`` is the TOTAL cap across all roots (a sane volume bound per run).
    """
    out: list[PatternRecord] = []
    for name, root in roots:
        if len(out) >= max_files:
            break
        remaining = max_files - len(out)
        out.extend(index_agent_root(
            name, root, walk=walk, read_text=read_text, max_files=remaining,
        ))
    return out


# Default agent-bearing roots (existence-checked at call time). These are Mike's
# AGENT FLEET — agent cards, squad classes, workflow defs, and agent registries.
# Prospect/CRM persona stores (e.g. ~/rig-os/outreach/personas) are DELIBERATELY
# excluded from the defaults: they are client data, not Mike's agent fleet. The
# persona classifier still works for an explicitly-passed persona root, but the
# default fill never vacuums prospect CRM personas into the brain.
def default_agent_roots() -> list[tuple[str, str]]:
    """Existence-checked default (name, root) pairs for Mike's agent fleet."""
    home = os.path.expanduser("~")
    candidates = [
        (".claude-agents", os.path.join(home, ".claude", "agents")),
        ("susan-agents", os.path.join(
            home, "Startup-Intelligence-OS", "susan-team-architect", "agents")),
        ("retool-workflows", os.path.join(
            home, "Startup-Intelligence-OS", "retool", "workflows")),
        ("agent-registries", os.path.join(
            home, "Startup-Intelligence-OS", "registries")),
        ("rig-squads", os.path.join(home, "jake-pai-openclaw", "rig-squads")),
        ("archon-workflows", os.path.join(home, "rig-os", ".archon", "workflows")),
    ]
    return [(n, p) for n, p in candidates if os.path.isdir(p)]


__all__ = [
    "index_agent_root",
    "index_agent_roots",
    "default_agent_roots",
    "KIND_AGENT",
    "KIND_WORKFLOW",
    "KIND_PERSONA",
]
