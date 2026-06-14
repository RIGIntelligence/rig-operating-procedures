"""fullstack.py — the bridge from an Authored Experience procedure to a running
full-stack app, via the existing `app_studio` generator.

The generator already exists and is complete (FastAPI backend + migrations + OpenAPI +
React frontend + typed TS client + billing, deterministic). This module does NOT
generate code. It maps a procedure to the right generator archetype, runs the existing
`AppStudio` pipeline, and returns a structured result an Authored Experience loop can
gate on. See docs/fullstack-rig-ops-spec.md for the verified finding and phase plan.

Design rules:
  - Additive only. `app_studio` is untouched (B3 brownfield discipline).
  - Only app-building procedures bridge to codegen. The authoring procedures
    (strategy/gtm/linkedin/perspective/phronema/etc.) are NOT app builders and raise
    if asked to emit code — a strategy decision does not become a React app.
"""
from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Optional

from app_studio.studio import AppStudio

# Procedure -> generator archetype.  None = the frontend-only path (no backend emitted).
PROCEDURE_ARCHETYPE: dict[str, Optional[str]] = {
    "website-arc": None,          # visitor-journey scenes -> marketing/landing frontend
    "interaction-score": None,    # foley/interaction layer -> frontend overlay
    "app-arc": "a4",              # protagonist journey -> full SaaS app (backend+frontend+billing)
    "build-slice": "a1",          # one capability slice -> targeted FastAPI backend
    "process-design": "a3",       # scored process -> automation/scheduler webapp
    "business-os-intake": "a1",   # 12-part model -> backend data model
}

# Authoring/analysis procedures — these never emit an app. Asking them to is a category error.
AUTHORING_ONLY: frozenset[str] = frozenset({
    "ae", "arc", "doctrine-check", "strategy-run", "gtm-run", "linkedin-run",
    "phronema-ingest", "perspective-blend", "hermes-doc",
    # memory architecture + Tier-1 collision procedures (harnesses/knowledge sets, not app builders)
    "checkpoint-cycle", "knowledge-immune-system", "phase-retrieval", "projection-lie-ledger",
    "session-apoptosis", "sealed-verdict-gate", "stare-decisis-packet", "cut-detector", "myelin-ledger",
})

# A handful of paths that, if present, prove a real full-stack tree (backend + frontend).
_BACKEND_MARKERS = ("server/app/main.py", "server/app/models", "server/alembic")
_FRONTEND_MARKERS = ("src/App.tsx", "src/main.tsx", "frontend/app")


def is_app_builder(procedure: str) -> bool:
    """True iff this procedure bridges to the full-stack generator."""
    return procedure in PROCEDURE_ARCHETYPE


def _tree_markers(root: Path, markers: tuple[str, ...]) -> list[str]:
    return [m for m in markers if (root / m).exists()]


def compute_gate(result: dict, archetype: Optional[str], verified: Optional[bool]) -> tuple[bool, str]:
    """Phase 4 — the FULL LOOP exit-test as a pure, checkable function.

    "Files written" is not "done". A builder run passes the gate only if:
      - the generator returned ok, AND
      - the right tiers exist on disk (full-stack archetype -> both backend+frontend;
        frontend-only -> frontend present), AND
      - if a build verification was requested, it went green.
    Returns (passed, reason). Reason names the first failing condition.
    """
    if not result.get("ok"):
        return False, f"generator status={result.get('status')} error={result.get('error')}"
    frontend_only = archetype in (None, "frontend-only")
    if frontend_only:
        if not result.get("frontend_present"):
            return False, "frontend-only archetype but no frontend on disk"
    else:
        if not result.get("fullstack"):
            return False, (
                f"full-stack archetype '{archetype}' but tree is not full-stack "
                f"(backend={result.get('backend_present')}, frontend={result.get('frontend_present')})"
            )
    if verified is False:
        return False, "build verification (tsc --noEmit + vite build) did not pass"
    return True, "ok"


def build_from_procedure(
    procedure: str,
    spec_text: str,
    out: Optional[str] = None,
    verify: bool = False,
) -> dict:
    """Run an app-building procedure through the existing generator.

    Returns a structured result the AE FULL LOOP can gate on:
      ok, procedure, archetype, target_dir, output_hash, status, file_count,
      backend_present, frontend_present, fullstack (both tiers), build_verified, error.

    Raises ValueError if `procedure` is an authoring-only procedure (not an app builder).
    """
    if procedure in AUTHORING_ONLY:
        raise ValueError(
            f"'{procedure}' is an authoring procedure, not an app builder. "
            f"It produces a decision/post/analysis, not running code. "
            f"App builders: {sorted(PROCEDURE_ARCHETYPE)}."
        )
    if procedure not in PROCEDURE_ARCHETYPE:
        raise ValueError(
            f"unknown procedure '{procedure}'. "
            f"App builders: {sorted(PROCEDURE_ARCHETYPE)}; "
            f"authoring-only: {sorted(AUTHORING_ONLY)}."
        )

    target = out or (tempfile.mkdtemp(prefix="rigfs-") + "/app")
    archetype = PROCEDURE_ARCHETYPE[procedure]

    payload: dict = {"spec_text": spec_text, "target_dir": target}
    if archetype:
        payload["archetype"] = archetype
    if verify:
        payload["verify_build"] = True
        payload["run_npm"] = True

    studio = AppStudio()
    result = studio.to_dict(studio.run(payload))

    root = Path(target)
    files = [p for p in root.rglob("*") if p.is_file()] if root.exists() else []
    backend = _tree_markers(root, _BACKEND_MARKERS)
    frontend = _tree_markers(root, _FRONTEND_MARKERS)
    verified = result.get("build_verification", {}).get("ok") if verify else None

    out = {
        "ok": result.get("status") == "ok",
        "procedure": procedure,
        "archetype": archetype or "frontend-only",
        "target_dir": target,
        "status": result.get("status"),
        "output_hash": result.get("output_hash"),
        "file_count": len(files),
        "backend_present": bool(backend),
        "frontend_present": bool(frontend),
        "fullstack": bool(backend) and bool(frontend),
        "backend_markers": backend,
        "frontend_markers": frontend,
        "build_verified": verified,
        "error": result.get("error"),
    }
    gate_passed, gate_reason = compute_gate(out, archetype, verified)
    out["gate_passed"] = gate_passed
    out["gate_reason"] = gate_reason
    return out


def _main(argv: Optional[list[str]] = None) -> int:
    import argparse
    import json
    import sys

    ap = argparse.ArgumentParser(
        prog="rig_ops.fullstack",
        description="Bridge an Authored Experience procedure to a running full-stack build.",
    )
    ap.add_argument("procedure", help="app builder: " + ", ".join(sorted(PROCEDURE_ARCHETYPE)))
    ap.add_argument("spec", help="the spec / authored output to build from")
    ap.add_argument("--out", default=None, help="output dir (default: temp)")
    ap.add_argument("--verify", action="store_true", help="run the build-verify gate (tsc + vite build)")
    args = ap.parse_args(argv)

    try:
        res = build_from_procedure(args.procedure, args.spec, out=args.out, verify=args.verify)
    except ValueError as e:
        print(json.dumps({"ok": False, "error": str(e)}, indent=2))
        return 2
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(_main())
