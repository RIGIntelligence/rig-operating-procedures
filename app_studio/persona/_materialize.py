"""_materialize.py — turn authored harness specs (JSON) into sealed persona harnesses on disk.

Internal build helper: takes a list of harness-spec dicts (as authored by the vertical-personas
workflow) and writes each as a real sealed harness under experts/<id>/, then registers it. Idempotent
(skips ids already in the registry). Not part of the runtime API — a one-shot materializer.

Usage: python -m app_studio.persona._materialize <specs.json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
EXPERTS = HERE / "experts"
REGISTRY = HERE / "registries" / "persona_registry.yaml"

_DOCS = {
    "soul_md": "soul.md", "identity_md": "identity.md", "output_contract_md": "output-contract.md",
    "workflows_md": "workflows.md", "gates_md": "gates.md",
}


def materialize(spec: dict) -> str:
    pid = spec["id"]
    d = EXPERTS / pid
    (d / "experience_library").mkdir(parents=True, exist_ok=True)
    layer = spec.get("layer", "A")
    persona = {
        "id": pid,
        "layer": layer,
        "modeled_on": spec["modeled_on"],
        "bms_ceiling": float(spec["bms_ceiling"]),
        "tool_allowlist": list(spec["tool_allowlist"]),
        "memory_scope": spec.get("memory_scope", f"experts/{pid}/experience_library"),
        "marketplace": {"visibility": "builtin", "version": "0.1.0",
                        "tier": spec.get("tier", f"Layer-{layer}")},
    }
    (d / "PERSONA.yaml").write_text(yaml.safe_dump(persona, sort_keys=False), encoding="utf-8")
    for key, fname in _DOCS.items():
        (d / fname).write_text(str(spec[key]).rstrip() + "\n", encoding="utf-8")
    methods = spec.get("methods") or []
    if methods:
        (d / "procedural.yaml").write_text(
            yaml.safe_dump({"methods": [{"name": m["name"], "steps": list(m["steps"])} for m in methods]},
                           sort_keys=False), encoding="utf-8")
    (d / "experience_library" / "README.md").write_text(
        f"# {pid} vertical experience library (corpus bound at build-out)\n", encoding="utf-8")
    return pid


def register(pids: list[str]) -> None:
    t = REGISTRY.read_text(encoding="utf-8")
    for pid in pids:
        if pid not in t:
            t = t.rstrip() + f"\n  {pid}:\n    source: builtin\n    dir: ../experts/{pid}\n"
    REGISTRY.write_text(t, encoding="utf-8")


def main(argv: list[str]) -> int:
    specs = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    if isinstance(specs, dict):
        specs = [specs]
    pids = [materialize(s) for s in specs]
    register(pids)
    print(json.dumps({"materialized": pids, "count": len(pids)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
