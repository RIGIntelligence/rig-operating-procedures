"""api_spec_parser.py — derive a typed BackendSpec from spec text. DETERMINISTIC.

Zone Z0. Keyword + regex extraction only — no LLM, no wall-clock. Same input text
always yields the same BackendSpec, so the whole backend pipeline downstream stays
byte-reproducible (the C1/C2-Tier-1 contract).

It maps detected entity nouns to `ModelSpec`s (every model gets an `id` UUID PK and
the standard timestamps), then derives the canonical CRUD `EndpointSpec` set per
model (list/read/create/update/delete) with stable, sorted `operation_id`s so the
OpenAPI seam and the TS client are deterministic.

The unknown-type rule (05 §3 / FORK-2): field types come from the CLOSED FieldType
enum via a fixed keyword map; a noun that does not resolve falls back to STRING (a
typed default), never to an AI "interpretation".

Lane: D3-RIG-APP-STUDIO-V1 (P2).
"""
from __future__ import annotations

import re

from ..backend_spec import (
    BackendSpec,
    ModelSpec,
    FieldSpec,
    EndpointSpec,
    EndpointKind,
    FieldType,
    AuthSpec,
)

# Keywords that signal the spec wants authentication. Kept local so derive_backend
# has no AppSpec dependency; mirrors the spec_parser auth-integration detection.
_AUTH_KEYWORDS = ("auth", "login", "sign in", "sign up", "register", "jwt", "session")


def _wants_auth(spec_text: str) -> bool:
    lowered = (spec_text or "").lower()
    return any(kw in lowered for kw in _AUTH_KEYWORDS)


# ---------------------------------------------------------------------------
# Entity extraction
# ---------------------------------------------------------------------------

# Singular → (PascalName, table_name). Closed map keeps derivation deterministic and
# bounded; a noun not here is title-cased and naively pluralized. Order is irrelevant
# (we sort the result), but the values are frozen.
_KNOWN_ENTITIES: dict[str, tuple[str, str]] = {
    "note": ("Note", "notes"),
    "task": ("Task", "tasks"),
    "todo": ("Task", "tasks"),
    "tag": ("Tag", "tags"),
    "user": ("User", "users"),
    "customer": ("Customer", "customers"),
    "lead": ("Lead", "leads"),
    "contact": ("Contact", "contacts"),
    "project": ("Project", "projects"),
    "ticket": ("Ticket", "tickets"),
    "order": ("Order", "orders"),
    "product": ("Product", "products"),
    "post": ("Post", "posts"),
    "comment": ("Comment", "comments"),
    "event": ("Event", "events"),
    "item": ("Item", "items"),
    "invoice": ("Invoice", "invoices"),
    "message": ("Message", "messages"),
    "board": ("Board", "boards"),
    "card": ("Card", "cards"),
}

# noun → FieldType. Closed, deterministic; unmatched → STRING (typed default).
_FIELD_TYPE_HINTS: dict[str, FieldType] = {
    "email": FieldType.EMAIL,
    "name": FieldType.STRING,
    "title": FieldType.STRING,
    "description": FieldType.TEXT,
    "body": FieldType.TEXT,
    "content": FieldType.TEXT,
    "count": FieldType.INTEGER,
    "quantity": FieldType.INTEGER,
    "price": FieldType.DECIMAL,
    "amount": FieldType.DECIMAL,
    "total": FieldType.DECIMAL,
    "active": FieldType.BOOLEAN,
    "completed": FieldType.BOOLEAN,
    "done": FieldType.BOOLEAN,
    "status": FieldType.STRING,
    "created": FieldType.DATETIME,
    "due": FieldType.DATETIME,
}

_WORD_RE = re.compile(r"[a-z][a-z0-9]+")


def _detect_entities(text: str) -> list[tuple[str, str]]:
    """Return a sorted, de-duplicated list of (PascalName, table_name) entities.

    Sorting by PascalName makes the model/router/migration order deterministic and
    independent of where the noun appeared in the prose.
    """
    lowered = text.lower()
    found: dict[str, tuple[str, str]] = {}
    for word in _WORD_RE.findall(lowered):
        singular = word[:-1] if word.endswith("s") and word[:-1] in _KNOWN_ENTITIES else word
        if singular in _KNOWN_ENTITIES:
            name, table = _KNOWN_ENTITIES[singular]
            found[name] = (name, table)
    if not found:
        # Always emit at least one resource so the backend is a real, bootable API.
        found["Item"] = ("Item", "items")
    return [found[k] for k in sorted(found)]


def _default_fields_for(name: str) -> tuple[FieldSpec, ...]:
    """Deterministic default field set for an entity: id (UUID PK) + a typed
    'title' or 'name' string + an optional 'description' text. timestamps are
    handled by ModelSpec.timestamps (the emitter renders created_at/updated_at)."""
    label_field = "name" if name in ("User", "Customer", "Contact", "Tag") else "title"
    return (
        FieldSpec(
            name="id",
            type=FieldType.UUID,
            primary_key=True,
            default="gen_random_uuid()",
            description="Primary key.",
        ),
        FieldSpec(
            name=label_field,
            type=_FIELD_TYPE_HINTS.get(label_field, FieldType.STRING),
            nullable=False,
            max_length=255,
            description="Human-readable label.",
        ),
        FieldSpec(
            name="description",
            type=FieldType.TEXT,
            nullable=True,
            description="Optional long-form text.",
        ),
    )


def _crud_endpoints(model: str, table: str) -> tuple[EndpointSpec, ...]:
    """The canonical 5 CRUD endpoints for a model, in stable order.

    operation_ids are content-derived from the table name so the OpenAPI seam and
    the generated TS client method names are deterministic. All CRUD endpoints are
    auth_required (fail-closed default, 05 §3).
    """
    return (
        EndpointSpec(
            method="GET", path=f"/{table}", operation_id=f"list_{table}",
            model=model, kind=EndpointKind.LIST, response_model=f"{model}Read",
            description=f"List {table} (paginated).",
        ),
        EndpointSpec(
            method="POST", path=f"/{table}", operation_id=f"create_{table}",
            model=model, kind=EndpointKind.CREATE,
            request_model=f"{model}Create", response_model=f"{model}Read",
            description=f"Create a {model}.",
        ),
        EndpointSpec(
            method="GET", path=f"/{table}/{{id}}", operation_id=f"read_{table}",
            model=model, kind=EndpointKind.READ, response_model=f"{model}Read",
            description=f"Read one {model} by id.",
        ),
        EndpointSpec(
            method="PUT", path=f"/{table}/{{id}}", operation_id=f"update_{table}",
            model=model, kind=EndpointKind.UPDATE,
            request_model=f"{model}Update", response_model=f"{model}Read",
            description=f"Update a {model}.",
        ),
        EndpointSpec(
            method="DELETE", path=f"/{table}/{{id}}", operation_id=f"delete_{table}",
            model=model, kind=EndpointKind.DELETE,
            description=f"Delete a {model}.",
        ),
    )


def derive_backend(spec_text: str, app_name: str = "App") -> BackendSpec:
    """Derive a deterministic BackendSpec from free-form spec text.

    Same text → byte-identical BackendSpec. Models and endpoints are sorted by a
    stable key so prose order can never perturb the output.
    """
    if not isinstance(spec_text, str):
        raise ValueError("spec_text must be a string")

    entities = _detect_entities(spec_text or app_name)

    models = tuple(
        ModelSpec(
            name=name,
            table_name=table,
            fields=_default_fields_for(name),
            description=f"{name} entity.",
            timestamps=True,
        )
        for name, table in entities
    )

    endpoints: list[EndpointSpec] = []
    for name, table in entities:
        endpoints.extend(_crud_endpoints(name, table))
    # Stable global ordering by operation_id (defensive; already grouped per model).
    endpoints.sort(key=lambda e: e.operation_id)

    # Structural authz (02 §7): when the spec opts into auth, attach a default
    # JWT AuthSpec so the generator emits the auth dependency seam on mutating
    # routes. The verdict is deterministic (keyword detection, no AI).
    auth = AuthSpec() if _wants_auth(spec_text) else None

    return BackendSpec(
        models=models,
        endpoints=tuple(endpoints),
        auth=auth,
        database="postgres",
        orm="sqlmodel",
        api_style="rest",
    )


__all__ = ["derive_backend"]
