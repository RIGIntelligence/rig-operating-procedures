"""g08_migration_shape — safe-migration shape gate (04 §2 G03 / 03.1.5 G6, ISC-3).

Content-bound. Proves the expand→backfill→contract discipline at the gate layer:
**a single revision may never mix a destructive op into its `upgrade()`**. The
generator is expand-only by construction (migration_emitter emits CREATE-only
upgrades, DROP never), so this gate is GREEN on every legitimately-generated app —
and RED the instant a destructive migration appears, whether planted, hand-edited,
or emitted by a future regression in the generator. A static byte-hash alone does
NOT catch this (a deterministically-emitted destructive migration replays
byte-identically and sails through G05); only a shape inspection does.

The check is AST-based, not substring: a string/comment mention of "drop_table"
does not trip it; a real `op.drop_table(...)` call inside `upgrade()` does. This
mirrors the no-AI lint's import-vs-text discipline (a green result is meaningful,
not vacuous).

Destructive ops flagged inside `upgrade()` (the expand phase must add, never remove):
  - op.drop_table / op.drop_column / op.drop_index / op.drop_constraint
  - op.rename_table  (a rename is a contract-phase op — separate, later revision)
  - op.alter_column(..., new_column_name=...)  (an in-place rename)

Why upgrade()-only: a `downgrade()` is allowed to be destructive (that is its job);
the safety property is that the FORWARD migration of a single revision is additive,
so an image rollback is decoupled from a schema rollback (ISC-4).
"""
from __future__ import annotations

import ast

from ..proof import STATUS_FAIL, STATUS_PASS, STATUS_SKIP, GateResult, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G08.migration-shape"
GATE_VERSION = "1.0.0"

# op.<name>(...) calls that REMOVE or RENAME schema — forbidden in an expand-phase
# upgrade(). A rename is a contract-phase concern (do it in a later, reviewed rev).
_DESTRUCTIVE_OPS = frozenset(
    {"drop_table", "drop_column", "drop_index", "drop_constraint", "rename_table"}
)
# alter_column carrying a rename kwarg is an in-place rename (destructive shape).
_RENAME_KW = "new_column_name"


def _scan_upgrade(rel: str, src: str) -> list[str]:
    """Return destructive-op offenses found inside the file's upgrade() function.

    Parses the module; locates the `upgrade` FunctionDef; walks ONLY its body so a
    destructive op in downgrade() (allowed) is never flagged. AST-based: a string
    literal or comment naming a drop op is irrelevant — only a real call counts.
    """
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        # An unparseable migration is itself a hard failure (it cannot run).
        return [f"{rel}: migration is not valid Python ({exc})"]

    upgrade = next(
        (n for n in tree.body
         if isinstance(n, ast.FunctionDef) and n.name == "upgrade"),
        None,
    )
    if upgrade is None:
        return [f"{rel}: no upgrade() function (a migration must define upgrade())"]

    offenses: list[str] = []
    for node in ast.walk(upgrade):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        # match op.<name>(...)  (and a bare drop_table(...) if imported directly)
        name = None
        if isinstance(func, ast.Attribute):
            name = func.attr
        elif isinstance(func, ast.Name):
            name = func.id
        if name in _DESTRUCTIVE_OPS:
            offenses.append(f"{rel}:{node.lineno}: destructive op in upgrade(): {name}()")
        elif name == "alter_column":
            if any(kw.arg == _RENAME_KW for kw in node.keywords):
                offenses.append(
                    f"{rel}:{node.lineno}: in-place column rename in upgrade(): alter_column(new_column_name=...)"
                )
    return offenses


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-migration-lint",
                notes="not-applicable: no backend server tree",
            )
        versions = ctx.server_dir / "alembic" / "versions"
        if not versions.exists():
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
                blocking=True, exit_code=1, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-migration-lint",
                notes="alembic/versions/ missing (no migration chain to verify)",
            )
        migrations = [
            p for p in sorted(versions.rglob("*.py"))
            if p.is_file() and not p.is_symlink() and p.name != "__init__.py"
        ]
        if not migrations:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_FAIL,
                blocking=True, exit_code=1, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-migration-lint",
                notes="no migration revisions found in alembic/versions/",
            )
        offenses: list[str] = []
        for mig in migrations:
            rel = mig.relative_to(ctx.server_dir).as_posix()
            offenses.extend(_scan_upgrade(rel, mig.read_text(encoding="utf-8")))

    status = STATUS_PASS if not offenses else STATUS_FAIL
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=status, blocking=True,
        exit_code=0 if not offenses else len(offenses), bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*offenses, str(len(migrations))),
        tool_name="rig-migration-lint", tool_version=GATE_VERSION,
        notes=(f"{len(migrations)} migration(s): expand-only, no destructive upgrade op"
               if not offenses
               else f"{len(offenses)} unsafe migration op(s): {offenses[:3]}"),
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
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


if __name__ == "__main__":
    import sys
    sys.exit(main())
