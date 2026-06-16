"""g06_exact_pins — exact-pinned dependencies (KPI item 8, reproducible CI/CD).

Content-bound. Asserts the generated pyproject.toml pins every dependency to an
EXACT version: no caret (^), tilde (~), 'latest', or comparison range
(>=, <=, >, <). A floating pin breaks byte-reproducibility, so a planted loose pin
makes this gate RED. Also asserts fastapi is exact-pinned (the load-bearing dep).
"""
from __future__ import annotations

from ..proof import STATUS_FAIL, STATUS_PASS, STATUS_SKIP, GateResult, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G06.exact-pins"
GATE_VERSION = "1.0.0"

_LOOSE_TOKENS = ("^", "~", "latest", ">=", "<=", ">", "<", "*")


def _scan_pyproject(text: str) -> tuple[list[str], bool]:
    """Return (offenses, saw_fastapi_exact). Offenses are loose-pin lines."""
    offenses: list[str] = []
    saw_fastapi_exact = False
    in_deps = False
    for i, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if s.startswith("dependencies"):
            in_deps = True
            continue
        if in_deps:
            if s == "]":
                in_deps = False
                continue
            if not s or s.startswith("#"):
                continue
            if any(tok in s for tok in _LOOSE_TOKENS):
                offenses.append(f"pyproject.toml:{i}: loose pin: {s}")
            if "fastapi==" in s:
                saw_fastapi_exact = True
    return offenses, saw_fastapi_exact


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-pin-lint", notes="not-applicable: no backend server tree",
            )
        pyproject = ctx.server_dir / "pyproject.toml"
        if not pyproject.exists():
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
                blocking=True, exit_code=1, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-pin-lint", notes="pyproject.toml missing",
            )
        offenses, saw_fastapi = _scan_pyproject(pyproject.read_text(encoding="utf-8"))
        if not saw_fastapi:
            offenses.append("pyproject.toml: fastapi not exact-pinned")

    status = STATUS_PASS if not offenses else STATUS_FAIL
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=status, blocking=True,
        exit_code=0 if not offenses else len(offenses), bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*offenses),
        tool_name="rig-pin-lint", tool_version=GATE_VERSION,
        notes=("all deps exact-pinned" if not offenses
               else f"{len(offenses)} loose pins: {offenses[:3]}"),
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
