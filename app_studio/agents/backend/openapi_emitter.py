"""openapi_emitter.py — the deterministic OpenAPI seam artifact (D2). Zone Z0/Z1.

§03.1.1 lists ``openapi.json`` as the emitted artifact "the det boundary every other
archetype consumes" — A2/A3/A4 frontends and TS clients are generated FROM it (D2,
02 §3). This emitter builds a valid OpenAPI 3.1 document **directly from the typed
BackendSpec**, with NO app boot and NO fastapi import at generation time, so it stays:

  - OFFLINE (no process spin-up, no runtime deps imported by the generator),
  - DETERMINISTIC (same BackendSpec → byte-identical openapi.json — sorted keys, the
    operation_ids and component schemas are content-derived from the spec, never the
    in-process app's import order or memory addresses),
  - the SINGLE SOURCE the frontend client keys off (operation_id == TS method name).

It is intentionally a *seam* document (paths + operationIds + component schemas per
model), not a byte-for-byte mirror of FastAPI's runtime ``/openapi.json``. P3's
ephemeral-env gate can additionally dump the live app's OpenAPI and diff the seam;
P2's contract is that the seam exists, is valid, and is reproducible.

Lane: D3-RIG-APP-STUDIO-V1 (P2 — A1 backend tier).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from ._render import write_file
from ._types import module_name_for  # noqa: F401 — kept for symmetry / future use
from ..backend_spec import FieldType

if TYPE_CHECKING:
    from ..spec_parser import AppSpec
    from ..backend_spec import BackendSpec, ModelSpec, FieldSpec, EndpointSpec

_SERVER = "server"

# FieldType -> (json-schema type, optional format). Closed, deterministic mapping.
# An unknown FieldType is impossible (the enum is closed); a member not listed here
# falls back to a plain string so the seam never crashes on a future enum addition.
_JSON_TYPE: dict[FieldType, tuple[str, str | None]] = {
    FieldType.STRING: ("string", None),
    FieldType.TEXT: ("string", None),
    FieldType.INTEGER: ("integer", "int32"),
    FieldType.BIGINT: ("integer", "int64"),
    FieldType.FLOAT: ("number", "float"),
    FieldType.DECIMAL: ("string", "decimal"),  # money as string (never float) — 05 §3
    FieldType.BOOLEAN: ("boolean", None),
    FieldType.DATETIME: ("string", "date-time"),
    FieldType.DATE: ("string", "date"),
    FieldType.UUID: ("string", "uuid"),
    FieldType.JSON: ("object", None),
    FieldType.ENUM: ("string", None),
    FieldType.EMAIL: ("string", "email"),
}


def _field_schema(field: "FieldSpec") -> dict:
    js_type, js_format = _JSON_TYPE.get(field.type, ("string", None))
    schema: dict = {"type": js_type}
    if js_format is not None:
        schema["format"] = js_format
    if field.max_length and js_type == "string":
        schema["maxLength"] = field.max_length
    if field.description:
        schema["description"] = field.description
    return schema


def _model_component(model: "ModelSpec") -> dict:
    """A component schema for one model: properties + the required (non-nullable) set."""
    properties: dict[str, dict] = {}
    required: list[str] = []
    for f in sorted(model.fields, key=lambda x: x.name):
        properties[f.name] = _field_schema(f)
        if not f.nullable:
            required.append(f.name)
    if model.timestamps:
        properties["created_at"] = {"type": "string", "format": "date-time"}
        properties["updated_at"] = {"type": "string", "format": "date-time"}
        required.extend(["created_at", "updated_at"])
    component: dict = {"type": "object", "properties": properties}
    if required:
        component["required"] = sorted(required)
    return component


def _ref(model_name: str) -> dict:
    return {"$ref": f"#/components/schemas/{model_name}"}


# HTTP methods that mutate state — these carry the auth requirement (matches the
# router template, which wires Depends(require_auth) on exactly POST/PUT/DELETE).
_MUTATING = {"POST", "PUT", "PATCH", "DELETE"}


def _operation(ep: "EndpointSpec", has_auth: bool) -> dict:
    """Build one OpenAPI operation object from an EndpointSpec. operation_id is the
    seam: it becomes the generated TS client method name (deterministic)."""
    op: dict = {
        "operationId": ep.operation_id,
        "summary": ep.description or ep.operation_id,
        "tags": [ep.model] if ep.model else ["default"],
        "responses": {},
    }
    # Mark the operation secured iff the generated route actually carries the auth
    # dependency — the seam advertises exactly what the router enforces (fidelity).
    if has_auth and ep.method.upper() in _MUTATING:
        op["security"] = [{"bearerAuth": []}]
    if ep.path and "{" in ep.path:
        # path params (e.g. {id}) declared as required string/uuid params.
        params = []
        for token in ep.path.split("/"):
            if token.startswith("{") and token.endswith("}"):
                name = token[1:-1]
                params.append(
                    {
                        "name": name,
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string", "format": "uuid"},
                    }
                )
        if params:
            op["parameters"] = params
    if ep.request_model and ep.model:
        op["requestBody"] = {
            "required": True,
            "content": {"application/json": {"schema": _ref(ep.model)}},
        }
    # Response: 2xx with the model body for read/list/create/update; 204 for delete.
    if ep.method == "DELETE":
        op["responses"]["204"] = {"description": "No Content"}
    elif ep.response_model and ep.model:
        ok = "201" if ep.method == "POST" else "200"
        body = _ref(ep.model)
        if ep.kind.value == "list":
            body = {"type": "array", "items": _ref(ep.model)}
        op["responses"][ok] = {
            "description": "Successful Response",
            "content": {"application/json": {"schema": body}},
        }
    else:
        op["responses"]["200"] = {"description": "Successful Response"}
    return op


def build_openapi(spec: "AppSpec", backend: "BackendSpec") -> dict:
    """Build the full OpenAPI 3.1 document dict from the typed BackendSpec. Pure +
    deterministic — no app boot, no wall-clock, no fastapi import."""
    has_auth = backend.auth is not None
    # paths: group endpoints by path, then by lowercased HTTP method.
    paths: dict[str, dict] = {}
    for ep in sorted(backend.endpoints, key=lambda e: (e.path, e.method)):
        # FastAPI mounts routers at the table prefix; the seam path mirrors that.
        path = ep.path
        paths.setdefault(path, {})[ep.method.lower()] = _operation(ep, has_auth)

    # the health probe is part of the contract (every A1 app exposes it).
    paths["/health"] = {
        "get": {
            "operationId": "health",
            "summary": "Liveness + readiness probe.",
            "tags": ["meta"],
            "responses": {"200": {"description": "Successful Response"}},
        }
    }

    schemas = {
        m.name: _model_component(m) for m in sorted(backend.models, key=lambda x: x.name)
    }
    components: dict = {"schemas": schemas}
    if has_auth:
        components["securitySchemes"] = {
            "bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
        }

    version = (spec.spec_hash or "0" * 12)[:12]
    return {
        "openapi": "3.1.0",
        "info": {
            "title": spec.name,
            "version": f"spec-{version}",
            "description": (spec.description or spec.name)[:200],
        },
        "paths": paths,
        "components": components,
    }


def emit(spec: "AppSpec", backend: "BackendSpec", target_dir: Path) -> list[str]:
    """Write ``server/openapi.json`` deterministically. Returns the rel path."""
    target_dir = Path(target_dir)
    doc = build_openapi(spec, backend)
    return _write_seam(doc, target_dir)


# ── A3 automation control ops (re-dump pass) ────────────────────────────────────
# The A3 automation router (server/app/automation.py) is wired into main.py AFTER the
# A1 backend already emitted server/openapi.json — so its read-only control endpoints
# (list_jobs / list_connectors / list_schedules / list_runs) are reachable at runtime
# but absent from the STATIC seam. This is the deterministic re-dump pass: the
# automation compose calls it AFTER emitting the router so the control-API ops appear
# in the static seam every consumer (the control UI, an offline reader) keys off.
#
# These ops mirror jobs/automation_router.py.j2 EXACTLY (path, operation_id, GET-only,
# READ status surfaces with no body, no secret). Content-derived + sorted → byte-stable.
_AUTOMATION_CONTROL_OPS: tuple[tuple[str, str, str], ...] = (
    ("/automation/connectors", "list_connectors", "The registered connector names."),
    ("/automation/jobs", "list_jobs", "The registered task/job names the worker dispatches."),
    ("/automation/runs", "list_runs", "Recent job runs for the dashboard."),
    ("/automation/schedules", "list_schedules", "The enabled schedules."),
)


def inject_automation_control_ops(target_dir: Path) -> list[str]:
    """Re-dump ``server/openapi.json`` with the A3 automation control endpoints added.

    Reads the already-emitted seam, MERGES the four read-only ``/automation/*`` control
    operations (idempotent — a re-run adds nothing new), and re-writes the seam in the
    SAME canonical byte form. Deterministic: same seam in → byte-identical seam out, so
    the determinism gate (G05) still byte-matches on replay. Returns the rel path written.

    Precondition: the A1 backend emitted ``server/openapi.json`` first (studio.py runs the
    backend pipeline before the A3 composition that calls this).
    """
    target_dir = Path(target_dir)
    seam_path = target_dir / _SERVER / "openapi.json"
    doc = json.loads(seam_path.read_text(encoding="utf-8"))
    paths = doc.setdefault("paths", {})
    for path, op_id, summary in _AUTOMATION_CONTROL_OPS:
        entry = paths.setdefault(path, {})
        # idempotent: only add the GET op if this exact operation_id is not already present.
        if any(op.get("operationId") == op_id for op in entry.values()):
            continue
        entry["get"] = {
            "operationId": op_id,
            "summary": summary,
            "tags": ["automation"],
            "responses": {"200": {"description": "Successful Response"}},
        }
    return _write_seam(doc, target_dir)


def _write_seam(doc: dict, target_dir: Path) -> list[str]:
    """Write the seam dict in the canonical byte form (05 §9): sorted keys, stable
    separators, trailing newline. Same dict → byte-identical file."""
    content = json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
    rel = f"{_SERVER}/openapi.json"
    write_file(Path(target_dir) / rel, content)
    return [rel]


__all__ = ["build_openapi", "emit", "inject_automation_control_ops"]
