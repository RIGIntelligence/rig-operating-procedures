"""g_authz — the OWASP authz / IDOR static gate (04 §8 → spec gate id ``G14.authz``).

Folds the 01-Q-R miss *"OWASP authz/IDOR gate."* D2 + structural authz make the gate
ENFORCEABLE statically: the generator wires ``Depends(require_auth)`` onto every mutating
route at the TEMPLATE level (server/app/routers/*.py), so the AI can never emit an
unauthenticated mutation. This gate proves that structure actually holds in the EMITTED
bytes — it is the standing guard that a future template/edit cannot silently drop an
authz dependency off a state-changing route.

WHAT IT ASSERTS (content-bound, AST — never a substring; comments/strings can't fool it):
  1. Auth applicability — if the backend declares NO auth (no ``deps.py`` / no
     ``require_auth``), the build opted out of auth and the gate is NOT-APPLICABLE
     (honest SKIP, non-blocking). It never invents a requirement the spec didn't ask for.
  2. For an auth-bearing backend: EVERY mutating route handler (decorated
     ``@router.post`` / ``.put`` / ``.delete`` / ``.patch``) MUST carry
     ``Depends(require_auth)`` in its decorator ``dependencies=[...]`` list. A mutating
     route missing it is an OWASP API1/API5 hole → the gate is RED and names the route.
  3. Read routes (``.get``) are NOT required to carry it (read is not a mutation); this
     mirrors the structural-authz contract (02 §7) and keeps the gate honest — it asserts
     the real invariant, not a stricter fabricated one.
  4. owner == client (multi-tenant, D7 Axis 2): the schema-per-tenant scoping middleware
     (``server/app/tenant_scope.py`` with a ``TenantScopeMiddleware`` + a validated
     tenant-id) MUST be present. A client build without tenant scoping is an IDOR/BOLA
     cross-tenant hole → RED. RIG-internal builds do not require it.

NON-VACUITY: stripping a ``Depends(require_auth)`` off a mutating route turns the gate
RED (asserted in regression). The gate is content-bound (``bound_to`` = artifact hash),
blocking, exit-code-bound. SKIP (no-auth opt-out) is a DISTINCT status, never a PASS.

OWASP mapping: API1:2023 (Broken Object Level Authorization / IDOR) + API5:2023 (Broken
Function Level Authorization). Static authorization-layer proof; the data-layer tenant
isolation probe (G10) is its runtime sibling.

Lane: D3-RIG-APP-STUDIO-V1 (deferred-gap closure).
"""
from __future__ import annotations

import ast
from pathlib import Path

from ..proof import STATUS_FAIL, STATUS_PASS, STATUS_SKIP, GateResult, evidence_hash
from ._context import GateContext, _Timer

GATE_ID = "G14.authz"
GATE_VERSION = "1.0.0"

# HTTP verbs that mutate state — every one of these MUST carry the authz dependency
# when the backend opts into auth (OWASP API1/API5). GET is read-only and exempt.
_MUTATING_VERBS = frozenset({"post", "put", "delete", "patch"})
_AUTH_DEP_NAME = "require_auth"


def _backend_has_auth(server_dir: Path) -> bool:
    """True iff the generated backend declared an auth seam (deps.py + require_auth).

    Mirrors the generator's own ``has_auth`` switch: when the spec opts out of auth, no
    deps.py / require_auth is emitted and the structural-authz requirement does not apply.
    """
    deps = server_dir / "app" / "deps.py"
    if not deps.exists():
        return False
    try:
        tree = ast.parse(deps.read_text(encoding="utf-8"))
    except SyntaxError:
        return False
    return any(
        isinstance(node, ast.FunctionDef) and node.name == _AUTH_DEP_NAME
        for node in ast.walk(tree)
    )


def _decorator_verb(dec: ast.expr) -> str | None:
    """Return the lowercased HTTP verb of a ``@router.<verb>(...)`` decorator, else None."""
    call = dec if isinstance(dec, ast.Call) else None
    if call is None or not isinstance(call.func, ast.Attribute):
        return None
    return call.func.attr.lower()


def _decorator_has_require_auth(dec: ast.Call) -> bool:
    """True iff the decorator's ``dependencies=[...]`` contains ``Depends(require_auth)``.

    AST-exact: we look for a keyword ``dependencies`` whose value is a list containing a
    ``Depends(require_auth)`` call. A bare mention of the name in a comment/string can
    never satisfy this — it must be the actual dependency expression.
    """
    for kw in dec.keywords:
        if kw.arg != "dependencies" or not isinstance(kw.value, (ast.List, ast.Tuple)):
            continue
        for elt in kw.value.elts:
            if (
                isinstance(elt, ast.Call)
                and isinstance(elt.func, ast.Name)
                and elt.func.id == "Depends"
                and len(elt.args) == 1
                and isinstance(elt.args[0], ast.Name)
                and elt.args[0].id == _AUTH_DEP_NAME
            ):
                return True
    return False


def _scan_router_file(path: Path) -> list[str]:
    """Return offenses: mutating routes in ``path`` missing Depends(require_auth)."""
    offenses: list[str] = []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError as exc:
        return [f"{path.name}: unparseable ({exc})"]

    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for dec in node.decorator_list:
            verb = _decorator_verb(dec)
            if verb not in _MUTATING_VERBS:
                continue
            # dec is a @router.<verb>(...) Call by construction of _decorator_verb.
            if not _decorator_has_require_auth(dec):  # type: ignore[arg-type]
                offenses.append(
                    f"{path.name}:{node.name}: {verb.upper()} route missing "
                    f"Depends(require_auth) — OWASP API1/API5 hole"
                )
    return offenses


def _tenant_scoping_present(server_dir: Path) -> bool:
    """True iff the schema-per-tenant scoping middleware is emitted (owner=client)."""
    ts = server_dir / "app" / "tenant_scope.py"
    if not ts.exists():
        return False
    try:
        tree = ast.parse(ts.read_text(encoding="utf-8"))
    except SyntaxError:
        return False
    has_mw = any(
        isinstance(node, ast.ClassDef) and node.name == "TenantScopeMiddleware"
        for node in ast.walk(tree)
    )
    has_validator = any(
        isinstance(node, ast.FunctionDef) and node.name in ("_valid_tenant", "tenant_schema")
        for node in ast.walk(tree)
    )
    return has_mw and has_validator


def _owner_is_client(owner: str) -> bool:
    return (owner or "").strip().lower().replace("-", "_") == "client"


def run(ctx: GateContext) -> GateResult:
    bound = ctx.artifact_sha256()
    with _Timer() as t:
        if not ctx.has_backend:
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-authz-lint",
                notes="not-applicable: no backend server tree (no API surface to authorize)",
            )
        server_dir = ctx.server_dir
        if not _backend_has_auth(server_dir):
            return GateResult(
                gate_id=GATE_ID, gate_version=GATE_VERSION, status=STATUS_SKIP,
                blocking=False, exit_code=0, bound_to=bound, duration_ms=t.ms,
                tool_name="rig-authz-lint",
                notes="not-applicable: backend opted out of auth (no require_auth seam) — "
                      "HONEST SKIP (not a pass): no authz requirement was declared",
            )

        routers_dir = server_dir / "app" / "routers"
        offenses: list[str] = []
        router_files = sorted(routers_dir.glob("*.py")) if routers_dir.exists() else []
        # A backend that declared auth but emitted no routers cannot prove the invariant.
        concrete = [p for p in router_files if p.name != "__init__.py"]
        if not concrete:
            offenses.append("no concrete router module found — cannot verify authz on routes")
        for rf in concrete:
            offenses.extend(_scan_router_file(rf))

        # owner=client → tenant scoping middleware is mandatory (IDOR/BOLA cross-tenant).
        if _owner_is_client(ctx.owner) and not _tenant_scoping_present(server_dir):
            offenses.append(
                "owner=client build is missing server/app/tenant_scope.py "
                "(TenantScopeMiddleware + tenant-id validation) — cross-tenant IDOR/BOLA risk"
            )

    status = STATUS_PASS if not offenses else STATUS_FAIL
    return GateResult(
        gate_id=GATE_ID, gate_version=GATE_VERSION, status=status, blocking=True,
        exit_code=0 if not offenses else len(offenses), bound_to=bound, duration_ms=t.ms,
        evidence_sha256=evidence_hash(*offenses),
        tool_name="rig-authz-lint", tool_version=GATE_VERSION,
        notes=("every mutating route carries Depends(require_auth)"
               + ("; tenant scoping present (owner=client)" if _owner_is_client(ctx.owner) else "")
               if not offenses
               else f"{len(offenses)} authz offense(s): {offenses[:3]}"),
    )


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser(description="OWASP authz/IDOR static gate")
    p.add_argument("--artifact", required=True)
    p.add_argument("--archetype", default="A1_BACKEND")
    p.add_argument("--owner", default="RIG-internal")
    a = p.parse_args(argv)
    res = run(GateContext(target_dir=Path(a.artifact), archetype=a.archetype, owner=a.owner))
    print(res.to_dict())
    return 0 if res.status == STATUS_PASS else (res.exit_code or 1)


__all__ = ["run", "GATE_ID", "GATE_VERSION"]


if __name__ == "__main__":
    import sys
    sys.exit(main())
