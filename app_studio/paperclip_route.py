"""App Studio — Paperclip route registration (Lane D3-RIG-APP-STUDIO-V1).

Convention: every studio package that wants a Paperclip tile exposes this module.
The discovery loader in jake_ops_webapp.py scans services/studios/*/paperclip_route.py
and calls register(app, deps) once at startup.

Endpoints:
  GET  /studios/app                — HTML studio page + recent jobs + generate form
  POST /studios/app/generate       — accept spec_text, kick off pipeline, return 202 + job_id
  GET  /studios/app/jobs/<id>      — HTML job status + output links
  GET  /api/studios/app            — JSON health
  GET  /api/studios/app/jobs/<id>  — JSON job status
"""
import json
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Studio identity constants
# ---------------------------------------------------------------------------
STUDIO_ID = "rig-app-studio"
STUDIO_NAME = "RIG App Studio"
STUDIO_DESCRIPTION = "Replit/Bolt-class scaffold runner · Vite + TS + Tailwind · prompt-to-scaffold"
STUDIO_NODE = "rig-48gb"
STUDIO_LATTICE = "L2-L4 / D1 / A1-A2"
STUDIO_STATUS = "shipped"
STUDIO_SLUG = "app"

_REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
_SMOKE_PATH = _REPO_ROOT / ".omx" / "state" / "rig-sovereign" / "d3-app-studio-v1-smoke.json"
_JOBS_DIR = _REPO_ROOT / ".omx" / "state" / "rig-sovereign" / "studio-app-jobs"
_JOBS_DIR.mkdir(parents=True, exist_ok=True)

_AGENTS = [
    {"id": "spec_parser",        "description": "Parses 1-paragraph spec → structured AppSpec"},
    {"id": "scaffold_generator", "description": "Renders Vite + TS + Tailwind scaffold files"},
    {"id": "route_builder",      "description": "Generates React Router routes + page stubs"},
    {"id": "component_emitter",  "description": "Emits Card, Form, Table, Modal components"},
    {"id": "readme_writer",      "description": "Generates README.md with essence check"},
    {"id": "deploy_advisor",     "description": "Outputs deploy.md with Vercel/Netlify commands"},
]


# ---------------------------------------------------------------------------
# In-memory job store (per-process; smoke artifacts provide persistence)
# ---------------------------------------------------------------------------

_JOBS: dict[str, dict] = {}
_JOBS_LOCK = threading.Lock()


def _save_job(job_id: str, job: dict) -> None:
    with _JOBS_LOCK:
        _JOBS[job_id] = job
    job_path = _JOBS_DIR / f"{job_id}.json"
    job_path.write_text(json.dumps(job, indent=2, default=str))


def _load_job(job_id: str) -> Optional[dict]:
    with _JOBS_LOCK:
        if job_id in _JOBS:
            return _JOBS[job_id]
    job_path = _JOBS_DIR / f"{job_id}.json"
    if job_path.exists():
        try:
            return json.loads(job_path.read_text())
        except Exception:
            pass
    return None


def _list_recent_jobs(n: int = 5) -> list[dict]:
    jobs = []
    try:
        paths = sorted(_JOBS_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        for p in paths[:n]:
            try:
                j = json.loads(p.read_text())
                jobs.append(j)
            except Exception:
                pass
    except Exception:
        pass
    return jobs


# ---------------------------------------------------------------------------
# Async pipeline runner
# ---------------------------------------------------------------------------

def _run_pipeline_async(job_id: str, spec_text: str, target_name: Optional[str]) -> None:
    """Run AppStudio pipeline in background thread. Updates job record."""
    job = _load_job(job_id) or {}
    job["status"] = "running"
    job["started_at"] = datetime.now(timezone.utc).isoformat()
    _save_job(job_id, job)

    try:
        from .studio import AppStudio
        studio = AppStudio()
        result = studio.run({
            "spec_text": spec_text,
            "target_name": target_name,
            "run_npm": False,
            "run_vite": False,
        })
        if result.status == "ok":
            job["status"] = "complete"
            job["output"] = result.payload
            job["target_dir"] = result.payload.get("target_dir", "")
            job["file_count"] = result.payload.get("file_count", 0)
            job["files_created"] = result.payload.get("files_created", [])
            job["elapsed_ms"] = result.elapsed_ms
        else:
            job["status"] = "error"
            job["error"] = result.error or "unknown error"
    except Exception as exc:
        job["status"] = "error"
        job["error"] = str(exc)

    job["completed_at"] = datetime.now(timezone.utc).isoformat()
    _save_job(job_id, job)


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

def health() -> dict:
    smoke: dict = {}
    if _SMOKE_PATH.exists():
        try:
            smoke = json.loads(_SMOKE_PATH.read_text())
        except Exception:
            smoke = {}

    recent = _list_recent_jobs(3)
    return {
        "studio_id": STUDIO_ID,
        "studio_name": STUDIO_NAME,
        "description": STUDIO_DESCRIPTION,
        "node": STUDIO_NODE,
        "lattice": STUDIO_LATTICE,
        "status": STUDIO_STATUS,
        "slug": STUDIO_SLUG,
        "smoke_status": smoke.get("status", "unknown"),
        "last_smoke_run": smoke.get("generated_at_iso") or None,
        "smoke_files_created": smoke.get("smoke_files_created", 0),
        "agents": [a["id"] for a in _AGENTS],
        "recent_jobs": recent,
        "detail_url": f"/studios/{STUDIO_SLUG}",
        "api_url": f"/api/studios/{STUDIO_SLUG}",
        "as_of_iso": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


# ---------------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------------

def _render_detail_html(page_fn, pill_fn) -> str:
    h = health()
    smoke_pill = pill_fn(h["smoke_status"])
    status_pill = pill_fn(STUDIO_STATUS)

    agent_rows = "".join(
        f'<tr>'
        f'<td style="font-weight:bold;font-size:12px">{a["id"]}</td>'
        f'<td style="color:var(--muted);font-size:11px">{a["description"]}</td>'
        f'<td><span class="pill pill-green">importable</span></td>'
        f'</tr>'
        for a in _AGENTS
    )

    recent = _list_recent_jobs(5)
    job_rows = ""
    if recent:
        for j in recent:
            jid = j.get("job_id", "?")
            jst = j.get("status", "?")
            spec = (j.get("spec_text", "") or "")[:60]
            fcount = j.get("file_count", 0)
            jpill = pill_fn(jst)
            job_rows += (
                f'<tr>'
                f'<td style="font-size:11px"><a href="/studios/app/jobs/{jid}">{jid}</a></td>'
                f'<td>{jpill}</td>'
                f'<td style="font-size:11px;color:var(--muted)">{spec}...</td>'
                f'<td style="font-size:11px">{fcount} files</td>'
                f'</tr>'
            )
    else:
        job_rows = '<tr><td colspan="4" style="color:var(--muted);font-size:11px;padding:12px">No jobs yet.</td></tr>'

    body = (
        f'<a href="/studios" style="font-size:12px">&larr; Studios</a>'
        f'<h1 style="margin-top:12px">{STUDIO_NAME} &nbsp;{status_pill}</h1>'
        f'<div class="subtitle">{STUDIO_DESCRIPTION} &middot; node: {STUDIO_NODE} &middot; lattice: {STUDIO_LATTICE}</div>'
        f'<div style="margin:12px 0">Smoke: {smoke_pill} &nbsp; <span style="color:var(--muted);font-size:11px">Last smoke: {h["last_smoke_run"] or "not yet run"}</span></div>'

        f'<h2 style="font-size:13px;margin:20px 0 8px">Generate App</h2>'
        f'<form method="POST" action="/studios/app/generate" style="margin-bottom:24px">'
        f'<textarea name="spec_text" placeholder="Describe your app in 1-2 sentences. e.g. A dark task tracker with login, dashboard table, and modal form." '
        f'rows="4" style="width:100%;font-size:12px;padding:8px;border:1px solid var(--border);border-radius:4px;background:var(--surface);color:var(--foreground);resize:vertical"></textarea>'
        f'<div style="margin-top:8px;display:flex;gap:8px">'
        f'<input name="target_name" placeholder="App name (optional)" style="flex:1;font-size:12px;padding:6px 8px;border:1px solid var(--border);border-radius:4px;background:var(--surface);color:var(--foreground)">'
        f'<button type="submit" style="background:var(--primary,#6366f1);color:#fff;border:none;border-radius:4px;padding:6px 16px;font-size:12px;cursor:pointer">Generate</button>'
        f'</div>'
        f'</form>'

        f'<h2 style="font-size:13px;margin:20px 0 8px">Agents (6)</h2>'
        f'<table><thead><tr><th>Agent</th><th>Description</th><th>Status</th></tr></thead>'
        f'<tbody>{agent_rows}</tbody></table>'

        f'<h2 style="font-size:13px;margin:20px 0 8px">Recent Jobs</h2>'
        f'<table><thead><tr><th>Job ID</th><th>Status</th><th>Spec</th><th>Files</th></tr></thead>'
        f'<tbody>{job_rows}</tbody></table>'

        f'<h2 style="font-size:13px;margin:20px 0 8px">API</h2>'
        f'<code style="font-size:11px">GET /api/studios/app</code> &mdash; JSON health<br>'
        f'<code style="font-size:11px">POST /studios/app/generate</code> &mdash; start pipeline<br>'
        f'<code style="font-size:11px">GET /studios/app/jobs/&lt;id&gt;</code> &mdash; job status'
    )
    return body


def _render_job_html(page_fn, pill_fn, job_id: str) -> str:
    job = _load_job(job_id)
    if not job:
        return f'<a href="/studios/app">&larr; App Studio</a><p style="color:var(--muted)">Job {job_id!r} not found.</p>'

    status = job.get("status", "unknown")
    jpill = pill_fn(status)
    spec_text = (job.get("spec_text", "") or "")[:200]
    file_count = job.get("file_count", 0)
    files = job.get("files_created", [])
    target = job.get("target_dir", "")
    error = job.get("error", "")

    file_list = "".join(
        f'<li style="font-size:11px;color:var(--muted)">{f}</li>' for f in (files[:30] or [])
    )
    if len(files) > 30:
        file_list += f'<li style="font-size:11px;color:var(--muted)">... +{len(files)-30} more</li>'

    body = (
        f'<a href="/studios/app" style="font-size:12px">&larr; App Studio</a>'
        f'<h1 style="margin-top:12px">Job {job_id} &nbsp;{jpill}</h1>'
        f'<div class="subtitle">Spec: {spec_text}</div>'
        f'<div style="margin:12px 0">'
        f'<strong>Files written:</strong> {file_count}<br>'
        f'<strong>Target dir:</strong> <code style="font-size:11px">{target}</code><br>'
        f'{"<strong>Error:</strong> " + error if error else ""}'
        f'</div>'
    )
    if file_list:
        body += f'<h2 style="font-size:13px;margin:16px 0 8px">Files</h2><ul style="padding-left:18px">{file_list}</ul>'

    # Auto-refresh if running
    if status in ("pending", "running"):
        body = (
            f'<meta http-equiv="refresh" content="3;url=/studios/app/jobs/{job_id}">'
            + body
            + f'<p style="font-size:11px;color:var(--muted);margin-top:12px">Auto-refreshing...</p>'
        )

    return body


# ---------------------------------------------------------------------------
# Register
# ---------------------------------------------------------------------------

def register(app, dependencies: dict) -> None:
    """Register all App Studio routes on the FastAPI app.

    Routes added:
      GET  /studios/app
      POST /studios/app/generate
      GET  /studios/app/jobs/{job_id}
      GET  /api/studios/app
      GET  /api/studios/app/jobs/{job_id}
    """
    from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
    from fastapi import Request

    _page = dependencies.get("page_fn") or (lambda t, b: f"<html><body>{b}</body></html>")
    _pill = dependencies.get("pill_fn") or (lambda s: f"<span>{s}</span>")

    @app.get(f"/studios/{STUDIO_SLUG}", response_class=HTMLResponse)
    async def app_studio_detail():
        try:
            body = _render_detail_html(_page, _pill)
            return HTMLResponse(_page(STUDIO_NAME, body))
        except Exception:
            import traceback
            return HTMLResponse(
                _page("Error", f"<pre>{traceback.format_exc()}</pre>"), status_code=500
            )

    @app.post(f"/studios/{STUDIO_SLUG}/generate")
    async def app_studio_generate(request: Request):
        try:
            # Accept both form data and JSON
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                body_data = await request.json()
                spec_text = body_data.get("spec_text", "")
                target_name = body_data.get("target_name") or None
            else:
                form = await request.form()
                spec_text = str(form.get("spec_text", ""))
                target_name = str(form.get("target_name", "")) or None

            if not spec_text.strip():
                return JSONResponse({"error": "spec_text required"}, status_code=400)

            job_id = str(uuid.uuid4())[:8]
            job = {
                "job_id": job_id,
                "spec_text": spec_text,
                "target_name": target_name,
                "status": "pending",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "file_count": 0,
                "files_created": [],
                "target_dir": "",
                "error": "",
            }
            _save_job(job_id, job)

            # Fire pipeline in background thread
            t = threading.Thread(
                target=_run_pipeline_async,
                args=(job_id, spec_text, target_name),
                daemon=True,
            )
            t.start()

            # If JSON request, return 202 JSON; otherwise redirect to job page
            if "application/json" in content_type:
                return JSONResponse(
                    {"job_id": job_id, "status": "accepted", "status_url": f"/api/studios/app/jobs/{job_id}"},
                    status_code=202,
                )
            return RedirectResponse(f"/studios/app/jobs/{job_id}", status_code=303)

        except Exception:
            import traceback
            return JSONResponse({"error": traceback.format_exc()}, status_code=500)

    @app.get(f"/studios/{STUDIO_SLUG}/jobs/{{job_id}}", response_class=HTMLResponse)
    async def app_studio_job_html(job_id: str):
        try:
            body = _render_job_html(_page, _pill, job_id)
            return HTMLResponse(_page(f"Job {job_id}", body))
        except Exception:
            import traceback
            return HTMLResponse(
                _page("Error", f"<pre>{traceback.format_exc()}</pre>"), status_code=500
            )

    @app.get(f"/api/studios/{STUDIO_SLUG}")
    async def app_studio_api_health():
        try:
            return JSONResponse(health())
        except Exception as exc:
            return JSONResponse({"error": str(exc)}, status_code=500)

    @app.get(f"/api/studios/{STUDIO_SLUG}/jobs/{{job_id}}")
    async def app_studio_api_job(job_id: str):
        job = _load_job(job_id)
        if job is None:
            return JSONResponse({"error": f"job {job_id!r} not found"}, status_code=404)
        return JSONResponse(job)
