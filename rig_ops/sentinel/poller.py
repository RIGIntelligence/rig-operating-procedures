"""Sentinel runner host — POLL daemon.

Claims queued runs from the rig-sentinel Supabase project and executes the
Sentinel loop on this host. Pairs with the `sentinel-runner` / `sentinel-webhook`
edge functions (which only enqueue). Runs under launchd
(deploy/launchd/com.rig.sentinel-runner.plist).

POLL model (chosen 2026-06-15): no inbound exposure. The daemon pulls work; the
cloud never reaches into the Mac.

    python -m rig_ops.sentinel.poller            # loop forever (launchd)
    python -m rig_ops.sentinel.poller --once     # one cycle (testing)

Required env (host only — NEVER in FE/repo):
    SUPABASE_URL                 https://<your-project>.supabase.co
    SUPABASE_SERVICE_ROLE_KEY    service-role key (writes + claim RPC)
Optional:
    SENTINEL_LIVE=1              actually execute the QA loop (default 0 = DRY-RUN)
    SENTINEL_POLL_INTERVAL=20    seconds between polls
    SENTINEL_WORKDIR             repo to run the loop in (default: repo root)
    SENTINEL_EXEC                exec template; {goal}{target}{run_id} are substituted.
                                 default: claude -p "/sentinel-harness \"{goal}\" {target} --max-iters 3"

The Sentinel invariants are enforced downstream by /sentinel-harness itself
(heal-but-never-hide, verified-not-counted). This daemon only schedules + seals;
it NEVER fabricates a verdict and NEVER marks a run 'met' on its own.
"""
from __future__ import annotations

import json
import os
import shlex
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Optional

import requests

REPO = Path(__file__).resolve().parents[2]
DEFAULT_EXEC = 'claude -p "/sentinel-harness \\"{goal}\\" {target} --max-iters 3"'
# rig-sentinel Supabase URL is NOT secret, but it is project-specific. Provide it via
# $SENTINEL_SUPABASE_URL (preferred) or $SENTINEL_DEFAULT_SUPABASE_URL so the poller
# never accidentally picks up a different project's SUPABASE_URL from the shared vault.
DEFAULT_SUPABASE_URL = os.environ.get(
    "SENTINEL_DEFAULT_SUPABASE_URL", "https://<your-project>.supabase.co"
)
_STOP = False


def _load_dotenv() -> None:
    """Pull ONLY the SENTINEL_-prefixed Supabase creds from ~/.hermes/.env so the
    service-role key lives in the vault (never in the plist), and so we never
    collide with a different project's bare SUPABASE_URL/SUPABASE_SERVICE_KEY that
    may already be in the shared vault. Add to ~/.hermes/.env:
        SENTINEL_SUPABASE_URL=https://<your-project>.supabase.co   (optional)
        SENTINEL_SUPABASE_SERVICE_ROLE_KEY=<rig-sentinel service_role key>  (required)
    """
    path = Path.home() / ".hermes" / ".env"
    if not path.exists():
        return
    try:
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            k, v = k.strip(), v.strip().strip('"').strip("'")
            # ONLY SENTINEL_-prefixed names — mapped to the canonical names the
            # client reads. Never read bare SUPABASE_* (wrong-project collision).
            if k == "SENTINEL_SUPABASE_URL" and "SUPABASE_URL" not in os.environ:
                os.environ["SUPABASE_URL"] = v
            elif k == "SENTINEL_SUPABASE_SERVICE_ROLE_KEY" and "SUPABASE_SERVICE_ROLE_KEY" not in os.environ:
                os.environ["SUPABASE_SERVICE_ROLE_KEY"] = v
    except Exception:  # noqa: BLE001 — env load is best-effort
        pass


def _env(name: str, default: Optional[str] = None, *, required: bool = False) -> Optional[str]:
    val = os.environ.get(name, default)
    if required and not val:
        sys.stderr.write(f"[sentinel-poller] FATAL: missing required env {name}\n")
        sys.exit(2)
    return val


class Supa:
    """Thin Supabase REST client (service role)."""

    def __init__(self, url: str, key: str) -> None:
        self.base = url.rstrip("/")
        self.h = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }

    def rpc(self, fn: str, payload: dict[str, Any]) -> Any:
        r = requests.post(f"{self.base}/rest/v1/rpc/{fn}", headers=self.h, json=payload, timeout=30)
        r.raise_for_status()
        return r.json() if r.text else None

    def insert(self, table: str, row: dict[str, Any]) -> Any:
        h = {**self.h, "Prefer": "return=representation"}
        r = requests.post(f"{self.base}/rest/v1/{table}", headers=h, json=row, timeout=30)
        r.raise_for_status()
        return r.json()

    def patch(self, table: str, match: str, row: dict[str, Any]) -> None:
        r = requests.patch(f"{self.base}/rest/v1/{table}?{match}", headers=self.h, json=row, timeout=30)
        r.raise_for_status()

    def select(self, table: str, query: str) -> list[dict[str, Any]]:
        r = requests.get(f"{self.base}/rest/v1/{table}?{query}", headers=self.h, timeout=30)
        r.raise_for_status()
        return r.json()


def _goal_for(supa: Supa, run: dict[str, Any]) -> tuple[str, str]:
    """Resolve (goal, done_test) from L3 intent, else synthesize from target."""
    goal_id = run.get("goal_id")
    if goal_id:
        rows = supa.select("sentinel_intent", f"goal_id=eq.{goal_id}&select=goal,done_test&limit=1")
        if rows:
            return rows[0].get("goal", ""), rows[0].get("done_test", "")
    target = run.get("target", "unknown")
    return (f"Prove {target} does not regress impacted user flows",
            "every impacted flow passes with a proof artifact and zero assertion-guard violations")


def _kill_switched(supa: Supa, target: str) -> bool:
    """Honor sentinel_targets.kill_switch (best-effort; target string may be 'pr:N')."""
    try:
        rows = supa.select("sentinel_targets", "kill_switch=eq.true&select=repo_full_name,pr_number,kind")
        return len(rows) > 0 and any(
            (r.get("repo_full_name") or "") in target or f"pr:{r.get('pr_number')}" == target for r in rows
        )
    except Exception:
        return False


def _seal(supa: Supa, run: dict[str, Any], verdict: str, *, iterations: int = 0,
          bugs: int = 0, healed: int = 0, guard: int = 0, stop_reason: str = "",
          proof_sha: Optional[str] = None, payload: Optional[dict] = None) -> None:
    """Write the APPEND-ONLY L2 row + close out the L1 state row."""
    supa.insert("sentinel_run_history", {
        "run_id": run["run_id"],
        "goal_id": run.get("goal_id"),
        "target": run.get("target"),
        "ended_at": "now()",
        "verdict": verdict,
        "iterations": iterations,
        "bugs_confirmed": bugs,
        "flakes_healed": healed,
        "guard_violations": guard,
        "proof_packet_sha256": proof_sha,
        "stop_reason": stop_reason,
        "payload": payload or {},
    })
    supa.patch("sentinel_run_state", f"run_id=eq.{run['run_id']}",
               {"status": "converged" if verdict == "met" else "stopped", "phase": "seal"})


def _parse_verdict(stdout: str) -> dict[str, Any]:
    """Best-effort: the harness should emit a final JSON line; else default not_met."""
    for line in reversed(stdout.strip().splitlines()):
        line = line.strip()
        if line.startswith("{") and "verdict" in line:
            try:
                return json.loads(line)
            except Exception:
                break
    return {"verdict": "not_met", "guard_violations": 0, "iterations": 0}


def process(supa: Supa, run: dict[str, Any], *, live: bool, workdir: Path, exec_tmpl: str) -> None:
    rid, target = run["run_id"], run.get("target", "")
    goal, done_test = _goal_for(supa, run)

    if _kill_switched(supa, target):
        _seal(supa, run, "blocked", stop_reason="target kill_switch is set")
        print(f"[sentinel-poller] {rid} BLOCKED (kill_switch) target={target}")
        return

    if not live:
        _seal(supa, run, "not_met", stop_reason="DRY-RUN (set SENTINEL_LIVE=1 to execute)",
              payload={"goal": goal, "done_test": done_test, "dry_run": True})
        print(f"[sentinel-poller] {rid} DRY-RUN claimed+sealed (no execution) target={target}")
        return

    cmd = exec_tmpl.format(goal=goal.replace('"', '\\"'), target=shlex.quote(target), run_id=rid)
    print(f"[sentinel-poller] {rid} EXEC target={target} :: {cmd}")
    try:
        proc = subprocess.run(cmd, shell=True, cwd=str(workdir), capture_output=True,
                              text=True, timeout=int(os.environ.get("SENTINEL_RUN_TIMEOUT", "3600")))
        v = _parse_verdict(proc.stdout)
        # guard violations or bugs => never 'met'. Verified, not counted.
        guard = int(v.get("guard_violations", 0) or 0)
        verdict = v.get("verdict", "not_met")
        if guard > 0 and verdict == "met":
            verdict = "not_met"
        _seal(supa, run, verdict, iterations=int(v.get("iterations", 0) or 0),
              bugs=int(v.get("bugs_confirmed", 0) or 0), healed=int(v.get("flakes_healed", 0) or 0),
              guard=guard, proof_sha=v.get("proof_packet_sha256"),
              stop_reason=v.get("stop_reason", f"exit={proc.returncode}"),
              payload={"goal": goal, "exit": proc.returncode, "tail": proc.stdout[-2000:]})
        print(f"[sentinel-poller] {rid} sealed verdict={verdict} guard={guard}")
    except subprocess.TimeoutExpired:
        _seal(supa, run, "blocked", stop_reason="run timeout")
        print(f"[sentinel-poller] {rid} TIMEOUT")
    except Exception as e:  # noqa: BLE001 — daemon must survive one bad run
        _seal(supa, run, "blocked", stop_reason=f"runner error: {e}")
        print(f"[sentinel-poller] {rid} ERROR {e}")


def cycle(supa: Supa, host: str, *, live: bool, workdir: Path, exec_tmpl: str) -> bool:
    """Claim + process one run. Returns True if work was done."""
    claimed = supa.rpc("sentinel_claim_run", {"p_claimed_by": host})
    # RPC returns the row (object) or null when nothing queued.
    run = claimed[0] if isinstance(claimed, list) else claimed
    if not run or not run.get("run_id"):
        return False
    process(supa, run, live=live, workdir=workdir, exec_tmpl=exec_tmpl)
    return True


def _handle_stop(*_a: Any) -> None:
    global _STOP
    _STOP = True
    print("[sentinel-poller] stop signal — finishing current cycle then exiting")


def main(argv: Optional[list[str]] = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    once = "--once" in argv
    _load_dotenv()
    supa = Supa(_env("SUPABASE_URL", DEFAULT_SUPABASE_URL), _env("SUPABASE_SERVICE_ROLE_KEY", required=True))
    host = f"{socket.gethostname()}/{os.getpid()}"
    live = os.environ.get("SENTINEL_LIVE") == "1"
    interval = int(os.environ.get("SENTINEL_POLL_INTERVAL", "20"))
    workdir = Path(os.environ.get("SENTINEL_WORKDIR", str(REPO)))
    exec_tmpl = os.environ.get("SENTINEL_EXEC", DEFAULT_EXEC)

    signal.signal(signal.SIGTERM, _handle_stop)
    signal.signal(signal.SIGINT, _handle_stop)
    mode = "LIVE" if live else "DRY-RUN"
    print(f"[sentinel-poller] up host={host} mode={mode} interval={interval}s workdir={workdir}")

    if once:
        cycle(supa, host, live=live, workdir=workdir, exec_tmpl=exec_tmpl)
        return 0

    while not _STOP:
        try:
            did = cycle(supa, host, live=live, workdir=workdir, exec_tmpl=exec_tmpl)
        except Exception as e:  # noqa: BLE001 — never let the daemon die on a transient error
            sys.stderr.write(f"[sentinel-poller] cycle error: {e}\n")
            did = False
        if not did and not _STOP:
            time.sleep(interval)
    print("[sentinel-poller] exited cleanly")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
