#!/usr/bin/env python3
"""scripts/run_local_worker.py — Lane B local-worker entrypoint (the launchd job target).

NOT ACTIVATED BY THIS REPO. This is the program the Lane B launchd descriptor
(deploy/launchd/com.rig.agentforge.localworker.plist) invokes ONCE PER SCHEDULED
TICK. It is never run unattended by any hook/CI here; loading the launchd job is a
manual Gate-D action.

It is a THIN adapter: it resolves the real DB connection + the source's control
row (enabled / kill_switch / cost_cap) and hands off to the ONE engine,
app_studio.corpus.job_runner.run_source — no scrape/stage/promote logic is
duplicated here.

Guarantees it preserves:
  * Reads corpus_sources for the source: a DISABLED source is a no-op tick; a
    kill_switched source never opens a run.
  * Passes kill_switch_check (re-reading corpus_sources.kill_switch live so a
    human flipping it mid-run halts the job) and cost_cap into run_source.
  * Offline-safe: if get_conn() returns None it prints a status and exits 0
    (a tick with no DB is a benign no-op, not a failure).
  * Secrets by reference: JIB_DATABASE_URL comes from the env (optionally sourced
    from RIG_ENV_FILE); nothing is inlined.

Exit code is 0 on a clean/disabled/offline tick and non-zero only on an
unexpected error, so launchd surfaces real failures without flapping on no-ops.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Make `app_studio` importable no matter how launchd (or a human) invokes this:
# running a script BY PATH puts scripts/ on sys.path[0], not the repo root, so
# `import app_studio.db` would fail. WorkingDirectory does NOT add cwd to
# sys.path, so we cannot rely on the plist's WorkingDirectory alone. Put the
# repo root on the path explicitly — same idiom as scripts/ci_process_gate.py
# and scripts/rig_self_audit.py. Idempotent and offline-safe.
_REPO_ROOT = str(Path(__file__).resolve().parent.parent)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)


def _maybe_source_env_file() -> None:
    """Best-effort load of KEY=VALUE lines from RIG_ENV_FILE (secrets by reference).

    The launchd descriptor points RIG_ENV_FILE at a chmod-600 file outside the
    repo. We only set vars that are not already present so the real environment
    always wins. No DSN is ever written by this script.
    """
    path = os.environ.get("RIG_ENV_FILE")
    if not path or not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                key = key.strip()
                if key and key not in os.environ:
                    os.environ[key] = val.strip()
    except OSError:
        # An unreadable env file is a misconfiguration, not a crash — the DB
        # connect below will simply be unavailable and we no-op the tick.
        pass


def _source_control(conn, source: str) -> dict:
    """Read enabled / kill_switch / cost_cap for `source` from corpus_sources.

    Returns {} (treated as disabled) if the row is absent or the query fails, so
    a freshly-migrated DB with no enabled sources runs nothing.
    """
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT enabled, kill_switch, cost_cap FROM corpus_sources WHERE name=%s",
            (source,),
        )
        row = cur.fetchone()
    except Exception:
        return {}
    if not row:
        return {}
    return {"enabled": bool(row[0]), "kill_switch": bool(row[1]), "cost_cap": row[2]}


def _live_kill_switch(conn, source: str):
    """A kill_switch_check that RE-READS corpus_sources.kill_switch each call.

    This is what makes a human flipping the switch mid-run actually halt the job:
    run_source polls this between items.
    """
    def check() -> bool:
        ctrl = _source_control(conn, source)
        return bool(ctrl.get("kill_switch", False))

    return check


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lane B local worker (launchd target)")
    parser.add_argument("--source", default="indexer", help="corpus source name")
    parser.add_argument(
        "--mission-id", default=os.environ.get("RIG_MISSION_ID", ""),
        help="mission id for Gate-D promotion approval",
    )
    args = parser.parse_args(argv)

    _maybe_source_env_file()

    # Lazy imports so importing this module (e.g. for tests) costs nothing and so
    # an offline tick needs no heavy deps.
    from app_studio.db import get_conn
    from app_studio.corpus import job_runner

    conn = get_conn()
    if conn is None:
        print(json.dumps({"status": "offline", "source": args.source}))
        return 0

    try:
        ctrl = _source_control(conn, args.source)
        if not ctrl.get("enabled"):
            print(json.dumps({"status": "skipped", "reason": "disabled", "source": args.source}))
            return 0
        if ctrl.get("kill_switch"):
            print(json.dumps({"status": "skipped", "reason": "kill_switch", "source": args.source}))
            return 0

        # The local-clone scraper + artifact builder are resolved from the
        # registry's indexer path; both are passed in so the engine stays pure.
        from app_studio.scrapers.repo_indexer import index_repos  # noqa: F401  (worker wiring)

        # A real install supplies the repo list + an artifact_fn that maps a
        # PatternRecord to its GEV artifact. Kept as an explicit, overridable
        # hook rather than hardcoded here so the engine remains the only logic.
        approval = os.environ.get("RIG_GATE_D_APPROVAL")  # by reference, never inline

        def _scraper():
            # Placeholder wiring: the installer points this at the real repo list.
            # Returning [] makes an un-configured worker a safe no-op rather than
            # scanning arbitrary paths.
            return []

        def _artifact_fn(rec):
            return {
                "source_url": rec.source_url, "domain": rec.domain,
                "archetype": rec.archetype, "keywords": list(rec.keywords),
                "license": rec.license, "content": rec.content,
            }

        result = job_runner.run_source(
            args.source,
            conn,
            scraper=_scraper,
            artifact_fn=_artifact_fn,
            mission_id=args.mission_id,
            approval=approval,
            kill_switch_check=_live_kill_switch(conn, args.source),
            cost_cap=ctrl.get("cost_cap"),
        )
        print(json.dumps(result))
        return 0
    except Exception as exc:  # surface real failures to launchd, scrubbed
        from app_studio.scrapers.writer import _scrub
        print(json.dumps({"status": "error", "error": _scrub(exc)}), file=sys.stderr)
        return 1
    finally:
        try:
            conn.close()
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
