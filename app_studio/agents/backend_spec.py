"""backend_spec.py — the backend data model the generator renders from (05 §3).

Frozen dataclasses. RIG-owned (D5): never a re-export of fastapi/sqlmodel types.
Isolated in its own file (05 §3) so spec_parser.py stays under the 800-line cap and
the backend model is a single cohesive object graph.

Object graph (05 §1, §3):
    BackendSpec
    ├── models:    tuple[ModelSpec, ...]
    │   └── fields: tuple[FieldSpec, ...]   (typed via FieldType)
    ├── schemas:   tuple[SchemaSpec, ...]   (named request/response DTOs — 05 §3)
    ├── endpoints: tuple[EndpointSpec, ...] (OpenAPI-bound; kind via EndpointKind)
    └── auth:      Optional[AuthSpec]

Lane: D3-RIG-APP-STUDIO-V1
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


# ---------------------------------------------------------------------------
# Closed type/kind enums (05 §3). str-Enum ⇒ serializes as its value.
# An unknown type/kind FAILS the parser — never AI-interpreted (det boundary).
# ---------------------------------------------------------------------------

class FieldType(str, Enum):
    """Closed enum (05 §3). An unknown type FAILS the parser — never AI-interpreted."""
    STRING   = "string"      # VARCHAR(max_length or 255)
    TEXT     = "text"
    INTEGER  = "integer"
    BIGINT   = "bigint"
    FLOAT    = "float"
    DECIMAL  = "decimal"     # money — never float
    BOOLEAN  = "boolean"
    DATETIME = "datetime"    # tz-aware
    DATE     = "date"
    UUID     = "uuid"
    JSON     = "json"        # jsonb on postgres
    ENUM     = "enum"        # paired with enum_values
    EMAIL    = "email"       # string + validator


class EndpointKind(str, Enum):
    """CRUD verbs + custom. CUSTOM is the ONLY kind that may carry an ai_slot."""
    LIST   = "list"      # GET collection (paginated)
    READ   = "read"      # GET one
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    CUSTOM = "custom"    # business logic — the only kind that may carry an ai_slot


# ---------------------------------------------------------------------------
# Field / Model (05 §3)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class FieldSpec:
    name: str                          # snake_case column name
    type: FieldType                    # closed FieldType enum
    nullable: bool = False
    unique: bool = False
    primary_key: bool = False
    default: Optional[str] = None      # rendered literal, NOT a Python value (det)
    foreign_key: Optional[str] = None  # "other_table.id"
    max_length: Optional[int] = None   # for string/text
    index: bool = False
    description: str = ""


@dataclass(frozen=True)
class ModelSpec:
    name: str                          # PascalCase entity name, e.g. "User"
    table_name: str                    # snake_case, e.g. "users"
    fields: tuple[FieldSpec, ...] = ()
    description: str = ""
    is_tenant_scoped: bool = False     # owner=client multi-tenant: row-level tenant_id
    soft_delete: bool = False          # adds deleted_at instead of hard DELETE
    timestamps: bool = True            # created_at / updated_at auto-managed


# ---------------------------------------------------------------------------
# SchemaSpec — named request/response DTOs EndpointSpec references by name (05 §3)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SchemaSpec:
    name: str                          # stable, e.g. "UserCreate" / "UserRead"
    fields: tuple[FieldSpec, ...] = () # projected/validated shape (reuses FieldType)
    based_on: Optional[str] = None     # ModelSpec.name this DTO derives from, if any
    description: str = ""


# ---------------------------------------------------------------------------
# EndpointSpec (05 §3)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EndpointSpec:
    method: str                        # GET | POST | PUT | PATCH | DELETE
    path: str                          # "/users/{id}" — OpenAPI path template
    operation_id: str                  # unique, stable ⇒ deterministic TS client method name
    model: Optional[str] = None        # ModelSpec.name this endpoint operates on
    kind: EndpointKind = EndpointKind.CUSTOM   # real enum member, never None
    request_model: Optional[str] = None    # named SchemaSpec for body
    response_model: Optional[str] = None   # named SchemaSpec for response
    auth_required: bool = True             # FAIL-CLOSED default (security)
    ai_slot: Optional[str] = None          # AISlotSpec.id IF body is AI-authored logic
    description: str = ""


# ---------------------------------------------------------------------------
# AuthSpec (05 §3) — authn/z policy, structural (D-FORK2)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AuthSpec:
    strategy: str = "jwt"              # jwt (V1) | session
    user_model: str = "User"           # which ModelSpec is the principal
    roles: tuple[str, ...] = ()        # role names for RBAC
    multi_tenant: bool = False         # pairs with owner=client + ModelSpec.is_tenant_scoped
    password_field: str = "hashed_password"   # never "password" — names the hashed col


# ---------------------------------------------------------------------------
# BackendSpec (05 §3, amended to carry `schemas`)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BackendSpec:
    models:    tuple[ModelSpec, ...] = ()
    schemas:   tuple[SchemaSpec, ...] = ()      # named request/response DTOs (05 §3)
    endpoints: tuple[EndpointSpec, ...] = ()
    auth:      Optional[AuthSpec] = None        # structural authn/z (D-FORK2)
    database:  str = "postgres"                 # postgres | sqlite (A1 spine default postgres)
    orm:       str = "sqlmodel"                 # sqlmodel (RIG-owned template target, D5)
    api_style: str = "rest"                     # rest (V1) | graphql (out of scope V1)
    cloud_target: str = "fly"                   # P6 — per-card cloud deploy target (golden path default)


# ---------------------------------------------------------------------------
# Canonical serialization (05 §9). None optionals emit as null; tuples → arrays.
# ---------------------------------------------------------------------------

def field_to_dict(f: "FieldSpec") -> dict:
    return {
        "name": f.name,
        "type": f.type.value,
        "nullable": f.nullable,
        "unique": f.unique,
        "primary_key": f.primary_key,
        "default": f.default,
        "foreign_key": f.foreign_key,
        "max_length": f.max_length,
        "index": f.index,
        "description": f.description,
    }


def model_to_dict(m: "ModelSpec") -> dict:
    return {
        "name": m.name,
        "table_name": m.table_name,
        "fields": [field_to_dict(f) for f in m.fields],
        "description": m.description,
        "is_tenant_scoped": m.is_tenant_scoped,
        "soft_delete": m.soft_delete,
        "timestamps": m.timestamps,
    }


def schema_to_dict(s: "SchemaSpec") -> dict:
    return {
        "name": s.name,
        "fields": [field_to_dict(f) for f in s.fields],
        "based_on": s.based_on,
        "description": s.description,
    }


def endpoint_to_dict(e: "EndpointSpec") -> dict:
    return {
        "method": e.method,
        "path": e.path,
        "operation_id": e.operation_id,
        "model": e.model,
        "kind": e.kind.value,
        "request_model": e.request_model,
        "response_model": e.response_model,
        "auth_required": e.auth_required,
        "ai_slot": e.ai_slot,
        "description": e.description,
    }


def auth_to_dict(a: "AuthSpec") -> dict:
    return {
        "strategy": a.strategy,
        "user_model": a.user_model,
        "roles": list(a.roles),
        "multi_tenant": a.multi_tenant,
        "password_field": a.password_field,
    }


def backend_to_dict(b: "BackendSpec") -> dict:
    """Serialize a BackendSpec to a canonical, byte-stable dict (05 §9)."""
    return {
        "models": [model_to_dict(m) for m in b.models],
        "schemas": [schema_to_dict(s) for s in b.schemas],
        "endpoints": [endpoint_to_dict(e) for e in b.endpoints],
        "auth": auth_to_dict(b.auth) if b.auth is not None else None,
        "database": b.database,
        "orm": b.orm,
        "api_style": b.api_style,
        "cloud_target": b.cloud_target,
    }


__all__ = [
    "FieldType",
    "EndpointKind",
    "FieldSpec",
    "ModelSpec",
    "SchemaSpec",
    "EndpointSpec",
    "AuthSpec",
    "BackendSpec",
    "field_to_dict",
    "model_to_dict",
    "schema_to_dict",
    "endpoint_to_dict",
    "auth_to_dict",
    "backend_to_dict",
]
