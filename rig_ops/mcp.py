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

    server.run()


if __name__ == "__main__":
    serve()
