"""g07_schema_valid — the OpenAPI seam is valid + unique (04 §2 G07, 03.1.1 / D2).

Content-bound. The OpenAPI document is the deterministic boundary every other
archetype consumes (the byte-stable TS-client seam). This gate asserts:
  1. server/openapi.json exists and parses as JSON.
  2. openapi == "3.1.0".
  3. every operationId is present and UNIQUE (a duplicate/empty id breaks the seam).
  4. there is at least one path and the health operation is advertised.

A malformed/duplicate-opid seam makes this gate RED.
"""
from __future__ import annotations

import json

from ..proof import STATUS_FAIL, STATUS_PASS, STATUS_SKIP, GateResult, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G07.schema-valid"
GATE_VERSION = "1.0.0"


def _validate(doc: dict) -> list[str]:
    errors: list[str] = []
    if doc.get("openapi") != "3.1.0":
        errors.append(f"openapi version != 3.1.0 (got {doc.get('openapi')!r})")
    paths = doc.get("paths")
    if not isinstance(paths, dict) or not paths:
        errors.append("no paths in OpenAPI doc")
        return errors
    op_ids: list[str] = []
    for path, ops in paths.items():
        if not isinstance(ops, dict):
            continue
        for verb, op in ops.items():
            if not isinstance(op, dict):
                continue
            oid = op.get("operationId")
            if not oid:
                errors.append(f"{verb.upper()} {path}: missing operationId")
            else:
                op_ids.append(oid)
    if len(op_ids) != len(set(op_ids)):
        dupes = sorted({o for o in op_ids if op_ids.count(o) > 1})
        errors.append(f"duplicate operationIds: {dupes}")
    if "health" not in op_ids:
        errors.append("no 'health' operation advertised")
    return errors


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        seam = ctx.server_dir / "openapi.json"
        if not ctx.has_backend or not seam.exists():
            if not ctx.has_backend:
                return GateResult(
                    gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                    blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                    tool_name="rig-openapi-validate",
                    notes="not-applicable: no backend server tree",
                )
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
                blocking=True, exit_code=1, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-openapi-validate", notes="openapi.json missing",
            )
        try:
            doc = json.loads(seam.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
                blocking=True, exit_code=1, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-openapi-validate", notes=f"openapi.json invalid JSON: {exc}",
            )
        errors = _validate(doc)

    status = STATUS_PASS if not errors else STATUS_FAIL
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=status, blocking=True,
        exit_code=0 if not errors else len(errors), bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*errors),
        tool_name="rig-openapi-validate", tool_version=GATE_VERSION,
        notes=("OpenAPI 3.1 seam valid, unique opids" if not errors
               else f"{len(errors)} seam errors: {errors[:3]}"),
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True)
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype="A1_BACKEND", owner="RIG-internal"))
    print(res.to_dict())
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


if __name__ == "__main__":
    import sys
    sys.exit(main())
