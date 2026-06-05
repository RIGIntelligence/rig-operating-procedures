"""g02_lint — RIG-owned static lint of the generated server source.

Content-bound. Flags forbidden runtime patterns the generated backend must never
contain (a real, non-vacuous lint — a planted offender makes this gate RED):
  - a naive `datetime.now()` with no tz arg (the tz bug 016 guards) in a model
  - `eval(` / `exec(` calls (code-injection smell in generated code)
  - a bare `except:` clause (silent error swallow — coding-style violation)

Offline, stdlib `ast` only. This is the lint floor; ruff/eslint would deepen it,
but this floor runs everywhere with zero install and is exit-code-bound.
"""
from __future__ import annotations

import ast

from ..proof import GateResult, STATUS_PASS, STATUS_FAIL, STATUS_SKIP, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G02.lint"
GATE_VERSION = "1.0.0"


def _lint_source(rel: str, src: str) -> list[str]:
    """Return a list of lint offenses (str) for one file. Empty == clean."""
    offenses: list[str] = []
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        return [f"{rel}: syntax error {exc}"]
    for node in ast.walk(tree):
        # naive datetime.now() — no args, no keywords (a tz-naive default).
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "now" and not node.args and not node.keywords:
                offenses.append(f"{rel}:{node.lineno}: naive datetime.now()")
        # eval/exec calls.
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in ("eval", "exec"):
                offenses.append(f"{rel}:{node.lineno}: forbidden {node.func.id}()")
        # bare except.
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            offenses.append(f"{rel}:{node.lineno}: bare except")
    return offenses


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-ast-lint", notes="not-applicable: no backend server tree",
            )
        offenses: list[str] = []
        n = 0
        for py in sorted(ctx.server_dir.rglob("*.py")):
            n += 1
            rel = py.relative_to(ctx.server_dir).as_posix()
            offenses.extend(_lint_source(rel, py.read_text(encoding="utf-8")))

    status = STATUS_PASS if not offenses else STATUS_FAIL
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=status, blocking=True,
        exit_code=0 if not offenses else len(offenses), bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*offenses, str(n)),
        tool_name="rig-ast-lint", tool_version=GATE_VERSION,
        notes=(f"{n} files lint-clean" if not offenses
               else f"{len(offenses)} offenses: {offenses[:3]}"),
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
