"""g01_typecheck — every generated server .py compiles (real exit code).

Content-bound: binds to the artifact tree hash. Uses py_compile (stdlib) so the
gate runs offline with no third-party dependency — a syntax/compile error in any
generated module is a real, non-zero verdict (a bad fixture makes this gate RED).

This is the typecheck floor: the generated FastAPI server must at minimum be valid,
importable-shaped Python. (mypy/pyright would deepen this; py_compile is the floor
that runs everywhere with zero install.)
"""
from __future__ import annotations

import py_compile

from ..proof import STATUS_FAIL, STATUS_PASS, STATUS_SKIP, GateResult, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G01.typecheck"
GATE_VERSION = "1.0.0"


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="py_compile", notes="not-applicable: no backend server tree",
            )
        py_files = sorted(ctx.server_dir.rglob("*.py"))
        failures: list[str] = []
        for py in py_files:
            try:
                py_compile.compile(str(py), doraise=True)
            except py_compile.PyCompileError as exc:
                failures.append(f"{py.name}: {exc}")

    status = STATUS_PASS if not failures else STATUS_FAIL
    exit_code = 0 if not failures else len(failures)
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=status, blocking=True,
        exit_code=exit_code, bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*failures, str(len(py_files))),
        tool_name="py_compile", tool_version="stdlib",
        notes=(f"{len(py_files)} files compiled" if not failures
               else f"{len(failures)} compile failures: {failures[:3]}"),
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    from pathlib import Path
    p = argparse.ArgumentParser()
    p.add_argument("--artifact", required=True)
    p.add_argument("--archetype", default="A1_BACKEND")
    p.add_argument("--owner", default="RIG-internal")
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype=a.archetype, owner=a.owner))
    print(res.to_dict())
    return res.exit_code if res.status != STATUS_PASS else 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
