"""Sentinel PR scout — no-app auto-trigger.

Lists open PRs via the `gh` CLI (the operator's existing auth — grants nothing new)
and enqueues a Sentinel run for any PR that hasn't been QA'd at its current version.
The poll daemon (rig_ops.sentinel.poller) then claims + runs them. This replaces a
GitHub App / webhook: no app to install, no inbound exposure, no permission grant.

    python -m rig_ops.sentinel.scout --once              # enqueue new/updated open PRs
    python -m rig_ops.sentinel.scout --once --dry-run     # show what WOULD enqueue, no writes
    python -m rig_ops.sentinel.scout --once --owner <login>

Creds: loads SENTINEL_SUPABASE_* from ~/.hermes/.env (same as the poller).
Runs under launchd on an interval (deploy/launchd/com.rig.sentinel-scout.plist).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime
from typing import Any, Optional
from urllib.parse import quote

from rig_ops.sentinel.poller import Supa, _load_dotenv, _env, DEFAULT_SUPABASE_URL


def _iso(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def _gh_login() -> Optional[str]:
    try:
        p = subprocess.run(["gh", "api", "user", "-q", ".login"], capture_output=True, text=True, timeout=30)
        return p.stdout.strip() or None if p.returncode == 0 else None
    except Exception:
        return None


def list_open_prs(owner: str) -> list[dict[str, Any]]:
    """Enumerate the owner's (non-fork, non-archived) repos via `gh repo list`,
    then `gh pr list` per repo. Reliable for private repos (operator's gh auth),
    unlike `gh search prs` which needs search-indexed/public repos."""
    try:
        rp = subprocess.run(["gh", "repo", "list", owner, "--limit", "400",
                             "--json", "nameWithOwner,isArchived,pushedAt"],
                            capture_output=True, text=True, timeout=120)
    except Exception as e:  # noqa: BLE001
        sys.stderr.write(f"[scout] gh repo list error: {e}\n")
        return []
    if rp.returncode != 0:
        sys.stderr.write(f"[scout] gh repo list failed: {rp.stderr[:300]}\n")
        return []
    try:
        all_repos = json.loads(rp.stdout or "[]")
    except Exception:
        return []

    # only check non-archived repos pushed within the recency window (open PRs live
    # on active repos) — avoids N gh calls across stale repos. Logged, not silent.
    recency_days = int(os.environ.get("SENTINEL_SCOUT_RECENCY_DAYS", "120"))
    from datetime import timedelta, timezone
    cutoff = datetime.now(timezone.utc) - timedelta(days=recency_days)
    repos, skipped = [], 0
    for r in all_repos:
        if r.get("isArchived"):
            skipped += 1
            continue
        pushed = _iso(r.get("pushedAt"))
        if pushed and pushed < cutoff:
            skipped += 1
            continue
        repos.append(r["nameWithOwner"])
    print(f"[scout] {len(all_repos)} repos; checking {len(repos)} active (skipped {skipped} archived/stale >{recency_days}d)")

    prs: list[dict[str, Any]] = []
    for repo in repos:
        try:
            pp = subprocess.run(["gh", "pr", "list", "-R", repo, "--state", "open", "--limit", "100",
                                 "--json", "number,title,url,updatedAt"],
                                capture_output=True, text=True, timeout=60)
        except Exception:
            continue
        if pp.returncode != 0:
            continue
        try:
            for pr in json.loads(pp.stdout or "[]"):
                pr["repository"] = {"nameWithOwner": repo}
                prs.append(pr)
        except Exception:
            continue
    return prs


def _repo_of(pr: dict[str, Any]) -> str:
    r = pr.get("repository") or {}
    return r.get("nameWithOwner") or r.get("name") or "unknown"


def should_enqueue(supa: Supa, target: str, pr_updated: str) -> bool:
    t = quote(target, safe="")
    # skip if a run is already queued or running for this PR
    active = supa.select("sentinel_run_state", f"target=eq.{t}&status=in.(queued,running)&select=run_id&limit=1")
    if active:
        return False
    # skip if we already QA'd this PR at/after its current version
    hist = supa.select("sentinel_run_history", f"target=eq.{t}&order=created_at.desc&limit=1&select=created_at")
    if hist:
        last, upd = _iso(hist[0].get("created_at")), _iso(pr_updated)
        if last and upd and last >= upd:
            return False
    return True


def main(argv: Optional[list[str]] = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    dry = "--dry-run" in argv
    owner = None
    if "--owner" in argv:
        i = argv.index("--owner")
        owner = argv[i + 1] if i + 1 < len(argv) else None
    owner = owner or os.environ.get("SENTINEL_GH_OWNER") or _gh_login() or "rodgemd1-lgtm"

    _load_dotenv()
    supa = Supa(_env("SUPABASE_URL", DEFAULT_SUPABASE_URL), _env("SUPABASE_SERVICE_ROLE_KEY", required=True))

    # SAFETY GUARDRAILS — never flood a live daemon:
    #   MAX_ENQUEUE  per-invocation cap on new runs (default 3). Backlog drips, not floods.
    #   SINCE        ignore PRs updated before this ISO time (e.g. set to "now" to skip a backlog).
    max_enq = int(os.environ.get("SENTINEL_SCOUT_MAX_ENQUEUE", "3"))
    since = _iso(os.environ.get("SENTINEL_SCOUT_SINCE"))

    prs = list_open_prs(owner)
    print(f"[scout] {len(prs)} open PR(s) for owner={owner}"
          f"{' (DRY-RUN — no writes)' if dry else f' | cap={max_enq}/cycle'}"
          f"{f' | since={since.isoformat()}' if since else ''}")
    enq = deferred = stale = 0
    for pr in prs:
        repo, num, upd = _repo_of(pr), pr.get("number"), pr.get("updatedAt", "")
        if not num:
            continue
        target = f"pr:{repo}#{num}"
        if since and _iso(upd) and _iso(upd) < since:
            stale += 1
            continue
        if not should_enqueue(supa, target, upd):
            continue
        if dry:
            print(f"[scout] WOULD enqueue {target} — {str(pr.get('title',''))[:60]}")
            enq += 1
            continue
        if enq >= max_enq:
            deferred += 1
            continue  # respect the per-cycle cap; picked up next cycle
        goal = f"Prove {target} does not regress impacted user flows"
        done = "every impacted flow passes with a proof artifact and zero assertion-guard violations"
        intent = supa.insert("sentinel_intent", {"target": target, "goal": goal, "done_test": done})
        gid = intent[0]["goal_id"] if isinstance(intent, list) and intent else None
        supa.insert("sentinel_run_state", {"target": target, "goal_id": gid, "phase": "intake", "status": "queued"})
        print(f"[scout] enqueued {target} — {str(pr.get('title',''))[:60]}")
        enq += 1
    tail = f" | deferred {deferred} (over cap {max_enq})" if deferred else ""
    tail += f" | {stale} below --since cutoff" if stale else ""
    print(f"[scout] done — {'would enqueue' if dry else 'enqueued'} {enq} run(s){tail}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
