"""Standalone CLI for RIG App Studio.

Deterministic, self-contained: turns a one-paragraph app spec into a real
Vite + TS scaffold (spec_parser → scaffold → routes → components → readme →
deploy advice). No monorepo, no API keys, no network.

Usage:
    python -m app_studio build --spec "A task tracker with a Dashboard page and a Tasks page. Uses supabase." --out ./generated/myapp
    python -m app_studio parse --spec "..."          # show the parsed AppSpec only
    python -m app_studio --dry-run build --spec "..." # plan only, write nothing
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

    p_parse = sub.add_parser("parse", help="Parse a spec into an AppSpec and print it.")
    p_parse.add_argument("--spec", required=True)

    args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    if not args.cmd:
        parser.print_help()
        return 2

    if args.cmd == "parse":
        spec = parse_spec(args.spec)
        _emit(spec.to_dict() if hasattr(spec, "to_dict") else vars(spec))
        return 0

    # build
    if args.dry_run:
        spec = parse_spec(args.spec)
        plan = spec.to_dict() if hasattr(spec, "to_dict") else vars(spec)
        _emit({"dry_run": True, "would_build": plan})
        return 0

    target = args.out or (tempfile.mkdtemp() + "/app")
    studio = AppStudio()
    out = studio.run({"spec_text": args.spec, "target_dir": target})
    payload = studio.to_dict(out)
    payload["target_dir"] = target
    _emit(payload)
    return 0 if payload.get("status") == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
