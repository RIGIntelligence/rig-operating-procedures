"""python -m app_studio.persona — operate the RIG Persona OS from the command line.

A self-contained CLI surface over the persona modules (separate from the shared rigapp CLI):
    python -m app_studio.persona list                 # registry: ids + layers + seal
    python -m app_studio.persona show <persona-id>    # harness + methods + memory layers
    python -m app_studio.persona spawn <persona-id> [--tool T ...]   # spawn under the law -> ProofPacket
Exit 0 on success; 2 on a refused/invalid spawn (the law held).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .evidence import PersistentEvidenceStore
from .ingest import ingest_file
from .loader import AuthorityOverreach, spawn
from .memory import memory_stack
from .procedural import method_names
from .recall import governed_recall
from .registry import PersonaNotFound, PersonaRegistry
from .schema import HarnessInvalid

_DEFAULT_REGISTRY = Path(__file__).with_name("registries") / "persona_registry.yaml"


def _registry(args) -> PersonaRegistry:
    return PersonaRegistry.load(args.registry)


def _cmd_list(args) -> int:
    reg = _registry(args)
    rows = []
    for pid in reg.ids():
        try:
            s = spawn(pid, reg)
            rows.append({"id": pid, "layer": s.harness.layer, "bms_ceiling": s.harness.bms_ceiling,
                         "tools": list(s.harness.tool_allowlist), "seal": s.harness.harness_sha256[:12]})
        except (PersonaNotFound, HarnessInvalid) as exc:
            rows.append({"id": pid, "error": str(exc)})
    print(json.dumps({"signature": reg.signature[:12], "count": len(rows), "personas": rows}, indent=2))
    return 0


def _cmd_show(args) -> int:
    reg = _registry(args)
    try:
        s = spawn(args.persona_id, reg)
    except (PersonaNotFound, HarnessInvalid, AuthorityOverreach) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    mem = memory_stack(s)
    print(json.dumps({
        "id": s.harness.id, "layer": s.harness.layer, "modeled_on": s.harness.modeled_on,
        "bms_ceiling": s.harness.bms_ceiling, "memory_scope": s.harness.memory_scope,
        "tool_allowlist": list(s.harness.tool_allowlist), "seal": s.harness.harness_sha256,
        "methods": list(method_names(s)), "memory_layers": mem.layers_live(),
    }, indent=2))
    return 0


def _cmd_spawn(args) -> int:
    reg = _registry(args)
    try:
        s = spawn(args.persona_id, reg, requested_tools=tuple(args.tool or ()))
    except PersonaNotFound as exc:
        print(json.dumps({"decision": "not_found", "error": str(exc)}))
        return 2
    except (HarnessInvalid, AuthorityOverreach) as exc:
        print(json.dumps({"decision": "refused", "error": str(exc)}))
        return 2
    print(json.dumps({"decision": s.proof.decision, "grantedTools": list(s.granted_tools),
                      "proof": s.proof.to_dict()}, indent=2))
    return 0


def _cmd_ingest(args) -> int:
    """Ingest a real file into a persona's persistent, scope-bound semantic memory (L3)."""
    reg = _registry(args)
    try:
        s = spawn(args.persona_id, reg)
    except (PersonaNotFound, HarnessInvalid, AuthorityOverreach) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    store = PersistentEvidenceStore()
    chunks = ingest_file(args.path, source_kind=args.kind, store=store,
                         scope=s.harness.memory_scope)
    print(json.dumps({"ok": True, "persona": s.harness.id, "scope": s.harness.memory_scope,
                      "source": str(args.path), "chunks_ingested": len(chunks)}, indent=2))
    return 0


def _cmd_recall(args) -> int:
    """Recall grounded claims from a persona's persistent memory — scope-firewalled."""
    reg = _registry(args)
    try:
        s = spawn(args.persona_id, reg)
    except (PersonaNotFound, HarnessInvalid, AuthorityOverreach) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}))
        return 2
    out = governed_recall(s, PersistentEvidenceStore(), args.query, query_type=args.query_type)
    print(json.dumps({"persona": s.harness.id, "query": args.query, "hits": len(out),
                      "claims": [{"text": c.text[:200], "source": c.source.pointer if c.source else None}
                                 for c in out[:10]]}, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m app_studio.persona", description="RIG Persona OS")
    p.add_argument("--registry", default=str(_DEFAULT_REGISTRY))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list registered personas").set_defaults(fn=_cmd_list)
    sh = sub.add_parser("show", help="show a persona's harness + methods + memory layers")
    sh.add_argument("persona_id")
    sh.set_defaults(fn=_cmd_show)
    sp = sub.add_parser("spawn", help="spawn a persona under the law")
    sp.add_argument("persona_id")
    sp.add_argument("--tool", action="append", help="request a tool (repeatable)")
    sp.set_defaults(fn=_cmd_spawn)
    ig = sub.add_parser("ingest", help="ingest a real file into a persona's persistent memory")
    ig.add_argument("persona_id")
    ig.add_argument("path")
    ig.add_argument("--kind", default="doc", help="source kind (book/sop/doc/code/paper)")
    ig.set_defaults(fn=_cmd_ingest)
    rc = sub.add_parser("recall", help="recall grounded claims from a persona's persistent memory")
    rc.add_argument("persona_id")
    rc.add_argument("query")
    rc.add_argument("--query-type", default="fact_check")
    rc.set_defaults(fn=_cmd_recall)
    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
