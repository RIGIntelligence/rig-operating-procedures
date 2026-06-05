"""openapi_ts_client_emitter.py — the generated typed TS client (A4 seam consumer).

Zone Z0 (control) driving Z1 string emission. The A1 backend emits the deterministic
OpenAPI seam at ``server/openapi.json`` (openapi_emitter.py). §03.4.1 / §03.4.3 require
the A4 frontend to consume that seam through a **generated typed TS client**, where the
operation_id IS the TS method name (the byte-stable contract every consumer keys off).

This emitter reads ``server/openapi.json`` and renders a single, dependency-free TS
module (``frontend/lib/api/client.ts``) plus a barrel (``frontend/lib/api/index.ts``):

  - OFFLINE: no network, no `openapi-typescript` subprocess, no model call. Pure Python
    string emission from the already-deterministic seam document.
  - DETERMINISTIC: same ``openapi.json`` bytes → byte-identical client. All iteration is
    over sorted operationIds / sorted schema names, so emit order never depends on dict
    insertion order or memory layout.
  - CONSISTENT with the backend: every method name == an operationId in the seam, and the
    set of method names is EXACTLY the seam's operationId set (proven by A4-G* in the
    regression suite). No method is invented; none is dropped.

It is intentionally a *hand-rolled, zero-dependency* fetch client (the `openapi-fetch`
pattern, COPIED per D5 into a RIG-owned template — the pattern, not the dependency), so
the generated app carries no extra supply-chain surface to consume its own API.

Lane: D3-RIG-APP-STUDIO-V1 (P4a — A4_SAAS).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # avoid importing fastapi/etc at generation time
    pass

_SERVER = "server"
_CLIENT_DIR = "frontend/lib/api"

# JSON-schema (type, format) → TS type. Closed, deterministic mapping mirroring the
# openapi_emitter's _JSON_TYPE. An unmapped pair falls back to `string` so the client
# never crashes on a future seam addition (the seam itself is the source of truth).
_TS_SCALAR: dict[tuple[str, str | None], str] = {
    ("string", None): "string",
    ("string", "date-time"): "string",
    ("string", "date"): "string",
    ("string", "uuid"): "string",
    ("string", "email"): "string",
    ("string", "decimal"): "string",
    ("integer", "int32"): "number",
    ("integer", "int64"): "number",
    ("integer", None): "number",
    ("number", "float"): "number",
    ("number", None): "number",
    ("boolean", None): "boolean",
    ("object", None): "Record<string, unknown>",
}


def _ts_type_for_schema(schema: dict) -> str:
    """Map one JSON-schema property node to a TS type. Deterministic + total."""
    if "$ref" in schema:
        return schema["$ref"].rsplit("/", 1)[-1]
    if schema.get("type") == "array":
        return f"{_ts_type_for_schema(schema.get('items', {}))}[]"
    js_type = schema.get("type", "string")
    js_format = schema.get("format")
    return _TS_SCALAR.get((js_type, js_format), "string")


def _emit_interface(name: str, component: dict) -> str:
    """One `export interface <name> { ... }` from a component schema. Sorted keys."""
    props: dict = component.get("properties", {})
    required = set(component.get("required", []))
    lines = [f"export interface {name} {{"]
    for prop_name in sorted(props.keys()):
        ts_type = _ts_type_for_schema(props[prop_name])
        opt = "" if prop_name in required else "?"
        lines.append(f"  {prop_name}{opt}: {ts_type};")
    lines.append("}")
    return "\n".join(lines)


def _operations(doc: dict) -> list[dict]:
    """Flatten the seam's paths into a sorted list of operation descriptors.

    Sorted by operationId so the emitted method order is byte-stable regardless of the
    seam's path/dict order. Each descriptor carries everything the method body needs.
    """
    ops: list[dict] = []
    for path in sorted(doc.get("paths", {}).keys()):
        methods = doc["paths"][path]
        for http_method in sorted(methods.keys()):
            op = methods[http_method]
            op_id = op["operationId"]
            # path params, in declaration order from the seam (already deterministic).
            path_params = [
                p["name"]
                for p in op.get("parameters", [])
                if p.get("in") == "path"
            ]
            has_body = "requestBody" in op
            ops.append(
                {
                    "operation_id": op_id,
                    "http_method": http_method.upper(),
                    "path": path,
                    "path_params": path_params,
                    "has_body": has_body,
                    "secured": "security" in op,
                    "response_type": _response_type(op),
                }
            )
    ops.sort(key=lambda o: o["operation_id"])
    return ops


def _response_type(op: dict) -> str:
    """The TS return type for an operation's success response (best 2xx)."""
    responses = op.get("responses", {})
    for code in ("200", "201"):
        body = responses.get(code, {})
        content = body.get("content", {}).get("application/json", {})
        schema = content.get("schema")
        if schema:
            return _ts_type_for_schema(schema)
    return "void"


def _ts_path_expr(path: str, path_params: list[str]) -> str:
    """Render the runtime path as a TS template literal, interpolating path params."""
    expr = path
    for name in path_params:
        expr = expr.replace("{" + name + "}", "${" + name + "}")
    return "`" + expr + "`"


def _method_signature(op: dict) -> str:
    """The TS arrow-method param list for one operation (path params, then body)."""
    params: list[str] = [f"{p}: string" for p in op["path_params"]]
    if op["has_body"]:
        params.append("body: Record<string, unknown>")
    return ", ".join(params)


def _emit_method(op: dict) -> str:
    """One client method whose NAME == the operationId (the seam contract)."""
    sig = _method_signature(op)
    path_expr = _ts_path_expr(op["path"], op["path_params"])
    ret = op["response_type"]
    init_parts = [f'method: "{op["http_method"]}"']
    if op["has_body"]:
        init_parts.append("body: JSON.stringify(body)")
    init = ", ".join(init_parts)
    return (
        f"  async {op['operation_id']}({sig}): Promise<{ret}> {{\n"
        f"    return this.request<{ret}>({path_expr}, {{ {init} }});\n"
        f"  }}"
    )


def build_client_ts(doc: dict) -> str:
    """Render the full deterministic TS client module from the seam document.

    Pure function: same doc → identical string. The header carries the seam's
    ``info.version`` (content-derived ``spec-<hash>``) so the client is stamped with the
    exact seam it was generated from, never a wall-clock value.
    """
    info = doc.get("info", {})
    title = info.get("title", "API")
    version = info.get("version", "spec-unset")

    schemas: dict = doc.get("components", {}).get("schemas", {})
    interfaces = [
        _emit_interface(name, schemas[name]) for name in sorted(schemas.keys())
    ]

    ops = _operations(doc)
    methods = [_emit_method(op) for op in ops]

    header = (
        "// AUTO-GENERATED by RIG App Studio (A4_SAAS) — DO NOT EDIT.\n"
        f"// Source seam: server/openapi.json  ({title} {version})\n"
        "// Every method name equals an OpenAPI operationId (the byte-stable seam).\n"
        "// Deterministic + offline: regenerated from the seam, never hand-edited.\n"
    )

    interfaces_block = "\n\n".join(interfaces)
    methods_block = "\n\n".join(methods)

    client = f'''{header}
export interface ApiClientOptions {{
  baseUrl?: string;
  token?: string;
}}

{interfaces_block}

export class ApiClient {{
  private baseUrl: string;
  private token?: string;

  constructor(options: ApiClientOptions = {{}}) {{
    this.baseUrl = options.baseUrl ?? "";
    this.token = options.token;
  }}

  setToken(token: string): void {{
    this.token = token;
  }}

  private async request<T>(path: string, init: RequestInit): Promise<T> {{
    const headers: Record<string, string> = {{ "Content-Type": "application/json" }};
    if (this.token) {{
      headers["Authorization"] = `Bearer ${{this.token}}`;
    }}
    const res = await fetch(`${{this.baseUrl}}${{path}}`, {{ ...init, headers }});
    if (!res.ok) {{
      throw new Error(`API ${{init.method}} ${{path}} failed: ${{res.status}}`);
    }}
    if (res.status === 204) {{
      return undefined as T;
    }}
    return (await res.json()) as T;
  }}

{methods_block}
}}

export const operationIds = [
{_op_id_literal_block(ops)}
] as const;
'''
    return client


def _op_id_literal_block(ops: list[dict]) -> str:
    """A sorted TS string-literal array of every operationId (the seam manifest).

    Lets a consumer (and the regression gate) read the exact method set the client
    exposes, as data, directly from the generated artifact.
    """
    return "\n".join(f'  "{op["operation_id"]}",' for op in ops)


def operation_ids(doc: dict) -> list[str]:
    """Public helper: the sorted operationId set the client method-set must equal."""
    return [op["operation_id"] for op in _operations(doc)]


def _index_ts() -> str:
    return (
        "// AUTO-GENERATED by RIG App Studio (A4_SAAS) — DO NOT EDIT.\n"
        'export * from "./client";\n'
    )


def load_seam(target_dir: Path) -> dict:
    """Read + parse the backend's emitted OpenAPI seam. Raises if absent (the A4
    composition requires the A1 backend to have emitted it first)."""
    seam_path = Path(target_dir) / _SERVER / "openapi.json"
    if not seam_path.exists():
        raise FileNotFoundError(
            f"openapi_ts_client_emitter: seam not found at {seam_path}. "
            "The A1 backend must emit server/openapi.json before the TS client."
        )
    return json.loads(seam_path.read_text(encoding="utf-8"))


def emit(target_dir: Path) -> list[str]:
    """Generate the typed TS client from ``server/openapi.json``.

    Returns the sorted list of relative file paths written (under ``frontend/lib/api/``).
    Deterministic: identical seam bytes → identical client bytes.
    """
    target_dir = Path(target_dir)
    doc = load_seam(target_dir)

    files: list[str] = []

    def w(rel: str, content: str) -> None:
        path = target_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        files.append(rel)

    w(f"{_CLIENT_DIR}/client.ts", build_client_ts(doc))
    w(f"{_CLIENT_DIR}/index.ts", _index_ts())

    return sorted(files)


__all__ = ["build_client_ts", "operation_ids", "load_seam", "emit"]
