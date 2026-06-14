"""cli.py — the `rig` command. The RIG Operating Procedures surface.

  rig list                       list all procedures (builders + authors)
  rig build <name> "<spec>"      run a BUILDER -> emits a running full-stack tree
  rig doctrine <name>            print a procedure's harness + loop (for an agent to run)

Builders bridge to the existing app_studio full-stack generator (rig_ops.fullstack).
Authors are harness/loop doctrines an agent executes; `rig doctrine` prints them.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from . import registry
from .fullstack import build_from_procedure


def _cmd_list(args) -> int:
    builders = registry.builders()
    authors = registry.authors()
    if args.json:
        out = {
            "builders": [{"name": p.name, "archetype": p.archetype or "frontend-only",
                          "summary": p.summary} for p in builders],
            "authors": [{"name": p.name, "summary": p.summary} for p in authors],
        }
        print(json.dumps(out, indent=2))
        return 0
    print("BUILDERS  (rig build <name> \"<spec>\"  ->  running full-stack code)")
    for p in builders:
        print(f"  {p.name:<20} [{(p.archetype or 'frontend'):<9}] {p.summary}")
    print("\nAUTHORS   (rig doctrine <name>  ->  harness + loop for an agent to run)")
    for p in authors:
        print(f"  {p.name:<20} {p.summary}")
    return 0


def _cmd_build(args) -> int:
    p = registry.get(args.name)
    if p is None:
        print(json.dumps({"ok": False, "error": f"unknown procedure '{args.name}'. Try `rig list`."}, indent=2))
        return 2
    if p.kind != "builder":
        print(json.dumps({
            "ok": False,
            "error": f"'{args.name}' is an authoring procedure, not a builder. "
                     f"It produces a decision/post/analysis, not code. Use `rig doctrine {args.name}`.",
        }, indent=2))
        return 2
    try:
        res = build_from_procedure(args.name, args.spec, out=args.out, verify=args.verify)
    except ValueError as e:
        print(json.dumps({"ok": False, "error": str(e)}, indent=2))
        return 2
    print(json.dumps(res, indent=2))
    # Phase 4: exit reflects the FULL LOOP exit-test, not just "files written".
    return 0 if res.get("gate_passed") else 1


def _cmd_doctrine(args) -> int:
    p = registry.get(args.name)
    if p is None:
        print(f"unknown procedure '{args.name}'. Try `rig list`.", file=sys.stderr)
        return 2
    print(registry.doctrine_text(args.name))
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="rig", description="RIG Operating Procedures surface.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="list all procedures")
    p_list.add_argument("--json", action="store_true")
    p_list.set_defaults(fn=_cmd_list)

    p_build = sub.add_parser("build", help="run a builder -> running full-stack code")
    p_build.add_argument("name", help="builder procedure (see `rig list`)")
    p_build.add_argument("spec", help="the spec / authored output to build from")
    p_build.add_argument("--out", default=None, help="output dir (default: temp)")
    p_build.add_argument("--verify", action="store_true", help="run the build-verify gate (tsc + vite build)")
    p_build.set_defaults(fn=_cmd_build)

    p_doc = sub.add_parser("doctrine", help="print a procedure's harness + loop")
    p_doc.add_argument("name", help="procedure name (see `rig list`)")
    p_doc.set_defaults(fn=_cmd_doctrine)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
