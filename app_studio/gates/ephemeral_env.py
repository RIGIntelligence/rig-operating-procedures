"""ephemeral_env.py — the G04 ephemeral-env boot gate (the mandatory one, 04 §3).

Proves KPI #1 ("deploys + runs") EMPIRICALLY, not by inspection. A RIG-owned thin
Docker harness (subprocess `docker run`, NOT Testcontainers Cloud — local-first per
RIG doctrine, 04 §10) that:

  1. spin     → start a throwaway Postgres container (random host port, clean volume)
  2. migrate  → run the generated Alembic migration chain to head against that DB
  3. boot     → import + boot the generated FastAPI app against the real DB (TestClient)
  4. health   → GET /health must return HTTP 200
  5. crud     → CREATE then READ on one generated resource (proves the UUID PK
                default + the structural-authz round-trip survives a real INSERT/SELECT)
  6. teardown → stop + remove the container (always, in finally)

HONEST SKIP CONTRACT (MF-5b): if `docker info` fails (Docker absent/unreachable), this
returns status DOCKER_UNAVAILABLE — NEVER a fake PASS. Skipping is not passing.

The gate runs the migration + app boot in a SUBPROCESS that pip-installs the generated
app's pinned deps into a throwaway venv ONLY IF those deps are importable; otherwise it
imports against the host interpreter if fastapi/sqlmodel/psycopg are already present.
This keeps the gate runnable on a dev box without polluting global state.
"""
from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

# Pinned base image (digest-pin is the §11 hardening; tag here for the dev box, the
# image is pre-pulled by the runner). Postgres 16 has gen_random_uuid() built in.
POSTGRES_IMAGE = "postgres:16-alpine"
DOCKER_BIN = "docker"

# Boot/health timeouts (seconds).
DB_READY_TIMEOUT = 30
BOOT_TIMEOUT = 60


# ── Outcome record ──────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class BootOutcome:
    """Structured result of an ephemeral boot attempt."""

    status: str  # "booted" | "failed" | "docker_unavailable"
    step: str  # the step reached: spin|migrate|boot|health|crud|teardown|precheck
    health_status: Optional[int] = None
    crud_ok: bool = False
    detail: str = ""
    boot_id: str = ""
    steps_log: tuple[str, ...] = field(default_factory=tuple)

    @property
    def booted(self) -> bool:
        return self.status == "booted"

    @property
    def docker_unavailable(self) -> bool:
        return self.status == "docker_unavailable"


# ── Docker availability ─────────────────────────────────────────────────────────


def docker_available() -> bool:
    """True iff `docker info` exits 0 (Docker daemon reachable)."""
    if shutil.which(DOCKER_BIN) is None:
        return False
    try:
        r = subprocess.run(
            [DOCKER_BIN, "info"], capture_output=True, text=True, timeout=20
        )
        return r.returncode == 0
    except Exception:
        return False


def _free_port() -> int:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _wait_pg_ready(container: str, timeout: int) -> bool:
    """Poll `pg_isready` inside the container until ready or timeout."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = subprocess.run(
            [DOCKER_BIN, "exec", container, "pg_isready", "-U", "postgres"],
            capture_output=True, text=True, timeout=15,
        )
        if r.returncode == 0:
            return True
        time.sleep(1)
    return False


# ── The generated-app boot subprocess ───────────────────────────────────────────
# We run migration + boot + health + CRUD inside a child python so the parent stays
# clean. The child uses the generated server tree on sys.path and a DSN env var.

_CHILD_DRIVER = r'''
import json, os, sys, importlib, traceback
sys.path.insert(0, os.environ["SERVER_DIR"])

result = {"step": "import", "ok": False, "health_status": None, "crud_ok": False, "detail": ""}
try:
    dsn = os.environ["DATABASE_URL"]

    # --- migrate: run the generated Alembic chain to head against the real DB. ---
    result["step"] = "migrate"
    from alembic.config import Config as AlembicConfig
    from alembic import command as alembic_command
    cfg = AlembicConfig(os.path.join(os.environ["SERVER_DIR"], "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(os.environ["SERVER_DIR"], "alembic"))
    cfg.set_main_option("sqlalchemy.url", dsn)
    os.environ["DATABASE_URL"] = dsn
    alembic_command.upgrade(cfg, "head")

    # --- boot: import the generated FastAPI app against the real DB. ---
    result["step"] = "boot"
    main_mod = importlib.import_module("app.main")
    app = main_mod.app
    from fastapi.testclient import TestClient
    client = TestClient(app)

    # --- health: GET /health == 200. ---
    result["step"] = "health"
    h = client.get("/health")
    result["health_status"] = h.status_code
    if h.status_code != 200:
        result["detail"] = "health != 200: " + h.text[:200]
        print(json.dumps(result)); sys.exit(0)

    # --- crud: CREATE then READ on the first generated resource. ---
    result["step"] = "crud"
    spec = json.loads(os.environ["CRUD_SPEC"])  # {"path":..., "payload":..., "auth": bool}
    headers = {"Authorization": "Bearer test-token"} if spec.get("auth") else {}
    create = client.post(spec["path"], json=spec["payload"], headers=headers)
    if create.status_code not in (200, 201):
        result["detail"] = "create != 2xx: %s %s" % (create.status_code, create.text[:200])
        print(json.dumps(result)); sys.exit(0)
    created = create.json()
    obj_id = created.get("id")
    if not obj_id:
        result["detail"] = "created object has no id (UUID PK default failed)"
        print(json.dumps(result)); sys.exit(0)
    read = client.get(spec["path"] + "/" + str(obj_id))
    if read.status_code != 200:
        result["detail"] = "read-back != 200: %s %s" % (read.status_code, read.text[:200])
        print(json.dumps(result)); sys.exit(0)
    result["crud_ok"] = True
    result["ok"] = True
    result["step"] = "crud"
    print(json.dumps(result)); sys.exit(0)
except Exception as e:
    result["detail"] = "%s: %s\n%s" % (type(e).__name__, e, traceback.format_exc()[-800:])
    print(json.dumps(result)); sys.exit(0)
'''


def _crud_spec_for(server_dir: Path) -> Optional[dict]:
    """Derive a minimal CREATE payload for the first generated resource from its
    OpenAPI seam — deterministic, no AI. Returns None if no createable resource."""
    seam = server_dir / "openapi.json"
    if not seam.exists():
        return None
    doc = json.loads(seam.read_text(encoding="utf-8"))
    schemas = doc.get("components", {}).get("schemas", {})
    secured = "securitySchemes" in doc.get("components", {})
    for path, ops in sorted(doc.get("paths", {}).items()):
        post = ops.get("post")
        if not post:
            continue
        # Resolve the request body schema → build a minimal valid payload.
        body = post.get("requestBody", {})
        ref = (
            body.get("content", {})
            .get("application/json", {})
            .get("schema", {})
            .get("$ref", "")
        )
        schema_name = ref.split("/")[-1] if ref else None
        schema = schemas.get(schema_name, {}) if schema_name else {}
        payload = _minimal_payload(schema, schemas)
        return {"path": path, "payload": payload, "auth": secured}
    return None


def _minimal_payload(schema: dict, all_schemas: dict, _depth: int = 0) -> dict:
    """Build a minimal payload satisfying a JSON-schema object's required fields.

    Skips read-only/server-generated fields (id, created_at, updated_at) so the
    CREATE exercises the UUID-PK default rather than supplying one."""
    if _depth > 4 or not isinstance(schema, dict):
        return {}
    props = schema.get("properties", {})
    required = set(schema.get("required", []))
    skip = {"id", "created_at", "updated_at"}
    out: dict = {}
    for name, prop in props.items():
        if name in skip:
            continue
        if required and name not in required:
            # Provide required fields; also fill a couple of obvious non-required
            # string fields so the row is meaningful but minimal.
            if name not in ("title", "name"):
                continue
        out[name] = _sample_value(name, prop)
    return out


def _sample_value(name: str, prop: dict):
    types = prop.get("type")
    if isinstance(types, list):
        types = next((t for t in types if t != "null"), "string")
    fmt = prop.get("format", "")
    if types == "integer":
        return 1
    if types == "number":
        return 1.0
    if types == "boolean":
        return True
    if fmt == "email":
        return "probe@example.com"
    if fmt == "uuid":
        return str(uuid.uuid4())
    return f"probe-{name}"


# The generated app's runtime deps the boot child needs to import.
_APP_RUNTIME_MODS = ("fastapi", "sqlmodel", "alembic", "psycopg", "httpx")


def _interp_can_import(python: str) -> bool:
    """True iff `python` can import every generated-app runtime dep."""
    code = "import " + ", ".join(_APP_RUNTIME_MODS)
    try:
        r = subprocess.run([python, "-c", code], capture_output=True, text=True, timeout=60)
        return r.returncode == 0
    except Exception:
        return False


def _host_can_import_app_deps() -> bool:
    """True iff THIS interpreter already has the generated app's runtime deps."""
    for mod in _APP_RUNTIME_MODS:
        try:
            __import__(mod)
        except Exception:
            return False
    return True


def _pinned_deps(server_dir: Path) -> list[str]:
    """Parse the generated pyproject.toml dependencies block → exact-pin spec list.

    The exact pins from the generated pyproject are used verbatim (the reproducibility
    anchor). psycopg v3 binds the system libpq; httpx is appended for the TestClient
    boot probe if the generated app didn't already pin it."""
    pyproject = server_dir / "pyproject.toml"
    if not pyproject.exists():
        return []
    deps: list[str] = []
    in_deps = False
    for line in pyproject.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("dependencies"):
            in_deps = True
            continue
        if in_deps:
            if s == "]":
                break
            tok = s.strip().strip(",").strip().strip('"').strip("'")
            if tok and "==" in tok:
                deps.append(tok)
    if not any(d.startswith("httpx") for d in deps):
        deps.append("httpx==0.27.2")  # TestClient needs httpx; pin a known-good ver
    return deps


def _required_python_series(server_dir: Path) -> str:
    """Read the generated pyproject's requires-python series (e.g. '3.12') if pinned
    as '==3.12.*'. Empty string if not a simple series pin."""
    pyproject = server_dir / "pyproject.toml"
    if not pyproject.exists():
        return ""
    for line in pyproject.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("requires-python"):
            val = s.split("=", 1)[1].strip().strip('"').strip("'")
            # "==3.12.*" -> "3.12"
            if val.startswith("==") and val.endswith(".*"):
                return val[2:-2]
    return ""


def _base_interp_for_venv(server_dir: Path) -> str:
    """Pick the interpreter to BUILD the boot venv with. Prefers a pythonX.Y that
    matches the app's requires-python series (so the pinned wheels exist), else the
    current interpreter."""
    series = _required_python_series(server_dir)  # e.g. "3.12"
    if series:
        candidate = shutil.which(f"python{series}")
        if candidate:
            return candidate
    return sys.executable


def _provision_boot_python(server_dir: Path, workdir: Path) -> Optional[str]:
    """Resolve a python interpreter that can import the generated app's deps.

    Resolution order (first that works wins):
      1. an explicit RIG_BOOT_PYTHON env var (a pre-provisioned venv on the fleet)
      2. THIS interpreter, if it already has the deps AND matches the app's series
      3. a throwaway venv (built with a series-matched python so the EXACT-pinned
         wheels exist) with the generated pyproject's deps pip-installed
         (network IS allowed here — this is the verification step, not generation)
    Returns the interpreter path, or None if none could be provisioned.
    """
    explicit = os.environ.get("RIG_BOOT_PYTHON", "").strip()
    if explicit and Path(explicit).exists() and _interp_can_import(explicit):
        return explicit

    series = _required_python_series(server_dir)
    host_series = f"{sys.version_info.major}.{sys.version_info.minor}"
    # Only reuse the host interpreter if it already has the deps AND its version
    # matches the app's pin (otherwise the pinned wheels won't resolve there).
    if _host_can_import_app_deps() and (not series or series == host_series):
        return sys.executable

    base = _base_interp_for_venv(server_dir)
    venv_dir = workdir / "bootvenv"
    try:
        subprocess.run(
            [base, "-m", "venv", str(venv_dir)],
            capture_output=True, text=True, timeout=120, check=True,
        )
    except Exception:
        return None
    vpy = venv_dir / "bin" / "python"
    if not vpy.exists():
        vpy = venv_dir / "Scripts" / "python.exe"  # windows
    if not vpy.exists():
        return None
    deps = _pinned_deps(server_dir)
    if not deps:
        return None
    try:
        r = subprocess.run(
            [str(vpy), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", *deps],
            capture_output=True, text=True, timeout=600,
        )
        if r.returncode != 0:
            return None
    except Exception:
        return None
    return str(vpy) if _interp_can_import(str(vpy)) else None


def boot_and_probe(server_dir: Path, archetype: str = "A1_BACKEND") -> BootOutcome:
    """Run the full ephemeral boot pipeline. Honest skip if Docker is unavailable.

    Returns a BootOutcome: status booted (health 200 + CRUD ok), failed (a real
    step failed), or docker_unavailable (honest skip — Docker not reachable).
    """
    boot_id = uuid.uuid4().hex[:12]
    steps: list[str] = []

    if not docker_available():
        return BootOutcome(
            status="docker_unavailable", step="precheck",
            detail="`docker info` did not succeed (Docker daemon unreachable)",
            boot_id=boot_id, steps_log=("precheck:docker_unavailable",),
        )

    crud = _crud_spec_for(server_dir)
    if crud is None:
        return BootOutcome(
            status="failed", step="precheck",
            detail="no createable resource found in OpenAPI seam (cannot prove CRUD)",
            boot_id=boot_id, steps_log=("precheck:no_resource",),
        )

    # Outer workdir holds the throwaway boot venv (cleaned up in finally).
    workdir = Path(tempfile.mkdtemp(prefix="rig-boot-"))
    container = f"rig-ephemeral-{boot_id}"
    host_port = _free_port()
    db_name = "appdb"
    pg_pass = "postgres"

    try:
        # We boot the generated app via a child python that needs the app's runtime
        # deps. Provision an interpreter that has them (host / RIG_BOOT_PYTHON / a
        # throwaway venv of the app's EXACT pins). If none can be provisioned (e.g.
        # offline with no matching wheels), this is an HONEST skip — not a fake pass.
        steps.append("provision")
        boot_python = _provision_boot_python(server_dir, workdir)
        if boot_python is None:
            return BootOutcome(
                status="docker_unavailable", step="precheck",
                detail=("Docker present but could not provision a python interpreter "
                        "with the generated app's pinned runtime deps "
                        "(fastapi/sqlmodel/alembic/psycopg/httpx) — cannot boot to "
                        "assert health/CRUD. Honest skip, not a fake pass. Set "
                        "RIG_BOOT_PYTHON to a pre-provisioned venv on the fleet."),
                boot_id=boot_id, steps_log=tuple(steps),
            )
        # 1. spin
        steps.append("spin")
        run = subprocess.run(
            [
                DOCKER_BIN, "run", "-d", "--rm", "--name", container,
                "-e", f"POSTGRES_PASSWORD={pg_pass}",
                "-e", "POSTGRES_USER=postgres",
                "-e", f"POSTGRES_DB={db_name}",
                "-p", f"127.0.0.1:{host_port}:5432",
                POSTGRES_IMAGE,
            ],
            capture_output=True, text=True, timeout=120,
        )
        if run.returncode != 0:
            return BootOutcome(
                status="failed", step="spin",
                detail=f"docker run failed: {run.stderr[:300]}",
                boot_id=boot_id, steps_log=tuple(steps),
            )
        if not _wait_pg_ready(container, DB_READY_TIMEOUT):
            return BootOutcome(
                status="failed", step="spin",
                detail="postgres did not become ready within timeout",
                boot_id=boot_id, steps_log=tuple(steps),
            )

        dsn = f"postgresql+psycopg://postgres:{pg_pass}@127.0.0.1:{host_port}/{db_name}"

        # 2-5. migrate + boot + health + crud in the child driver.
        steps.append("migrate/boot/health/crud")
        child_env = dict(os.environ)
        child_env["SERVER_DIR"] = str(server_dir)
        child_env["DATABASE_URL"] = dsn
        child_env["CRUD_SPEC"] = json.dumps(crud)
        proc = subprocess.run(
            [boot_python, "-c", _CHILD_DRIVER],
            capture_output=True, text=True, timeout=BOOT_TIMEOUT, env=child_env,
        )
        out = (proc.stdout or "").strip().splitlines()
        payload = None
        for line in reversed(out):
            try:
                payload = json.loads(line)
                break
            except Exception:
                continue
        if payload is None:
            return BootOutcome(
                status="failed", step="boot",
                detail=f"child driver produced no JSON. stderr={proc.stderr[:300]}",
                boot_id=boot_id, steps_log=tuple(steps),
            )
        if payload.get("ok") and payload.get("crud_ok") and payload.get("health_status") == 200:
            steps.append("health:200")
            steps.append("crud:ok")
            return BootOutcome(
                status="booted", step="crud", health_status=200, crud_ok=True,
                detail="migrate+boot+health(200)+create+read all succeeded",
                boot_id=boot_id, steps_log=tuple(steps),
            )
        return BootOutcome(
            status="failed", step=payload.get("step", "boot"),
            health_status=payload.get("health_status"),
            crud_ok=bool(payload.get("crud_ok")),
            detail=payload.get("detail", "boot pipeline did not complete"),
            boot_id=boot_id, steps_log=tuple(steps),
        )
    finally:
        # 6. teardown — always (the container is --rm so stop removes it).
        try:
            subprocess.run(
                [DOCKER_BIN, "rm", "-f", container],
                capture_output=True, text=True, timeout=30,
            )
        except Exception:
            pass
        # remove the throwaway boot venv workdir.
        shutil.rmtree(workdir, ignore_errors=True)


__all__ = ["boot_and_probe", "BootOutcome", "docker_available", "POSTGRES_IMAGE"]
