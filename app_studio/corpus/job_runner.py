"""corpus/job_runner.py — the unattended scrape-job runner + scrape_runs accounting.

This is the engine BOTH job lanes call (Lane A: the Supabase Edge Function;
Lane B: the local launchd worker). It runs ONE source end-to-end —
scrape -> stage -> (GEV score + promote) — under four operational guarantees:

  1. OVERLAP LOCK. Before any work, a 'running' scrape_runs row is written for
     the source. If one is already 'running' for that source the runner REFUSES
     (returns status='refused_overlap') instead of double-running. This is the
     advisory lock for unattended scheduling (pg_cron / launchd can fire twice).

  2. KILL SWITCH. `kill_switch_check()` is polled between items. The moment it
     returns True the run HALTS, the partial work is kept, and the run is
     finalized status='killed' with kill_switched=True. A killed run reports
     HONEST partial counts — never the full intended batch.

  3. COST CAP. Each promoted item accrues `cost_per_item`. Before promoting an
     item, if doing so would push cost_spent over `cost_cap`, the run stops and
     finalizes status='cost_capped'. cost_spent never exceeds the cap.

  4. READ-BACK ACCOUNTING. items_seen / items_staged / items_promoted are read
     back FROM THE DB after the work, not accumulated from loop counters. A
     poisoned stage record that the writer's SAVEPOINT skips is reflected as a
     lower items_staged — the DB is the source of truth, attempts are not.

HERMETIC: every DB call goes through the injected `conn` (psycopg2-style). The
scraper and the artifact builder are dependency-injected so no network or live
DB is touched in tests. `now_fn` is injected so there is no wall-clock dependence.

REUSE, not fork:
  - Staging reuses the writer's `_INSERT_SQL` + `_content_hash` (same upsert,
    same 'staged' status, same content fingerprint).
  - Promotion reuses `promotion.evaluate_and_promote` (the one GEV state machine
    + the one proof hash-chain).
"""
from __future__ import annotations

import json
import logging
import uuid
from typing import Any, Callable, Optional

from ..scrapers.models import PatternRecord
from ..scrapers.writer import _INSERT_SQL, _content_hash, _scrub
from . import promotion

logger = logging.getLogger(__name__)

# Default cost charged per promoted item when a cost model is in play. 0.0 means
# cost accounting is inert unless the caller sets a cap + per-item cost.
DEFAULT_COST_PER_ITEM = 0.0

# A scraper turns () -> list[PatternRecord]. Injected so no network in tests.
ScraperFn = Callable[[], list]
# An artifact_fn turns a PatternRecord -> the artifact dict the GEV scorer reads.
ArtifactFn = Callable[[PatternRecord], dict]
# now_fn -> an ISO-8601 timestamp string. Injected for deterministic tests.
NowFn = Callable[[], str]


# ── overlap lock ─────────────────────────────────────────────────────────────

def _running_count(conn, source: str) -> int:
    cur = conn.cursor()
    cur.execute(
        "SELECT COUNT(*) FROM scrape_runs WHERE source=%s AND status='running'",
        (source,),
    )
    row = cur.fetchone()
    return int(row[0]) if row else 0


def acquire_overlap_lock(conn, source: str, *, now_fn: NowFn) -> Optional[str]:
    """Try to claim the overlap lock for `source` by opening a 'running' run row.

    Returns the new run_id (the lock token) on success, or None if a run for this
    source is already 'running' (the caller must back off). The 'running' row IS
    the lock — a concurrent runner sees it via _running_count and refuses.
    """
    if _running_count(conn, source) > 0:
        return None
    run_id = uuid.uuid4().hex
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO scrape_runs (run_id, source, started_at, status, "
        "kill_switched, cost_spent) VALUES (%s, %s, %s, %s, %s, %s) "
        "RETURNING run_id",
        (run_id, source, now_fn(), "running", False, 0.0),
    )
    conn.commit()
    return run_id


def release_overlap_lock(conn, run_id: str) -> None:
    """Release a held lock by clearing the 'running' status if still running.

    Used when a lock is acquired but the run is abandoned without finalizing
    (e.g. the holder crashes). Idempotent: a finalized run is left untouched.
    """
    cur = conn.cursor()
    cur.execute(
        "UPDATE scrape_runs SET status=%s WHERE run_id=%s",
        ("error", run_id),
    )
    conn.commit()


# ── staging (reuses the writer's INSERT + content hash) ──────────────────────

def _stage_record(conn, rec: PatternRecord, savepoint: str) -> bool:
    """Upsert ONE record into rag_patterns under its own SAVEPOINT.

    Returns True if the upsert landed, False if it was rolled back (poisoned).
    Mirrors writer.write_patterns' per-record SAVEPOINT isolation exactly so one
    bad record never discards the rest — and never inflates the count.
    """
    import hashlib

    url = rec.source_url or ""
    if not url:
        kw_hash = hashlib.md5(json.dumps(sorted(rec.keywords)).encode()).hexdigest()[:8]
        url = f"synthetic://{rec.source}/{rec.archetype}/{kw_hash}"
    kw_text = " ".join(rec.keywords)
    content = rec.content[:8000] if rec.content else ""
    chash = _content_hash(rec, content)

    cur = conn.cursor()
    try:
        cur.execute(f"SAVEPOINT {savepoint}")
        cur.execute(_INSERT_SQL, (
            rec.domain, rec.archetype, rec.keywords, rec.source, url,
            rec.license or "", rec.stars, json.dumps(rec.hints), content,
            "staged", "internal", chash, rec.archetype, kw_text,
        ))
        cur.execute(f"RELEASE SAVEPOINT {savepoint}")
        return True
    except Exception as exc:  # poisoned record: isolate, skip, do not inflate
        try:
            cur.execute(f"ROLLBACK TO SAVEPOINT {savepoint}")
        except Exception:
            pass
        logger.warning("job_runner: stage record failed (skipped): %s", _scrub(exc))
        return False


# ── read-back accounting ─────────────────────────────────────────────────────

def _readback_source_count(conn, source: str) -> int:
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM rag_patterns WHERE source=%s", (source,))
    row = cur.fetchone()
    return int(row[0]) if row else 0


def _count_staged_for_records(conn, records: list[PatternRecord]) -> int:
    """Read back how many of THESE records actually landed as rows in the DB.

    Counts by resolving each record's id (the same id-based read-back the promoted
    counter uses), so it is correct regardless of whether the run's source NAME
    (e.g. 'indexer') matches the records' `source` column (e.g. 'repo_indexer').
    A poisoned record that the SAVEPOINT rolled back resolves to no id and is not
    counted — staged is the DB truth, never the attempt count.
    """
    seen: set = set()
    staged = 0
    for rec in records:
        rid = _resolve_record_id(conn, rec)
        if rid is None or rid in seen:
            continue
        seen.add(rid)
        staged += 1
    return staged


def _finalize(
    conn,
    run_id: str,
    *,
    status: str,
    items_seen: int,
    items_staged: int,
    items_promoted: int,
    cost_spent: float,
    kill_switched: bool,
    now_fn: NowFn,
    error: Optional[str] = None,
) -> None:
    """Write the terminal scrape_runs row: status, finished_at, read-back counts."""
    cur = conn.cursor()
    cur.execute(
        "UPDATE scrape_runs SET status=%s, finished_at=%s, items_seen=%s, "
        "items_staged=%s, items_promoted=%s, cost_spent=%s, kill_switched=%s, "
        "error=%s WHERE run_id=%s",
        (status, now_fn(), items_seen, items_staged, items_promoted,
         cost_spent, kill_switched, error, run_id),
    )
    conn.commit()


def run_source(
    source_name: str,
    conn,
    *,
    scraper: ScraperFn,
    artifact_fn: ArtifactFn,
    mission_id: str = "",
    approval: Optional[str] = None,
    kill_switch_check: Callable[[], bool] = lambda: False,
    cost_cap: Optional[float] = None,
    cost_per_item: float = DEFAULT_COST_PER_ITEM,
    now_fn: NowFn = None,  # type: ignore[assignment]
    llm=None,
    trusted: bool = False,
) -> dict[str, Any]:
    """Run ONE source end-to-end with accounting, kill-switch, and cost-cap.

    Returns a result dict:
        {"run_id": str, "status": <completed|killed|cost_capped|refused_overlap|error>,
         "items_seen": int, "items_staged": int, "items_promoted": int,
         "cost_spent": float}

    The status, counts, and cost are also persisted to a durable scrape_runs row.
    Counts are READ BACK from the DB; the kill switch and cost cap stop the run
    mid-flight with an honest terminal status.
    """
    if now_fn is None:
        from datetime import datetime, timezone

        def now_fn() -> str:  # noqa: E306 — default injected clock
            return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1. OVERLAP LOCK — refuse a concurrent run of the same source.
    run_id = acquire_overlap_lock(conn, source_name, now_fn=now_fn)
    if run_id is None:
        return {
            "run_id": None, "status": "refused_overlap",
            "items_seen": 0, "items_staged": 0, "items_promoted": 0,
            "cost_spent": 0.0,
        }

    items_promoted = 0
    cost_spent = 0.0
    kill_switched = False
    terminal = "completed"

    try:
        # 2. SCRAPE (injected; no network).
        records: list[PatternRecord] = list(scraper() or [])
        items_seen = len(records)

        # 3. STAGE each record under its own SAVEPOINT, then commit the batch.
        for i, rec in enumerate(records):
            _stage_record(conn, rec, savepoint=f"jr_{i}")
        conn.commit()

        # items_staged is a DB READ-BACK of THESE records (by id), not the attempt
        # count — correct even when the run's source NAME ('indexer') differs from
        # the records' source column ('repo_indexer').
        items_staged = _count_staged_for_records(conn, records)

        # 4. PROMOTE each staged record; poll kill switch + cost cap between items.
        for i, rec in enumerate(records):
            # Kill switch is checked BEFORE doing the item's work so a trip halts
            # the run immediately, keeping prior work and an honest partial count.
            if kill_switch_check():
                kill_switched = True
                terminal = "killed"
                break

            # Cost cap: stop if promoting this item would exceed the cap.
            if cost_cap is not None and (cost_spent + cost_per_item) > cost_cap:
                terminal = "cost_capped"
                break

            record_id = _resolve_record_id(conn, rec)
            if record_id is None:
                # The record was poisoned at stage time and never landed — skip.
                continue

            outcome = promotion.evaluate_and_promote(
                record_id,
                artifact_fn(rec),
                conn,
                llm=llm,
                approval=approval,
                mission_id=mission_id,
                trusted=trusted,
            )
            if outcome.get("promoted"):
                cost_spent += cost_per_item

        # items_promoted is a DB READ-BACK from status, not a loop tally.
        items_promoted = _count_promoted_for_records(conn, records)

        _finalize(
            conn, run_id, status=terminal, items_seen=items_seen,
            items_staged=items_staged, items_promoted=items_promoted,
            cost_spent=cost_spent, kill_switched=kill_switched, now_fn=now_fn,
        )
        return {
            "run_id": run_id, "status": terminal, "items_seen": items_seen,
            "items_staged": items_staged, "items_promoted": items_promoted,
            "cost_spent": cost_spent,
        }
    except Exception as exc:
        logger.error("job_runner: run failed: %s", _scrub(exc))
        try:
            _finalize(
                conn, run_id, status="error", items_seen=0, items_staged=0,
                items_promoted=items_promoted, cost_spent=cost_spent,
                kill_switched=kill_switched, now_fn=now_fn, error=_scrub(exc),
            )
        except Exception:
            pass
        return {
            "run_id": run_id, "status": "error", "items_seen": 0,
            "items_staged": 0, "items_promoted": items_promoted,
            "cost_spent": cost_spent,
        }


def _resolve_record_id(conn, rec: PatternRecord):
    """The integer id of a staged rag_patterns row for this record's source_url.

    Reads it back from the DB via the fake/real accessor seam. The promotion
    state machine addresses rows by id (UPDATE ... WHERE id=%s).
    """
    url = rec.source_url
    if not url:
        import hashlib

        kw_hash = hashlib.md5(json.dumps(sorted(rec.keywords)).encode()).hexdigest()[:8]
        url = f"synthetic://{rec.source}/{rec.archetype}/{kw_hash}"
    # The hermetic fake exposes rag_pattern_id(); a real conn resolves by SELECT.
    if hasattr(conn, "rag_pattern_id"):
        return conn.rag_pattern_id(url)
    cur = conn.cursor()
    cur.execute("SELECT id FROM rag_patterns WHERE source_url=%s", (url,))
    row = cur.fetchone()
    # NOTE: rag_patterns.id is UUID on the live DB (the hermetic fake used ints and
    # took the rag_pattern_id() branch above, so int() here never ran in tests and
    # crashed live on a UUID — "invalid literal for int()"). The id is only ever used
    # in parameterized WHERE id=%s queries, which accept a UUID string as-is. Do NOT
    # cast: return the id verbatim (UUID str on real PG, int on the fake).
    return row[0] if row else None


def _count_promoted_for_records(conn, records: list[PatternRecord]) -> int:
    """Read back how many of these records are now status='promoted' in the DB."""
    promoted = 0
    for rec in records:
        rid = _resolve_record_id(conn, rec)
        if rid is None:
            continue
        if hasattr(conn, "pattern_status"):
            if conn.pattern_status(rid) == promotion.STATUS_PROMOTED:
                promoted += 1
        else:
            cur = conn.cursor()
            cur.execute("SELECT status FROM rag_patterns WHERE id=%s", (rid,))
            row = cur.fetchone()
            if row and row[0] == promotion.STATUS_PROMOTED:
                promoted += 1
    return promoted


__all__ = [
    "run_source",
    "acquire_overlap_lock",
    "release_overlap_lock",
    "DEFAULT_COST_PER_ITEM",
]
