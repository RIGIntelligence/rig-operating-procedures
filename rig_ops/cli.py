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


def _cmd_data_stack(args) -> int:
    """Component 5 data stack (live Supabase). status | migrate | query "<q>" --scope S."""
    import json as _json
    try:
        from app_studio.db import get_conn
        from . import data_stack as ds
    except Exception as e:  # pragma: no cover
        print(_json.dumps({"error": f"data stack import failed: {e}"}))
        return 2
    conn = get_conn()
    if conn is None:
        print(_json.dumps({"live": False, "error": "no JIB_DATABASE_URL / Supabase connection"}))
        return 1
    from . import migrate, graph_rag, lattice
    try:
        if args.action == "migrate":
            applied = migrate.apply_all(conn)
            print(_json.dumps({"migrated": applied, "vector": ds.health(conn),
                               "graph": graph_rag.health(conn), "lattice": lattice.health(conn)}, indent=2))
        elif args.action == "query":
            if not args.q:
                print(_json.dumps({"error": "query requires a text argument"})); return 2
            hits = ds.hybrid_retrieve(conn, args.q, scope=args.scope, k=args.k)
            print(_json.dumps(hits, indent=2))
        else:  # status — aggregate live-readiness across all three layers
            print(_json.dumps({"vector": ds.health(conn), "graph": graph_rag.health(conn),
                               "lattice": lattice.health(conn)}, indent=2))
        return 0
    finally:
        conn.close()


def _cmd_graph(args) -> int:
    """GraphRAG (live): query "<q>" (unified retrieval) | neighbors <entity> (multi-hop)."""
    import json as _json
    from app_studio.db import get_conn
    from . import graph_rag as gr
    conn = get_conn()
    if conn is None:
        print(_json.dumps({"error": "no Supabase connection"})); return 1
    try:
        if args.action == "neighbors":
            print(_json.dumps(gr.neighbors(conn, args.text, args.scope, hops=args.hops), indent=2))
        else:  # query
            print(_json.dumps(gr.graph_retrieve(conn, args.text, scope=args.scope, k=args.k, hops=args.hops), indent=2))
        return 0
    finally:
        conn.close()


def _cmd_improve(args) -> int:
    """Seal a weekly ImprovementProofPacket to the live log (Component 6 improvement contract)."""
    import json as _json
    from app_studio.db import get_conn
    from . import lattice as L
    conn = get_conn()
    if conn is None:
        print(_json.dumps({"error": "no Supabase connection"})); return 1
    try:
        p = L.record_improvement(conn, procedure=args.procedure, primary_metric=args.metric,
                                 before=args.before, after=args.after)
        flagged = L.redesign_flagged(conn, args.procedure)
        print(_json.dumps({"sealed": p.summary(), "met": p.met, "redesign_flagged": flagged}, indent=2))
        return 0 if p.met else 1
    finally:
        conn.close()


def _cmd_ingest(args) -> int:
    """Argus ingestion: pull a corpus into the live stack through the provenance membrane."""
    import json as _json
    from app_studio.db import get_conn
    from . import ingestion, migrate
    conn = get_conn()
    if conn is None:
        print(_json.dumps({"error": "no Supabase connection"})); return 1
    try:
        migrate.apply_all(conn)
        r = ingestion.ingest_corpus(conn, args.root, scope=args.scope, provenance=args.provenance,
                                    glob=args.glob, max_files=args.max_files,
                                    build_graph=not args.no_graph)
        print(_json.dumps(r, indent=2))
        return 0
    finally:
        conn.close()


def _cmd_evolve_week(args) -> int:
    """Weekly +5x improvement cron: aggregate telemetry -> seal ImprovementProofPackets."""
    import json as _json
    from app_studio.db import get_conn
    from . import observability as obs, migrate
    conn = get_conn()
    if conn is None:
        print(_json.dumps({"error": "no Supabase connection"})); return 1
    try:
        migrate.apply_all(conn)
        if args.procedure:
            res = obs.run_weekly(conn, args.procedure, args.metric, args.this_week, args.last_week)
            results = [res]
        else:
            results = obs.run_weekly_all(conn, args.this_week, args.last_week)
        out = [{"procedure": r.procedure, "metric": r.primary_metric, "sealed": r.packet.summary(),
                "met": r.packet.met, "redesign_flagged": r.flagged_for_redesign} for r in results]
        print(_json.dumps({"weekly": out, "sealed_count": len(out)}, indent=2))
        return 0
    finally:
        conn.close()


def _cmd_retrofit(args) -> int:
    """Retrofit procedures to v2 — write a baseline conformant spec.yaml (json) per procedure to
    .rig/spec/<name>.json (Phases 8-12 made repeatable). This is SPEC conformance (declarations the
    CI gate checks); live-infra readiness (Supabase/GraphRAG/Qdrant/Argus/cron stood up) is a
    separate Gate-D axis and is NOT asserted here."""
    from . import conformance as C
    import json as _json

    targets = registry.builders() + registry.authors()
    if args.name:
        p = registry.get(args.name)
        if not p:
            print(f"unknown procedure '{args.name}'.", file=sys.stderr)
            return 2
        targets = [p]
    spec_dir = registry.REPO / ".rig" / "spec"
    spec_dir.mkdir(parents=True, exist_ok=True)
    # primary metric by kind: builders ship code (solve_rate); authors produce judged output (eval_pass_rate)
    written = []
    for p in targets:
        metric = "solve_rate" if p.kind == "builder" else "eval_pass_rate"
        approval = "B3" if p.kind == "builder" else "none"
        f = spec_dir / f"{p.name}.json"
        if f.exists() and not args.force:
            continue  # don't clobber a hand-tuned spec unless --force
        spec = C.default_v2_spec(p.name, primary_metric=metric, approval=approval)
        f.write_text(_json.dumps(spec, indent=2))
        written.append(p.name)
    print(f"retrofit: wrote {len(written)} v2 specs to {spec_dir} "
          f"({'forced' if args.force else 'skipped existing'}). Run `rig conformance` to verify.")
    return 0


def _cmd_conformance(args) -> int:
    """v2 six-component conformance dashboard over the registry.

    A procedure carries a v2 spec at .rig/spec/<name>.yaml (json or yaml) when retrofitted; absent
    that, it is reported NON-CONFORMANT on components 5-6 (honest: retrofit pending). --strict makes
    the exit code fail if any procedure is non-conformant (CI gate)."""
    from . import conformance as C
    import json as _json
    from pathlib import Path

    if args.name:
        names = [args.name] if registry.get(args.name) else []
        if not names:
            print(f"unknown procedure '{args.name}'.", file=sys.stderr)
            return 2
    else:
        names = [p.name for p in registry.PROCEDURES]

    spec_dir = registry.REPO / ".rig" / "spec"
    rows = []
    for name in names:
        f = spec_dir / f"{name}.json"
        spec = _json.loads(f.read_text()) if f.exists() else {}
        r = C.check(spec)
        rows.append((name, r))

    if args.json:
        print(_json.dumps([{"procedure": n, "conformant": r.conformant,
                            "missing": list(r.missing), "invalid": list(r.invalid)} for n, r in rows], indent=2))
    else:
        ok = sum(1 for _, r in rows if r.conformant)
        print(f"RIG OP Standard v2 conformance — {ok}/{len(rows)} conformant\n")
        for n, r in rows:
            mark = "OK " if r.conformant else "XX "
            detail = "" if r.conformant else "  " + r.summary()
            print(f"  {mark} {n:<26}{detail}")
    return 0 if (not args.strict or all(r.conformant for _, r in rows)) else 1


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

    p_conf = sub.add_parser("conformance", help="v2 six-component conformance dashboard")
    p_conf.add_argument("name", nargs="?", default=None, help="one procedure, or omit for all")
    p_conf.add_argument("--json", action="store_true")
    p_conf.add_argument("--strict", action="store_true", help="exit non-zero if any is non-conformant (CI gate)")
    p_conf.set_defaults(fn=_cmd_conformance)

    p_retro = sub.add_parser("retrofit", help="write baseline v2 specs (Phases 8-12) per procedure")
    p_retro.add_argument("name", nargs="?", default=None, help="one procedure, or omit for all")
    p_retro.add_argument("--force", action="store_true", help="overwrite existing specs")
    p_retro.set_defaults(fn=_cmd_retrofit)

    p_ds = sub.add_parser("data-stack", help="Component 5 live data stack (Supabase)")
    p_ds.add_argument("action", choices=["status", "migrate", "query"], default="status", nargs="?")
    p_ds.add_argument("q", nargs="?", default=None, help="query text (for `query`)")
    p_ds.add_argument("--scope", default="rig:doctrine", help="retrieval scope")
    p_ds.add_argument("--k", type=int, default=5)
    p_ds.set_defaults(fn=_cmd_data_stack)

    p_graph = sub.add_parser("graph", help="GraphRAG (live): query | neighbors")
    p_graph.add_argument("action", choices=["query", "neighbors"], default="query", nargs="?")
    p_graph.add_argument("text", help="query text, or an entity name for neighbors")
    p_graph.add_argument("--scope", default="rig:doctrine")
    p_graph.add_argument("--hops", type=int, default=2)
    p_graph.add_argument("--k", type=int, default=5)
    p_graph.set_defaults(fn=_cmd_graph)

    p_imp = sub.add_parser("improve", help="seal a weekly ImprovementProofPacket (Component 6)")
    p_imp.add_argument("procedure")
    p_imp.add_argument("--metric", default="solve_rate")
    p_imp.add_argument("--before", type=float, required=True)
    p_imp.add_argument("--after", type=float, required=True)
    p_imp.set_defaults(fn=_cmd_improve)

    p_ing = sub.add_parser("ingest", help="Argus: ingest a corpus into the live stack (membrane-gated)")
    p_ing.add_argument("root", help="corpus directory")
    p_ing.add_argument("--scope", default="rig:doctrine")
    p_ing.add_argument("--provenance", default="argus:filesystem")
    p_ing.add_argument("--glob", default="**/*.md")
    p_ing.add_argument("--max-files", type=int, default=None, dest="max_files")
    p_ing.add_argument("--no-graph", action="store_true", help="skip graph extraction")
    p_ing.set_defaults(fn=_cmd_ingest)

    p_ew = sub.add_parser("evolve-week", help="weekly +5x improvement cron (telemetry -> ImprovementProofPackets)")
    p_ew.add_argument("--procedure", default=None, help="one procedure, or omit for all with runs this week")
    p_ew.add_argument("--metric", default="solve_rate")
    p_ew.add_argument("--this-week", required=True, dest="this_week", help="ISO date, e.g. 2026-06-15")
    p_ew.add_argument("--last-week", required=True, dest="last_week", help="ISO date, e.g. 2026-06-08")
    p_ew.set_defaults(fn=_cmd_evolve_week)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
