"""corpus/fill.py — fill-the-brain: the corpus fill orchestrator.

"Fill the brain" = run every enabled corpus source end-to-end and report what
landed. Per source it drives the SAME p3 pipeline the job lanes use — no forked
logic:

    scrape -> stage (writer INSERT) -> GEV score (gev.score_candidate)
           -> doctrine (gev.evaluate_doctrine) -> promote (promotion via job_runner)

and records a durable scrape_runs row for each. The headline output is
promotion_rate (promoted / scored) with per-source staged/promoted counts as the
supporting volume telemetry.

REUSE, not fork:
  - The promote path is job_runner.run_source — the ONE runner with overlap lock,
    kill switch, cost cap, and DB read-back accounting. fill does not re-implement
    staging or promotion.
  - Scoring is gev.score_candidate / gev.evaluate_doctrine — the ONE deterministic
    scorer + injected doctrine rubric.
  - The gates are promotion.PROMOTION_THRESHOLD + gev verdicts — fill never
    invents a second bar.

--dry-run (writes NOTHING): scrapes + scores each candidate but issues ZERO DB
writes — no rag_patterns rows, no scrape_runs row, no proofs. It REPORTS what it
WOULD stage (every scraped record) and what it WOULD promote (every record that
clears license + score + doctrine + the provided Gate-D approval). This is how the
fill is rehearsed before the real, Gate-D-approved live run.

HERMETIC: every source's scraper + artifact_fn is dependency-injected; the DB
connection is injected; now_fn is injected. No network, no live DB, no wall clock.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Optional

from . import gev, job_runner, promotion, telemetry

logger = logging.getLogger(__name__)

# A scraper turns () -> list[PatternRecord]. An artifact_fn turns a record into
# the artifact dict the GEV scorer reads. Both injected — no network in tests.
ScraperFn = Callable[[], list]
ArtifactFn = Callable[[Any], dict]
NowFn = Callable[[], str]
CompleteFn = Callable[[str, str], str]


@dataclass(frozen=True)
class FillSource:
    """One corpus source the orchestrator can fill.

    name:        the source name (matches scrape_runs.source / corpus_sources.name)
    scraper:     () -> list[PatternRecord] — injected, offline-safe
    artifact_fn: PatternRecord -> artifact dict for the GEV scorer
    enabled:     only enabled sources run (mirrors corpus_sources.enabled; a
                 freshly-migrated DB has every source DISABLED until a human
                 turns it on, so fill respects that flag)
    trusted:     own-repo (internal) source — promote WITHOUT the external
                 stars/license GEV gate. DEFAULT FALSE: only the own-repo indexer
                 sets it True. A trusted source still requires Gate-D approval,
                 still content-hash dedups, still seals a proof, and rig-secrets
                 is still HARD-BLOCKED upstream in the indexer. shadcn/github keep
                 the full external gate (trusted=False) — trust is never global.
    """
    name: str
    scraper: ScraperFn
    artifact_fn: ArtifactFn
    enabled: bool = True
    trusted: bool = False


def _would_promote(
    artifact: dict[str, Any],
    *,
    approval: Optional[str],
    mission_id: str,
    llm: Optional[CompleteFn],
    trusted: bool = False,
) -> bool:
    """Dry-run gate check: would this candidate PROMOTE? No DB writes.

    Computes the SAME gates promotion.evaluate_and_promote enforces — purely from
    the artifact + injected llm. This is a read-only mirror of the real gate logic,
    not a second bar: it reuses gev.score_candidate, gev.evaluate_doctrine, the
    shared promotion.PROMOTION_THRESHOLD, and promotion.required_approval.

    When ``trusted`` (own-repo internal source), the external stars/license and
    score gates are bypassed and the doctrine BLOCK is treated as PASS — EXACTLY
    mirroring promotion.evaluate_and_promote(trusted=True). The Gate-D approval is
    ALWAYS required; trust is never a Gate-D bypass.
    """
    sc = gev.score_candidate(artifact)
    if not trusted:
        if not sc["license_ok"]:
            return False
        if sc["score"] < promotion.PROMOTION_THRESHOLD:
            return False
        verdict = gev.evaluate_doctrine(artifact, llm=llm)
        if verdict["verdict"] != gev.VERDICT_PASS:
            return False
    # Gate-D is enforced for trusted and untrusted sources alike.
    return bool(approval) and approval == promotion.required_approval(mission_id)


def _fill_one_dry(src: FillSource, *, approval, mission_id, llm) -> dict[str, Any]:
    """Dry-run ONE source: scrape + score, write NOTHING, report would_*."""
    records = list(src.scraper() or [])
    would_promote = 0
    for rec in records:
        artifact = src.artifact_fn(rec)
        if _would_promote(artifact, approval=approval, mission_id=mission_id,
                          llm=llm, trusted=src.trusted):
            would_promote += 1
    return {
        "status": "dry_run",
        "seen": len(records),
        "would_stage": len(records),   # every scraped record would stage
        "would_promote": would_promote,
    }


def _fill_one_live(
    src: FillSource,
    conn,
    *,
    approval,
    mission_id,
    llm,
    now_fn,
    kill_switch_check,
    cost_cap,
    cost_per_item,
) -> dict[str, Any]:
    """Live-fill ONE source through the real p3 job_runner (stages + promotes)."""
    result = job_runner.run_source(
        src.name,
        conn,
        scraper=src.scraper,
        artifact_fn=src.artifact_fn,
        mission_id=mission_id,
        approval=approval,
        kill_switch_check=kill_switch_check,
        cost_cap=cost_cap,
        cost_per_item=cost_per_item,
        now_fn=now_fn,
        llm=llm,
        trusted=src.trusted,
    )
    return {
        "status": result["status"],
        "run_id": result["run_id"],
        "seen": result["items_seen"],
        "staged": result["items_staged"],
        "promoted": result["items_promoted"],
        "cost_spent": result["cost_spent"],
    }


def fill(
    sources: list[FillSource],
    conn,
    *,
    mission_id: str = "",
    approval: Optional[str] = None,
    dry_run: bool = False,
    only: Optional[str] = None,
    kill_switch_check: Callable[[], bool] = lambda: False,
    cost_cap: Optional[float] = None,
    cost_per_item: float = job_runner.DEFAULT_COST_PER_ITEM,
    llm: Optional[CompleteFn] = None,
    now_fn: NowFn = None,  # type: ignore[assignment]
) -> dict[str, Any]:
    """Fill the corpus from the given sources. The orchestrator entry point.

    Per ENABLED (and, if `only` is set, requested) source it runs the full
    scrape->stage->score->promote pipeline (or, under dry_run, scores without
    writing) and aggregates the result.

    Returns:
        {"dry_run": bool,
         "sources": {name: per-source result},
         "totals": {"staged"/"would_stage", "promoted"/"would_promote", "seen"},
         "promotion_rate": float,   # HEADLINE metric (DB read-back when live)
         "skipped": [names not run, with reason]}

    `only` filters to a single source name; disabled sources are skipped. A skipped
    source is recorded under "skipped" (named, never silently dropped).
    """
    out_sources: dict[str, Any] = {}
    skipped: list[dict[str, str]] = []

    for src in sources:
        if only is not None and src.name != only:
            skipped.append({"source": src.name, "reason": "filtered_out"})
            continue
        if not src.enabled:
            skipped.append({"source": src.name, "reason": "disabled"})
            continue

        if dry_run:
            out_sources[src.name] = _fill_one_dry(
                src, approval=approval, mission_id=mission_id, llm=llm,
            )
        else:
            out_sources[src.name] = _fill_one_live(
                src, conn,
                approval=approval, mission_id=mission_id, llm=llm, now_fn=now_fn,
                kill_switch_check=kill_switch_check,
                cost_cap=cost_cap, cost_per_item=cost_per_item,
            )

    # Aggregate totals (the keys differ between dry-run and live so each report is
    # honest about what it measured: would_* for a rehearsal, real counts live).
    if dry_run:
        totals = {
            "seen": sum(s.get("seen", 0) for s in out_sources.values()),
            "would_stage": sum(s.get("would_stage", 0) for s in out_sources.values()),
            "would_promote": sum(s.get("would_promote", 0) for s in out_sources.values()),
        }
        # The rehearsal rate: would_promote / would_stage (no DB to read back).
        ws = totals["would_stage"]
        rate = round(totals["would_promote"] / ws, 6) if ws > 0 else 0.0
    else:
        totals = {
            "seen": sum(s.get("seen", 0) for s in out_sources.values()),
            "staged": sum(s.get("staged", 0) for s in out_sources.values()),
            "promoted": sum(s.get("promoted", 0) for s in out_sources.values()),
        }
        # Headline promotion_rate is read back from the DB lifecycle (the truth),
        # not summed from loop counters — reuse the one telemetry computation.
        breakdown = telemetry.status_breakdown(conn)
        rate = round(telemetry.promotion_rate(breakdown), 6)

    return {
        "dry_run": dry_run,
        "sources": out_sources,
        "totals": totals,
        "promotion_rate": rate,
        "skipped": skipped,
    }


# ── CLI adapters: build FillSources from the real scraper registry ───────────

def artifact_from_record(rec: Any) -> dict[str, Any]:
    """Map a PatternRecord to the artifact dict the GEV scorer reads.

    Conservative defaults: fields the scraper does not carry (tests_exist,
    readme_quality, recency_days, dedup_distance) default LOW so an unenriched
    record does not float to promotion on metadata alone — it must earn its score.
    license + stars come straight from the record.
    """
    return {
        "source_url": getattr(rec, "source_url", "") or "",
        "domain": getattr(rec, "domain", ""),
        "archetype": getattr(rec, "archetype", ""),
        "keywords": list(getattr(rec, "keywords", []) or []),
        "license": getattr(rec, "license", "") or "",
        "stars": int(getattr(rec, "stars", 0) or 0),
        "tests_exist": False,
        "readme_quality": 0.0,
        "recency_days": None,
        "dedup_distance": 0.0,
        "content": getattr(rec, "content", "") or "",
    }


def _enabled_sources(conn) -> set[str]:
    """The set of corpus_sources.name where enabled=TRUE. Empty when unavailable.

    A freshly-migrated DB has every source DISABLED, so this returns an empty set
    until a human enables one — fill then runs NOTHING, which is the safe default.
    """
    if conn is None:
        return set()
    try:
        cur = conn.cursor()
        cur.execute("SELECT name FROM corpus_sources WHERE enabled = TRUE")
        rows = cur.fetchall() or []
    except Exception as exc:
        logger.debug("fill._enabled_sources: %s", exc)
        return set()
    return {str(r[0]) for r in rows if r and r[0] is not None}


def cli_sources(conn, *, archetypes=None, repos=None, agent_roots=None) -> list[FillSource]:
    """Build FillSources from the real scraper registry, honoring corpus_sources.

    Each source's scraper is the registry's offline-safe scrape function; the
    artifact_fn is the conservative default builder. `enabled` is read from
    corpus_sources (DISABLED by default), so the live fill only touches sources a
    human has explicitly turned on. Heavy scrapers are lazily imported.

    `agent_roots` is the agent-indexer spec (``name=path,...``) — Mike's agent
    FLEET (agent cards, squad classes, workflow defs). When omitted the indexer
    falls back to existence-checked default fleet roots.
    """
    enabled = _enabled_sources(conn)
    out: list[FillSource] = []

    def _shadcn():
        from ..scrapers.shadcn import scrape_all
        return scrape_all()

    def _github():
        from ..scrapers.github import scrape_all
        return scrape_all(archetypes=archetypes or None)

    def _indexer():
        """Index Mike's OWN local clones via the real repo_indexer.

        Offline-safe by construction: no network, read-only on the clones, and the
        rig-secrets / RIG-Vault HARD-BLOCK fires inside the indexer BEFORE any file
        is read. Repos come from the explicit `repos` spec (name=path,...) or, when
        none is given, auto-discovery of your own org's clones under $HOME. Returns
        [] when there is nothing to index (the safe default).
        """
        from ..scrapers.registry import parse_repo_specs, auto_discover_repos
        from ..scrapers.repo_indexer import index_repos
        import os as _os
        if repos:
            pairs = parse_repo_specs(repos)[0]
        else:
            pairs = auto_discover_repos(_os.path.expanduser("~"))
        return index_repos(pairs)

    def _agents():
        """Index Mike's OWN agent/workflow/persona DEFINITIONS via agent_indexer.

        Offline-safe by construction: no network, read-only on the roots, and the
        rig-secrets / RIG-Vault HARD-BLOCK fires inside the indexer BEFORE any file
        is read (per-root name+path AND per-file path). Roots come from the explicit
        `agent_roots` spec (name=path,...) or, when none is given, existence-checked
        default fleet roots. Captures agent cards / squad classes / workflow defs —
        NOT .tsx UI (that is the SEPARATE 'indexer' source). Returns [] when there
        is nothing to index (the safe default).
        """
        from ..scrapers.registry import parse_repo_specs
        from ..scrapers.agent_indexer import index_agent_roots, default_agent_roots
        if agent_roots:
            pairs = parse_repo_specs(agent_roots)[0]
        else:
            pairs = default_agent_roots()
        return index_agent_roots(pairs)

    out.append(FillSource("shadcn", _shadcn, artifact_from_record,
                          enabled="shadcn" in enabled))
    out.append(FillSource("github", _github, artifact_from_record,
                          enabled="github" in enabled))
    # The own-repo indexer is TRUSTED: its records are Mike's vetted internal work,
    # promoted without the external stars/license gate. rig-secrets stays blocked
    # upstream; Gate-D + content-hash dedup + proof sealing all still apply.
    out.append(FillSource("indexer", _indexer, artifact_from_record,
                          enabled="indexer" in enabled, trusted=True))
    # The agent indexer is ALSO TRUSTED — same reasoning: Mike's vetted internal
    # agent/workflow definitions, promoted without the external gate, rig-secrets
    # HARD-BLOCKED upstream, Gate-D + dedup + proof all still enforced.
    out.append(FillSource("agents", _agents, artifact_from_record,
                          enabled="agents" in enabled, trusted=True))
    return out


__all__ = ["FillSource", "fill", "artifact_from_record", "cli_sources"]
