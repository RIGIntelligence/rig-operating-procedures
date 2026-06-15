"""mcp.py — MCP server for the RIG Operating Procedures surface.

Exposes the same capability as the `rig` CLI as MCP tools, so any MCP client
(Claude, Cursor, Hermes, Codex) can call them:

  rig_list()                          -> the procedure catalog (builders + authors)
  rig_build(procedure, spec, ...)     -> run a builder, return the generated full-stack tree result
  rig_doctrine(procedure)             -> the procedure's harness + loop text

Run:  python -m rig_ops.mcp        (stdio transport)

The tool logic lives in plain functions (_list/_build/_doctrine) so it is unit-testable
without instantiating a server. The FastMCP wiring is built lazily in serve().
"""
from __future__ import annotations

import json
from typing import Optional

from . import registry
from .fullstack import build_from_procedure


def _list() -> str:
    out = {
        "builders": [{"name": p.name, "archetype": p.archetype or "frontend-only",
                      "summary": p.summary} for p in registry.builders()],
        "authors": [{"name": p.name, "summary": p.summary} for p in registry.authors()],
    }
    return json.dumps(out, indent=2)


def _build(procedure: str, spec: str, out: str = "", verify: bool = False) -> str:
    p = registry.get(procedure)
    if p is None:
        return json.dumps({"ok": False, "error": f"unknown procedure '{procedure}'"})
    if p.kind != "builder":
        return json.dumps({
            "ok": False,
            "error": f"'{procedure}' is an authoring procedure, not a builder; "
                     f"call rig_doctrine('{procedure}') instead.",
        })
    try:
        res = build_from_procedure(procedure, spec, out=out or None, verify=verify)
    except ValueError as e:
        return json.dumps({"ok": False, "error": str(e)})
    return json.dumps(res, indent=2)


def _doctrine(procedure: str) -> str:
    if registry.get(procedure) is None:
        return f"unknown procedure '{procedure}'"
    return registry.doctrine_text(procedure)


def _conformance(procedure: str = "") -> str:
    """v2 six-component conformance verdict for one procedure, or all if blank."""
    from . import conformance as C
    from pathlib import Path
    spec_dir = registry.REPO / ".rig" / "spec"
    names = [procedure] if procedure else [p.name for p in registry.PROCEDURES]
    out = []
    for name in names:
        if registry.get(name) is None:
            out.append({"procedure": name, "error": "unknown"})
            continue
        f = spec_dir / f"{name}.json"
        spec = json.loads(f.read_text()) if f.exists() else {}
        r = C.check(spec)
        out.append({"procedure": name, "conformant": r.conformant,
                    "must_not_run": r.must_not_run, "missing": list(r.missing),
                    "invalid": list(r.invalid)})
    return json.dumps(out if procedure == "" else out[0], indent=2)


def serve() -> None:
    """Build the FastMCP server and run it over stdio."""
    from mcp.server.fastmcp import FastMCP

    server = FastMCP("rig-ops")

    @server.tool()
    def rig_list() -> str:
        """List all RIG Operating Procedures — builders (emit full-stack code) and authors (harness/loop)."""
        return _list()

    @server.tool()
    def rig_build(procedure: str, spec: str, out: str = "", verify: bool = False) -> str:
        """Run a BUILDER procedure (app-arc, build-slice, process-design, website-arc,
        interaction-score, business-os-intake) -> generates a running full-stack tree.
        Returns the result (fullstack flag, file_count, backend/frontend markers, output_hash)."""
        return _build(procedure, spec, out=out, verify=verify)

    @server.tool()
    def rig_doctrine(procedure: str) -> str:
        """Return a procedure's harness + full loop text, for an agent to execute
        (use for authoring procedures: strategy-run, gtm-run, linkedin-run, etc.)."""
        return _doctrine(procedure)

    @server.tool()
    def rig_conformance(procedure: str = "") -> str:
        """RIG OP Standard v2 six-component conformance verdict for a procedure (or all if blank).
        must_not_run=true means the procedure is missing a mandatory component and may not run."""
        return _conformance(procedure)

    @server.tool()
    def rig_data_stack(action: str = "status", query: str = "", scope: str = "rig:doctrine") -> str:
        """Component 5 live data stack (Supabase). action=status -> health; action=query + query text
        -> hybrid (vector+keyword) retrieval within scope. Returns JSON."""
        try:
            from app_studio.db import get_conn
            from . import data_stack as ds
        except Exception as e:
            return json.dumps({"error": str(e)})
        conn = get_conn()
        if conn is None:
            return json.dumps({"live": False, "error": "no Supabase connection"})
        try:
            if action == "query" and query:
                return json.dumps(ds.hybrid_retrieve(conn, query, scope=scope, k=5), indent=2)
            return json.dumps(ds.health(conn), indent=2)
        finally:
            conn.close()

    @server.tool()
    def rig_graph(action: str = "query", text: str = "", scope: str = "rig:doctrine", hops: int = 2) -> str:
        """Component 5 GraphRAG (live). action=query -> unified RetrievalScore recall (reasons over
        relations); action=neighbors + an entity name -> multi-hop graph traversal. Returns JSON."""
        try:
            from app_studio.db import get_conn
            from . import graph_rag as gr
        except Exception as e:
            return json.dumps({"error": str(e)})
        conn = get_conn()
        if conn is None:
            return json.dumps({"error": "no Supabase connection"})
        try:
            if action == "neighbors" and text:
                return json.dumps(gr.neighbors(conn, text, scope, hops=hops), indent=2)
            return json.dumps(gr.graph_retrieve(conn, text, scope=scope, k=5, hops=hops), indent=2)
        finally:
            conn.close()

    @server.tool()
    def rig_ingest(root: str, scope: str = "rig:doctrine", provenance: str = "argus:filesystem") -> str:
        """Argus ingestion (live): pull a filesystem corpus into the data stack through the
        provenance membrane (documents->chunks->embeddings + graph). Idempotent. Returns counts."""
        try:
            from app_studio.db import get_conn
            from . import ingestion, migrate
        except Exception as e:
            return json.dumps({"error": str(e)})
        conn = get_conn()
        if conn is None:
            return json.dumps({"error": "no Supabase connection"})
        try:
            migrate.apply_all(conn)
            return json.dumps(ingestion.ingest_corpus(conn, root, scope=scope, provenance=provenance), indent=2)
        finally:
            conn.close()

    @server.tool()
    def rig_evolve_week(this_week: str, last_week: str, procedure: str = "", metric: str = "solve_rate") -> str:
        """Weekly +5x improvement cron (live): aggregate run telemetry across two weeks and seal
        ImprovementProofPackets. Omit procedure to run all with runs this week. Dates are ISO (YYYY-MM-DD)."""
        try:
            from app_studio.db import get_conn
            from . import observability as obs, migrate
        except Exception as e:
            return json.dumps({"error": str(e)})
        conn = get_conn()
        if conn is None:
            return json.dumps({"error": "no Supabase connection"})
        try:
            migrate.apply_all(conn)
            if procedure:
                res = [obs.run_weekly(conn, procedure, metric, this_week, last_week)]
            else:
                res = obs.run_weekly_all(conn, this_week, last_week)
            return json.dumps([{"procedure": r.procedure, "sealed": r.packet.summary(),
                                "met": r.packet.met, "redesign_flagged": r.flagged_for_redesign} for r in res], indent=2)
        finally:
            conn.close()

    server.run()


if __name__ == "__main__":
    serve()
