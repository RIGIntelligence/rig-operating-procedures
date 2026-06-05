"""_types.py — deterministic FieldType -> Python/SQLAlchemy mappings + naming.

Zone Z0. A CLOSED mapping over the FieldType enum (05 §3). An unknown FieldType is
impossible by construction (the enum is closed); this module just maps each member
to its Python annotation and SQLAlchemy column type. No AI, no wall-clock.

Lane: D3-RIG-APP-STUDIO-V1 (P2).
"""
from __future__ import annotations

import re

from ..backend_spec import FieldType, FieldSpec

# FieldType -> Python type annotation used in the SQLModel field.
PY_TYPE: dict[FieldType, str] = {
    FieldType.STRING: "str",
    FieldType.TEXT: "str",
    FieldType.INTEGER: "int",
    FieldType.BIGINT: "int",
    FieldType.FLOAT: "float",
    FieldType.DECIMAL: "Decimal",
    FieldType.BOOLEAN: "bool",
    FieldType.DATETIME: "datetime",
    FieldType.DATE: "datetime",
    FieldType.UUID: "uuid.UUID",
    FieldType.JSON: "dict",
    FieldType.ENUM: "str",
    FieldType.EMAIL: "str",
}

# FieldType -> SQLAlchemy column constructor (rendered into the Alembic migration).
SA_TYPE: dict[FieldType, str] = {
    FieldType.STRING: "sa.String(length={length})",
    FieldType.TEXT: "sa.Text()",
    FieldType.INTEGER: "sa.Integer()",
    FieldType.BIGINT: "sa.BigInteger()",
    FieldType.FLOAT: "sa.Float()",
    FieldType.DECIMAL: "sa.Numeric(precision=12, scale=2)",
    FieldType.BOOLEAN: "sa.Boolean()",
    FieldType.DATETIME: "sa.DateTime(timezone=True)",
    FieldType.DATE: "sa.Date()",
    FieldType.UUID: "sa.Uuid()",
    FieldType.JSON: "sa.JSON()",
    FieldType.ENUM: "sa.String(length=64)",
    FieldType.EMAIL: "sa.String(length=320)",
}


def py_annotation(field: FieldSpec) -> str:
    return PY_TYPE[field.type]


def sa_column_type(field: FieldSpec) -> str:
    tmpl = SA_TYPE[field.type]
    if "{length}" in tmpl:
        return tmpl.format(length=field.max_length or 255)
    return tmpl


def needs_decimal(field_list) -> bool:
    return any(f.type == FieldType.DECIMAL for f in field_list)


_SNAKE_RE = re.compile(r"(?<!^)(?=[A-Z])")


def module_name_for(model_name: str) -> str:
    """PascalCase model name -> snake_case module/file stem (e.g. User -> user)."""
    return _SNAKE_RE.sub("_", model_name).lower()


__all__ = [
    "PY_TYPE",
    "SA_TYPE",
    "py_annotation",
    "sa_column_type",
    "needs_decimal",
    "module_name_for",
]
