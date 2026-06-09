"""Standalone CLI for RIG App Studio.

Deterministic, self-contained: turns a one-paragraph app spec into a real
Vite + TS scaffold (spec_parser → scaffold → routes → components → readme →
deploy advice). No monorepo, no API keys, no network.

Usage:
    python -m app_studio build --spec "A task tracker with a Dashboard page and a Tasks page. Uses supabase." --out ./generated/myapp
    python -m app_studio parse --spec "..."          # show the parsed AppSpec only
    python -m app_studio --dry-run build --spec "..." # plan only, write nothing

Operate lane (P5 — the generate/operate split; ARMING is the only outward concept):
    python -m app_studio arm-status --app ./generated/myapp
    python -m app_studio arm --target deploy --app ./generated/myapp   # typed APPROVE <run_id>, no --yes
    python -m app_studio disarm --target deploy --app ./generated/myapp
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile

from .studio import AppStudio
from .agents.spec_parser import parse as parse_spec


def _emit(obj: object) -> None:
    print(json.dumps(obj, indent=2, default=str))


def _operate_cmd(args) -> int:
    """Dispatch the arm / disarm / arm-status verbs (P5 operate lane).

    ARMING is Gate-D-gated: a typed ``APPROVE <run_id>`` is required and there is NO
    --yes bypass. If --approval is not supplied, the user is prompted to type it. Arming
    UNLOCKS the outward path; it never deploys (the emitted ProofPacket records
    outward_action_taken=false). Returns 0 on success, non-zero (REFUSED) otherwise.
    """
    from pathlib import Path
    from .operate import (
        arm as _arm, disarm as _disarm, arm_status as _arm_status,
        ApprovalRequired, ArmError, expected_approval_phrase,
    )
    from .agents.operate import ops_manifest as _ops

    app_dir = Path(args.app)

    try:
        if args.cmd == "arm-status":
            result = _arm_status(app_dir)
            _emit(result.to_dict())
            return 0 if result.ok else 1

        if args.cmd == "disarm":
            result = _disarm(app_dir, args.target, run_id=getattr(args, "run", None))
            _emit(result.to_dict())
            return 0 if result.ok else 1

        # arm — Gate D. Resolve the run id the approval must bind to, then require the
        # exact typed phrase. No --yes / non-interactive bypass exists.
        try:
            manifest = _ops.load_manifest(app_dir)
        except FileNotFoundError:
            _emit({"ok": False, "action": "arm", "error": f"no ops bundle at {app_dir}"})
            return 1
        run_id = getattr(args, "run", None) or manifest.get("app", "") or "unknown"

        approval = getattr(args, "approval", None)
        if approval is None:
            phrase = expected_approval_phrase(run_id)
            sys.stderr.write(
                f"Gate D — arming {args.target!r} for run {run_id}.\n"
                f"This UNLOCKS the outward path (it does NOT deploy). To proceed, type exactly:\n"
                f"  {phrase}\n> "
            )
            sys.stderr.flush()
            try:
                approval = sys.stdin.readline().rstrip("\n")
            except (EOFError, KeyboardInterrupt):
                approval = ""

        result = _arm(app_dir, args.target, approval=approval, run_id=run_id)
        _emit(result.to_dict())
        return 0 if result.ok else 1

    except ApprovalRequired as exc:
        _emit({"ok": False, "action": args.cmd, "refused": "approval_required", "error": str(exc)})
        return 1
    except ArmError as exc:
        _emit({"ok": False, "action": args.cmd, "refused": "arm_error", "error": str(exc)})
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="app_studio",
        description="RIG App Studio — deterministic spec→app generator.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Plan only; write nothing.")
    sub = parser.add_subparsers(dest="cmd")

    p_build = sub.add_parser("build", help="Generate a scaffold from a spec.")
    p_build.add_argument("--spec", required=True)
    p_build.add_argument("--out", default=None, help="Target dir (default: temp dir).")
    p_build.add_argument(
        "--archetype", default=None,
        help="Archetype: A1_BACKEND | A2_AI_PRODUCT | A3_AUTOMATION | A4_SAAS "
             "(also accepts a1/a2/a3/a4/backend/ai/automation/saas). A backend-bearing "
             "archetype emits the DORMANT operate bundle. Omit for the frontend-only path.",
    )
    p_build.add_argument(
        "--owner", default=None, help="owner flag: RIG-internal (default) | client (D7 Axis 2).",
    )
    p_build.add_argument(
        "--verify-build", action="store_true",
        help=(
            "After generation, install npm deps and run the G09 frontend-build gate "
            "(tsc --noEmit + vite build). Writes artifacts/build_verification.json. "
            "Requires node/npm on PATH. Status: PASS | FAIL | TSC_UNAVAILABLE (honest, "
            "never counts as pass). Generation stays deterministic; this is a verification "
            "step, not part of the offline core."
        ),
    )
    p_build.add_argument(
        "--design", default=None, metavar="PATH",
        help=(
            "Path to a design token file (design.md or .json). Accepted formats: "
            "a fenced ```json block, or key: value lines. Supported keys: "
            "primary_color / primary, font_family_sans / font, border_radius / radius. "
            "Missing file → hard error. No flag → today's theme defaults (byte-stable)."
        ),
    )
    p_build.add_argument(
        "--ai", action="store_true",
        help=(
            "Enable the AI lift tier (Intent Architect spec comprehension). "
            "Uses claude-sonnet-4-6, cost-capped at $0.10/run, sha256-cached. "
            "Falls back to deterministic baseline if the model is unavailable. "
            "Writes artifacts/ai_receipts/spec_lift.json."
        ),
    )

    p_parse = sub.add_parser("parse", help="Parse a spec into an AppSpec and print it.")
    p_parse.add_argument("--ai", action="store_true",
                         help="Enable AI lift when parsing (shows lifted AppSpec).")
    p_parse.add_argument("--spec", required=True)

    # --- Operate lane (P5) — arm / disarm / arm-status -------------------------- #
    # ARMING is the ONLY outward concept and it is Gate-D-gated: a typed `APPROVE <run_id>`
    # is REQUIRED and there is NO --yes / non-interactive bypass flag (by design).
    p_arm = sub.add_parser("arm", help="Arm one operate target (Gate D: typed APPROVE <run_id>).")
    p_arm.add_argument("--target", required=True, help="deploy | compose | iac")
    p_arm.add_argument("--app", required=True, help="The generated app dir (holds ops.manifest.json).")
    p_arm.add_argument("--run", default=None, help="Run id the approval binds to (default: app slug).")
    p_arm.add_argument("--approval", default=None,
                       help="The typed phrase 'APPROVE <run_id>'. If omitted, you are prompted. "
                            "There is NO --yes bypass.")

    p_disarm = sub.add_parser("disarm", help="Disarm one operate target (ARMED→DORMANT; no approval needed).")
    p_disarm.add_argument("--target", required=True, help="deploy | compose | iac")
    p_disarm.add_argument("--app", required=True)
    p_disarm.add_argument("--run", default=None)

    p_status = sub.add_parser("arm-status", help="Show the operate bundle's arm state (read-only).")
    p_status.add_argument("--app", required=True)

    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    if not args.cmd:
        parser.print_help()
        return 2

    if args.cmd == "parse":
        spec = parse_spec(args.spec)
        _emit(spec.to_dict() if hasattr(spec, "to_dict") else vars(spec))
        return 0

    if args.cmd in ("arm", "disarm", "arm-status"):
        return _operate_cmd(args)

    # build
    if args.dry_run:
        spec = parse_spec(args.spec)
        plan = spec.to_dict() if hasattr(spec, "to_dict") else vars(spec)
        _emit({"dry_run": True, "would_build": plan})
        return 0

    target = args.out or (tempfile.mkdtemp() + "/app")
    studio = AppStudio()
    run_payload: dict = {"spec_text": args.spec, "target_dir": target}
    if getattr(args, "archetype", None):
        run_payload["archetype"] = args.archetype
    if getattr(args, "owner", None):
        run_payload["owner"] = args.owner
    if getattr(args, "design", None):
        run_payload["design_file"] = args.design
    if getattr(args, "verify_build", False):
        run_payload["verify_build"] = True
        run_payload["run_npm"] = True  # g09 needs node_modules; install first
    if getattr(args, "ai", False):
        run_payload["ai_lift"] = True
    out = studio.run(run_payload)
    payload = studio.to_dict(out)
    payload["target_dir"] = target
    _emit(payload)
    return 0 if payload.get("status") == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
