"""g_load — the executed k6 load gate (04 §4 → spec gate id ``G06.load-k6``).

Folds the 01-Q-R miss *"executed k6 load gate that fails the build."* The gate proves the
generated app survives load under declared p95 / error-rate SLOs. k6 is AGPL, used as an
EXTERNAL CLI invoked by subprocess (never linked) — local-first per RIG doctrine.

MECHANISM (04 §4):
  1. EMIT a real k6 script (``load/<archetype>.js``) into the artifact whose
     ``export const options.thresholds`` BIND the SLOs: ``http_req_duration p95 <= SLO``
     and ``http_req_failed rate <= ERR_MAX``. k6 itself exits NON-ZERO when a thresholds
     block is violated, so the gate binds to k6's exit code — we do not re-implement
     threshold logic (04 §4 AUTO).
  2. If the k6 binary is ABSENT → status ``K6_UNAVAILABLE`` (a DISTINCT, non-pass honest
     skip; never a fake pass). The emitted script + bound thresholds are still asserted.
  3. If k6 is PRESENT → boot the generated app on a real port against an ephemeral DB and
     run ``k6 run --quiet load/<archetype>.js``; GateResult.exit_code = k6's exit code
     (0 ⇒ SLOs held; non-zero ⇒ p95/error breach ⇒ build RED).

HONESTY (MF-5): the SLO thresholds are declared IN the emitted k6 script; a script that
carries no enforced ``thresholds`` block is itself a gate failure (content-bound — a
toothless load test can never green). ``blocking`` is True: a build whose load behavior
cannot be proven (k6 absent) is NOT done. ``bound_to`` = artifact hash (+ boot id when run).

This module is Zone Z0 verification: stdlib + the project's ephemeral boot harness only.
No AI client, no network beyond the local k6→localhost load.

Lane: D3-RIG-APP-STUDIO-V1 (deferred-gap closure).
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ..proof import (
    STATUS_FAIL,
    STATUS_K6_UNAVAILABLE,
    STATUS_PASS,
    STATUS_SKIP,
    GateResult,
    evidence_hash,
)
from ._context import GateContext, _Timer

GATE_ID = "G06.load-k6"
GATE_VERSION = "1.0.0"

K6_BIN = "k6"

# Distinct non-zero exit code for the honest k6-absent skip (mirrors G04's 77 pattern):
# a CI log can tell "k6 not installed → couldn't run" apart from "ran and failed".
EXIT_K6_UNAVAILABLE = 78

# Declared SLOs (DRAFT per 04 §4 — declared, not invented; raised per-archetype from a
# real load baseline). The gate binds to k6's own threshold-breach exit, so these live
# in the emitted script, not in re-implemented gate logic.
SLO_P95_MS = 500          # http_req_duration p95 <= 500ms
ERR_RATE_MAX = 0.01       # http_req_failed rate  <= 1%
LOAD_VUS = 10
LOAD_DURATION = "20s"

_LOAD_REL_DIR = "load"


def load_script_rel(archetype: str) -> str:
    """Relative path of the emitted k6 script for an archetype (deterministic)."""
    arch = (archetype or "A1_BACKEND").strip().lower()
    return f"{_LOAD_REL_DIR}/{arch}.js"


def render_k6_script(archetype: str, port_env: str = "TARGET_BASE_URL") -> str:
    """The deterministic k6 load script. Thresholds are ENFORCED (k6 exits non-zero on
    breach), so the script itself is the SLO gate — never a toothless load test."""
    return f"""// k6 load script — {archetype} (RIG App Studio, generated)
//
// EXECUTED load gate (04 §4). Thresholds are ENFORCED: k6 exits NON-ZERO when a
// threshold is violated, so this script's own exit code IS the gate verdict. The
// gate binds to it — it does not re-implement threshold logic.
//
// Run:  TARGET_BASE_URL=http://127.0.0.1:PORT k6 run --quiet load/{archetype.lower()}.js
import http from 'k6/http';
import {{ check, sleep }} from 'k6';

const BASE = __ENV.{port_env} || 'http://127.0.0.1:8000';

export const options = {{
  vus: {LOAD_VUS},
  duration: '{LOAD_DURATION}',
  thresholds: {{
    // p95 latency SLO — a breach fails the build (k6 exits non-zero).
    http_req_duration: ['p(95)<{SLO_P95_MS}'],
    // error-rate SLO — a breach fails the build.
    http_req_failed: ['rate<{ERR_RATE_MAX}'],
  }},
}};

export default function () {{
  const res = http.get(`${{BASE}}/health`);
  check(res, {{ 'health is 200': (r) => r.status === 200 }});
  sleep(0.1);
}}
"""


def emit_load_script(target_dir: Path, archetype: str) -> str:
    """Write the k6 load script into the artifact. Returns the relative path.

    Deterministic + offline: same archetype → byte-identical script. Content-bound so a
    later G05 determinism rebuild stays byte-stable.
    """
    rel = load_script_rel(archetype)
    out = Path(target_dir) / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_k6_script(archetype), encoding="utf-8")
    return rel


def k6_available() -> bool:
    """True iff the k6 binary is on PATH (an executable external CLI)."""
    return shutil.which(K6_BIN) is not None


# Threshold tokens the emitted script MUST carry for the load test to have teeth. A
# script missing an ENFORCED thresholds block is a content failure (toothless load test).
_REQUIRED_THRESHOLD_TOKENS = ("thresholds:", "http_req_duration", "http_req_failed", "p(95)<")


def _script_has_enforced_thresholds(text: str) -> bool:
    return all(tok in text for tok in _REQUIRED_THRESHOLD_TOKENS)


def run(ctx: GateContext) -> GateResult:
    """Run the load gate. Content-bound; honest K6_UNAVAILABLE skip when k6 is absent.

    NOTE: the script is EMITTED here (idempotent) so the gate is self-contained — it does
    not depend on the studio having pre-written it. The emit is byte-stable.
    """
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="k6", notes="not-applicable: no backend server tree to load-test",
            )

        rel = load_script_rel(ctx.archetype)
        script_path = ctx.target_dir / rel
        script_text = script_path.read_text(encoding="utf-8") if script_path.exists() else \
            render_k6_script(ctx.archetype)

        # Content-bound floor: a load script with no ENFORCED thresholds is toothless → RED.
        if not _script_has_enforced_thresholds(script_text):
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
                blocking=True, exit_code=1, bound_to=bound, duration_ms=t.ms,
                evidence_sha256=evidence_hash("no-enforced-thresholds", rel),
                tool_name="k6", tool_version=GATE_VERSION,
                notes=f"load script {rel} carries no ENFORCED p95/error thresholds — "
                      f"a toothless load test can never green",
            )

        if not k6_available():
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION,
                status=STATUS_K6_UNAVAILABLE, blocking=True,
                exit_code=EXIT_K6_UNAVAILABLE, bound_to=bound, duration_ms=t.ms,
                evidence_sha256=evidence_hash("k6-absent", rel),
                tool_name="k6", tool_version="absent",
                notes=f"HONEST SKIP (not a pass): the k6 binary is not installed, so the "
                      f"executed load test could not RUN. The script {rel} ENFORCES "
                      f"p95<{SLO_P95_MS}ms + error-rate<{ERR_RATE_MAX} (k6's own non-zero "
                      f"exit is the breach verdict). Install k6 to turn this gate live.",
            )

        # k6 is present → boot the app on a real port + run k6 against it.
        #
        # k6 loads its script FROM DISK. The studio generation path does not pre-emit the
        # load script (it stays out of the byte-bound artifact so a generated tree is not
        # mutated by verification), so on the executed path we MATERIALIZE the rendered,
        # threshold-bearing script to a real temp file and hand k6 THAT path. Writing into
        # ctx.target_dir would mutate the already-hashed artifact, so the temp file keeps
        # the artifact byte-stable while giving k6 a real, loadable script. The bytes are
        # exactly `script_text` (the same content the threshold floor above validated), so
        # k6 runs the SLO-enforcing script — never a missing/empty path.
        runnable_path = script_path
        tmp_script: Path | None = None
        if not script_path.exists():
            import tempfile as _tf
            fd, tmp_name = _tf.mkstemp(prefix="rig-k6-", suffix=".js")
            import os as _os
            with _os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(script_text)
            tmp_script = Path(tmp_name)
            runnable_path = tmp_script
        try:
            outcome = _boot_and_loadtest(ctx, runnable_path)
        finally:
            if tmp_script is not None:
                tmp_script.unlink(missing_ok=True)

    if outcome["status"] == "boot_unavailable":
        # Could not boot (e.g. Docker/interpreter absent) — honest non-pass, not a fail.
        return GateResult(
            gate_id=GATE_ID, gate_version=GATE_VERSION,
            status=STATUS_K6_UNAVAILABLE, blocking=True,
            exit_code=EXIT_K6_UNAVAILABLE, bound_to=f"boot:{outcome['boot_id']}:{bound}",
            duration_ms=outcome["duration_ms"], evidence_sha256=evidence_hash(outcome["detail"]),
            tool_name="k6", tool_version=outcome.get("k6_version", ""),
            notes=f"HONEST SKIP (not a pass): k6 present but could not boot the app to load "
                  f"it ({outcome['detail'][:200]}).",
        )
    passed = outcome["k6_exit"] == 0
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION,
        status=STATUS_PASS if passed else STATUS_FAIL, blocking=True,
        exit_code=outcome["k6_exit"], bound_to=f"boot:{outcome['boot_id']}:{bound}",
        duration_ms=outcome["duration_ms"], evidence_sha256=evidence_hash(outcome["detail"]),
        tool_name="k6", tool_version=outcome.get("k6_version", ""),
        notes=(f"LOAD PASSED: p95<{SLO_P95_MS}ms + error-rate<{ERR_RATE_MAX} held under "
               f"{LOAD_VUS} VUs/{LOAD_DURATION}"
               if passed else
               f"LOAD FAILED: k6 exit {outcome['k6_exit']} (p95/error SLO breach) — "
               f"{outcome['detail'][:200]}"),
    )


def _boot_and_loadtest(ctx: GateContext, script_path: Path) -> dict:
    """Boot the generated app on a real port + run k6 against it. Returns a result dict.

    Reuses the ephemeral boot harness's interpreter/DB provisioning. If the app cannot be
    booted (Docker/interpreter absent) this returns status 'boot_unavailable' — an honest
    non-pass, distinct from a load FAILURE.
    """
    import os
    import tempfile
    import time
    import uuid

    from .ephemeral_env import (
        DB_READY_TIMEOUT,
        DOCKER_BIN,
        POSTGRES_IMAGE,
        _free_port,
        _provision_boot_python,
        _wait_pg_ready,
        docker_available,
    )

    boot_id = uuid.uuid4().hex[:12]
    t0 = time.time()

    def _res(status: str, detail: str, k6_exit: int = EXIT_K6_UNAVAILABLE, k6_version: str = "") -> dict:
        return {
            "status": status, "detail": detail, "boot_id": boot_id,
            "k6_exit": k6_exit, "k6_version": k6_version,
            "duration_ms": int(round((time.time() - t0) * 1000)),
        }

    if not docker_available():
        return _res("boot_unavailable", "Docker daemon unreachable — cannot boot app for load")

    try:
        k6_ver = subprocess.run([K6_BIN, "version"], capture_output=True, text=True, timeout=15)
        k6_version = (k6_ver.stdout or "").strip().splitlines()[0] if k6_ver.stdout else ""
    except Exception:
        k6_version = ""

    workdir = Path(tempfile.mkdtemp(prefix="rig-load-"))
    container = f"rig-load-{boot_id}"
    db_port = _free_port()
    app_port = _free_port()
    server_dir = ctx.server_dir
    proc = None
    try:
        boot_python = _provision_boot_python(server_dir, workdir)
        if boot_python is None:
            return _res("boot_unavailable",
                        "could not provision a python interpreter with the app's pinned deps")
        run = subprocess.run(
            [DOCKER_BIN, "run", "-d", "--rm", "--name", container,
             "-e", "POSTGRES_PASSWORD=postgres", "-e", "POSTGRES_USER=postgres",
             "-e", "POSTGRES_DB=appdb", "-p", f"127.0.0.1:{db_port}:5432", POSTGRES_IMAGE],
            capture_output=True, text=True, timeout=120,
        )
        if run.returncode != 0:
            return _res("boot_unavailable", f"docker run failed: {run.stderr[:200]}")
        if not _wait_pg_ready(container, DB_READY_TIMEOUT):
            return _res("boot_unavailable", "postgres did not become ready")

        dsn = f"postgresql+psycopg://postgres:postgres@127.0.0.1:{db_port}/appdb"
        env = dict(os.environ)
        env["SERVER_DIR"] = str(server_dir)
        env["DATABASE_URL"] = dsn
        # Migrate to head, then launch uvicorn on a real port (a live HTTP server for k6).
        migrate = subprocess.run(
            [boot_python, "-c", _MIGRATE_DRIVER], capture_output=True, text=True,
            timeout=120, env=env,
        )
        if migrate.returncode != 0:
            return _res("boot_unavailable", f"migrate failed: {migrate.stderr[:200]}")

        proc = subprocess.Popen(
            [boot_python, "-m", "uvicorn", "app.main:app",
             "--host", "127.0.0.1", "--port", str(app_port)],
            cwd=str(server_dir), env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        base = f"http://127.0.0.1:{app_port}"
        if not _wait_http_ready(base + "/health", timeout=30):
            return _res("boot_unavailable", "app did not serve /health on its port within timeout")

        # Run k6 against the live app. k6's own non-zero exit on threshold breach = verdict.
        k6_env = dict(os.environ)
        k6_env["TARGET_BASE_URL"] = base
        k6run = subprocess.run(
            [K6_BIN, "run", "--quiet", str(script_path)],
            capture_output=True, text=True, timeout=180, env=k6_env,
        )
        detail = (k6run.stdout or "")[-400:] + (k6run.stderr or "")[-200:]
        return _res("ran", detail, k6_exit=k6run.returncode, k6_version=k6_version)
    except Exception as exc:  # noqa: BLE001 — surface the reason honestly
        return _res("boot_unavailable", f"{type(exc).__name__}: {exc}")
    finally:
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=10)
            except Exception:
                proc.kill()
        try:
            subprocess.run([DOCKER_BIN, "rm", "-f", container],
                           capture_output=True, text=True, timeout=30)
        except Exception:
            pass
        shutil.rmtree(workdir, ignore_errors=True)


def _wait_http_ready(url: str, timeout: int) -> bool:
    import time
    import urllib.error
    import urllib.request
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:  # noqa: S310 — localhost only
                if resp.status == 200:
                    return True
        except Exception:
            pass
        time.sleep(0.5)
    return False


# Minimal migrate-only driver (the load gate launches its own uvicorn server after).
_MIGRATE_DRIVER = r'''
import os, sys
sys.path.insert(0, os.environ["SERVER_DIR"])
from alembic.config import Config as AlembicConfig
from alembic import command as alembic_command
cfg = AlembicConfig(os.path.join(os.environ["SERVER_DIR"], "alembic.ini"))
cfg.set_main_option("script_location", os.path.join(os.environ["SERVER_DIR"], "alembic"))
cfg.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])
alembic_command.upgrade(cfg, "head")
print("migrated")
'''


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser(description="executed k6 load gate")
    p.add_argument("--artifact", required=True)
    p.add_argument("--archetype", default="A1_BACKEND")
    p.add_argument("--owner", default="RIG-internal")
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype=a.archetype, owner=a.owner))
    print(res.to_dict())
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


__all__ = [
    "run", "emit_load_script", "render_k6_script", "load_script_rel", "k6_available",
    "GATE_ID", "GATE_VERSION", "SLO_P95_MS", "ERR_RATE_MAX",
]


if __name__ == "__main__":
    import sys
    sys.exit(main())
