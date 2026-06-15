"""scrapers/registry.py — corpus source registry.

Single source of truth for which corpus sources exist and how each one runs,
replacing the four near-identical hardcoded ``if "<name>" in sources`` blocks in
the CLI and the duplicated source list in ``corpus status``.

Each source is a CorpusSource with a ``run`` callable that, given the parsed CLI
args, returns a per-source result dict. The callables lazily import their heavy
scraper modules so importing this registry stays cheap and offline-safe.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class CorpusSource:
    name: str
    run: Callable  # (args) -> dict   per-source result
    help: str = ""


# ── shared repo-spec parsing (ONE parser for both `corpus build` + `corpus fill`)

# The default GitHub org whose LOCAL clones are auto-discovered when no explicit
# --repos is given. Set $RIG_OWN_ORG to point auto-discovery at your own org.
DEFAULT_OWN_ORG = os.environ.get("RIG_OWN_ORG", "your-github-org")


def parse_repo_specs(spec: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Parse a ``name=path,name2=path2`` repo spec into (pairs, blocked).

    The ONE place the comma-list of ``name=path`` clones is parsed and the
    secrets denylist is applied — reused by both the registry indexer source and
    the fill indexer source so there is no forked exclusion logic. A repo whose
    NAME or PATH is denylisted (rig-secrets / RIG-Vault / a secret-bearing
    segment) is excluded BEFORE indexing and reported under ``blocked``; it never
    becomes a pair the indexer is asked to read.

    Returns ``(pairs, blocked)`` where pairs is ``[(name, expanded_path), ...]``
    and blocked is the list of excluded names.
    """
    from .secrets_guard import is_blocked

    pairs: list[tuple[str, str]] = []
    blocked: list[str] = []
    for item in (spec or "").split(","):
        item = item.strip()
        if not item or "=" not in item:
            continue
        name, path = item.split("=", 1)
        name, path = name.strip(), os.path.expanduser(path.strip())
        if is_blocked(name) or is_blocked(path):
            blocked.append(name)
            continue
        pairs.append((name, path))
    return pairs, blocked


def auto_discover_repos(home: str, org: str = DEFAULT_OWN_ORG) -> list[tuple[str, str]]:
    """Discover LOCAL git clones under ``home`` whose origin points at ``org``.

    Scans the immediate children of ``home`` for directories containing a
    ``.git`` and an origin remote that mentions ``org`` (your GitHub org), then
    applies the secrets denylist via parse_repo_specs so rig-secrets / RIG-Vault
    are excluded. Offline-safe and read-only: it only reads ``.git/config`` text,
    never runs git, never writes. Returns ``[(basename, path), ...]``.

    When ``home`` is missing or unreadable, returns an empty list (the safe
    default — fill then runs the indexer over nothing).
    """
    pairs: list[tuple[str, str]] = []
    try:
        entries = sorted(os.listdir(home))
    except OSError:
        return []
    for name in entries:
        path = os.path.join(home, name)
        cfg = os.path.join(path, ".git", "config")
        if not os.path.isfile(cfg):
            continue
        try:
            with open(cfg, "r", encoding="utf-8", errors="ignore") as fh:
                body = fh.read()
        except OSError:
            continue
        if org.lower() in body.lower():
            pairs.append((name, path))
    # Apply the denylist through the ONE shared parser (re-using its exclusion).
    spec = ",".join(f"{n}={p}" for n, p in pairs)
    return parse_repo_specs(spec)[0]


def _run_static(args) -> dict:
    from ..db import is_available
    from ..scrapers.writer import sync_static_corpus, count_patterns
    if not is_available():
        return {"status": "offline", "count": 0}
    n = sync_static_corpus()
    return {"status": "ok", "upserted": n, "total": count_patterns("static")}


def _run_recall(args) -> dict:
    """Ingest the Recall export into recall_vault + chunks (p2 DB read path).

    Uses the injected get_conn() connection and content_hash dedup so re-running is
    idempotent. Embeddings are disabled by default (no network); a provider can be
    wired in later. Falls back to the legacy file→recall_vault sync only when the
    chunks ingest path is unavailable.
    """
    from ..db import get_conn
    from ..recall.ingest import ingest_recall
    from ..recall.sync import count_in_db
    conn = get_conn()
    if conn is None:
        return {"status": "offline", "count": 0}
    try:
        result = ingest_recall(conn=conn, embed=None)
    finally:
        try:
            conn.close()
        except Exception:
            pass
    return {
        "status": "ok",
        "docs": result["docs"],
        "chunks": result["chunks"],
        "skipped_unchanged": result["skipped_unchanged"],
        "total": count_in_db(),
    }


def _run_shadcn(args) -> dict:
    from ..db import is_available
    from ..scrapers.writer import write_patterns, count_patterns
    try:
        from ..scrapers.shadcn import scrape_all as shadcn_all
        records = shadcn_all()
        if is_available():
            n = write_patterns(records)
            return {"status": "ok", "inserted": n, "total": count_patterns("shadcn")}
        return {"status": "offline", "scraped": len(records)}
    except Exception as exc:  # keep one source's failure from sinking the batch
        return {"status": "error", "error": str(exc)}


def _run_github(args) -> dict:
    from ..db import is_available
    from ..scrapers.writer import write_patterns, count_patterns
    try:
        from ..scrapers.github import scrape_all as github_all
        archetypes = [
            a.strip() for a in (getattr(args, "archetypes", "") or "").split(",")
            if a.strip()
        ] or None
        records = github_all(archetypes=archetypes)
        if is_available():
            n = write_patterns(records)
            return {"status": "ok", "inserted": n, "total": count_patterns("github")}
        return {"status": "offline", "scraped": len(records)}
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def _run_indexer(args) -> dict:
    """Index local git clones into the corpus, HARD-BLOCKING rig-secrets.

    Repos are taken from --repos as a comma-list of ``name=path`` pairs (e.g.
    ``--repos myapp=~/clones/myapp``). Each is gated through secrets_guard BEFORE
    any file read; a denylisted repo (rig-secrets / RIG-Vault) contributes ZERO
    records. Read-only on clones (the indexer only opens files for read).
    """
    from ..db import is_available
    from ..scrapers.writer import write_patterns, count_patterns
    try:
        from ..scrapers.repo_indexer import index_repos
        # ONE shared parser (parse_repo_specs) does the name=path split + denylist
        # exclusion — no forked loop. rig-secrets / RIG-Vault land in `blocked`.
        pairs, blocked = parse_repo_specs(getattr(args, "repos", "") or "")
        records = index_repos(pairs)
        result: dict = {"blocked": blocked}
        if is_available():
            n = write_patterns(records)
            result.update({"status": "ok", "inserted": n,
                           "total": count_patterns("repo_indexer")})
        else:
            result.update({"status": "offline", "indexed": len(records)})
        return result
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


def _run_agents(args) -> dict:
    """Index local AGENT/WORKFLOW DEFINITIONS into the corpus, HARD-BLOCKING secrets.

    Roots come from --agent-roots as a comma-list of ``name=path`` pairs (e.g.
    ``--agent-roots fleet=~/.claude/agents``), or, when omitted, existence-checked
    default fleet roots. Each is gated through secrets_guard BEFORE any file read;
    a denylisted root contributes ZERO records. Captures agent cards / squad
    classes / workflow defs — NOT .tsx UI (that is the 'indexer' source). Read-only.
    """
    from ..db import is_available
    from ..scrapers.writer import write_patterns, count_patterns
    try:
        from ..scrapers.agent_indexer import index_agent_roots, default_agent_roots
        spec = getattr(args, "agent_roots", "") or ""
        if spec:
            # ONE shared parser does the name=path split + denylist exclusion.
            pairs, blocked = parse_repo_specs(spec)
        else:
            pairs, blocked = default_agent_roots(), []
        records = index_agent_roots(pairs)
        result: dict = {"blocked": blocked}
        if is_available():
            n = write_patterns(records)
            result.update({"status": "ok", "inserted": n,
                           "total": count_patterns("agent_indexer")})
        else:
            result.update({"status": "offline", "indexed": len(records)})
        return result
    except Exception as exc:
        return {"status": "error", "error": str(exc)}


# Ordered registry. Order is the build order when multiple sources are requested.
CORPUS_SOURCES: dict[str, CorpusSource] = {
    "static": CorpusSource("static", _run_static, "Static corpus.py PATTERNS"),
    "recall": CorpusSource("recall", _run_recall, "Recall vault docs"),
    "shadcn": CorpusSource("shadcn", _run_shadcn, "shadcn/ui registry scraper"),
    "github": CorpusSource("github", _run_github, "GitHub TSX scraper (slow)"),
    "indexer": CorpusSource("indexer", _run_indexer,
                            "Local clone indexer (rig-secrets HARD-BLOCK)"),
    "agents": CorpusSource("agents", _run_agents,
                           "Agent/workflow definition indexer (secrets HARD-BLOCK)"),
}


def source_names() -> list[str]:
    """Registered source names, in build order."""
    return list(CORPUS_SOURCES.keys())


def get_source(name: str) -> CorpusSource | None:
    return CORPUS_SOURCES.get(name)


__all__ = ["CorpusSource", "CORPUS_SOURCES", "source_names", "get_source"]
