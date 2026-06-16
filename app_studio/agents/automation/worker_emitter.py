"""worker_emitter.py — the deterministic job/worker/scheduler tier (A3 automation).

Zone Z0 (control) → Z1 templates. §03.3.1 / P4b: emits the automation runtime onto the
already-emitted A1 backend:

  - server/app/jobs/queue.py         — the idempotent in-process job queue (det)
  - server/app/jobs/worker.py        — the worker entrypoint: idempotent dispatch +
                                       bounded retry/backoff + dead-letter (fail-closed)
  - server/app/jobs/schedule.py      — the cron/interval schedule registry (declared, det)
  - server/app/jobs/tasks/__init__.py — the DETERMINISTIC task registry (sorted)
  - server/app/jobs/tasks/{task}.py  — one typed handler per task (the A3-S1 slot body)
  - server/app/automation.py         — the typed automation control API (jobs/runs/etc.)

The task list is derived DETERMINISTICALLY from the backend models (one idempotent
"sync_{entity}" task per entity) — the same entity list that drives A1's models, so one
source of truth → A1 models, A3 tasks, AND A3 schedules. No AI, no wall-clock at
generation: same BackendSpec → byte-identical jobs tier.

Lane: D3-RIG-APP-STUDIO-V1 (P4b — A3 automation tier).
"""
from __future__ import annotations

from pathlib import Path

from ..backend._types import module_name_for
from ._render import get_env, render, write_file

_SERVER = "server"
_JOBS = f"{_SERVER}/app/jobs"

# Deterministic default schedule interval per derived task (seconds). Declared, not AI.
_DEFAULT_INTERVAL_SECONDS = 3600


def derive_tasks(backend) -> list[dict]:
    """Derive the deterministic task list from the backend models. One idempotent
    ``sync_{entity}`` task per model, sorted by name. A backend with no models still gets
    a single deterministic ``heartbeat`` task so the worker tier is always non-empty +
    importable. Pure: same backend → same list."""
    models = list(getattr(backend, "models", ()) or ())
    tasks: list[dict] = []
    for model in sorted(models, key=lambda m: m.name):
        mod = module_name_for(model.name)
        tasks.append(
            {
                "task_name": f"sync_{mod}",
                "module_name": f"sync_{mod}",
            }
        )
    if not tasks:
        tasks.append({"task_name": "heartbeat", "module_name": "heartbeat"})
    # de-dup by task_name, keep sorted for byte-stable registration order.
    seen: set[str] = set()
    unique: list[dict] = []
    for t in sorted(tasks, key=lambda t: t["task_name"]):
        if t["task_name"] in seen:
            continue
        seen.add(t["task_name"])
        unique.append(t)
    return unique


def derive_schedules(tasks: list[dict]) -> list[dict]:
    """One declared schedule per task (deterministic interval). Sorted by name."""
    return [
        {
            "name": f"every_{_DEFAULT_INTERVAL_SECONDS}s_{t['task_name']}",
            "task_name": t["task_name"],
            "interval_seconds": _DEFAULT_INTERVAL_SECONDS,
            "enabled": True,
        }
        for t in tasks
    ]


def emit(backend, target_dir: Path) -> list[str]:
    """Render the A3 jobs/worker/scheduler tier into ``target_dir/server/app/jobs`` plus
    the control API router. Returns sorted relative paths written. Deterministic."""
    target_dir = Path(target_dir)
    env = get_env()
    files: list[str] = []

    def w(rel: str, content: str) -> None:
        write_file(target_dir / rel, content)
        files.append(rel)

    tasks = derive_tasks(backend)
    schedules = derive_schedules(tasks)

    # the jobs package marker (re-exports the public runtime surface).
    w(f"{_JOBS}/__init__.py", render(env, "jobs/jobs_init.py.j2", {}))
    # queue + worker (no per-spec context — fixed runtime scaffold).
    w(f"{_JOBS}/queue.py", render(env, "jobs/queue.py.j2", {}))
    w(f"{_JOBS}/worker.py", render(env, "jobs/worker.py.j2", {}))

    # the leaf typed-contract module (no sibling imports → no circular import).
    w(f"{_JOBS}/tasks/_base.py", render(env, "jobs/tasks_base.py.j2", {}))
    # task registry + one handler per task.
    w(f"{_JOBS}/tasks/__init__.py", render(env, "jobs/tasks_init.py.j2", {"tasks": tasks}))
    for t in tasks:
        w(
            f"{_JOBS}/tasks/{t['module_name']}.py",
            render(env, "jobs/tasks/task.py.j2", t),
        )

    # schedule registry (validated against the task registry at import — fail-closed).
    w(f"{_JOBS}/schedule.py", render(env, "jobs/schedule.py.j2", {"schedules": schedules}))

    # the typed automation control API the dashboard consumes.
    w(f"{_SERVER}/app/automation.py", render(env, "jobs/automation_router.py.j2", {}))

    # Deterministically wire the automation router into the A1 main.py app factory, so the
    # control API is actually served. Pure string transform (no AI, no clock) → byte-stable.
    _wire_automation_router(target_dir)
    files.append(f"{_SERVER}/app/main.py")

    return sorted(files)


_IMPORT_LINE = "from .automation import router as automation_router\n"
_INCLUDE_LINE = "    app.include_router(automation_router)\n"


def _wire_automation_router(target_dir: Path) -> None:
    """Insert the automation-router import + include into the generated A1 main.py.

    Idempotent (re-running adds nothing twice) and deterministic: the import is appended
    after the last existing relative import block and the include is inserted immediately
    before the factory's ``return app``. The A1 backend-only and FE-only paths never call
    this, so their byte-shape is unchanged.
    """
    main_path = target_dir / _SERVER / "app" / "main.py"
    src = main_path.read_text(encoding="utf-8")
    if "automation_router" in src:
        return  # already wired (idempotent)

    lines = src.splitlines(keepends=True)

    # 1) import: place it directly after the `from .config import settings` line so the
    # import block stays grouped and the placement is deterministic.
    out: list[str] = []
    inserted_import = False
    for line in lines:
        out.append(line)
        if not inserted_import and line.startswith("from .config import settings"):
            out.append(_IMPORT_LINE)
            inserted_import = True
    if not inserted_import:
        # Fallback: prepend the import after the future-import, deterministically.
        out = [_IMPORT_LINE] + out

    # 2) include: insert before the factory's `return app` (the only such line).
    final: list[str] = []
    inserted_include = False
    for line in out:
        if not inserted_include and line.strip() == "return app":
            final.append(_INCLUDE_LINE)
            inserted_include = True
        final.append(line)

    main_path.write_text("".join(final), encoding="utf-8")


__all__ = ["emit", "derive_tasks", "derive_schedules"]
