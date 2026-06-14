#!/usr/bin/env python3
"""Append the FULL-STACK CODEGEN block to each builder command file.

Builders emit running code via the rig_ops bridge. This makes that step concrete in
the command doctrine itself. Idempotent: skips a file that already carries the block.
Re-run the installer afterward to propagate into the Hermes/Claude/Codex skills.
"""
from __future__ import annotations
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from rig_ops import registry
MARK = "## FULL-STACK CODEGEN"

BLOCK = """

---

{mark} (this is a builder)

This procedure emits **running code**, not just a plan. Once the harness has designed the
transformation and named the spec, the IMPLEMENT step calls the generator bridge — it does
NOT hand-write the app:

```bash
rig build {name} "<the spec you authored>" --out ./out --verify
```

or via MCP: `rig_build(procedure="{name}", spec="...", verify=true)`.

Routing: `{name}` -> archetype **{arch}** (the existing app_studio full-stack generator:
FastAPI backend + Alembic migrations + OpenAPI + React frontend + typed TS client where the
archetype includes them).

**Loop exit-test (checkable):** the generated tree exists AND (for full-stack archetypes)
`backend_present` and `frontend_present` are both true AND `--verify` (tsc --noEmit + vite
build) is green. Files written without a green build do NOT pass the gate — that is the dead
version (code that exists but does not run).
"""


def main() -> int:
    wired, skipped = [], []
    for p in registry.builders():
        path = REPO / p.command
        if not path.exists():
            print(f"  MISSING {p.command}")
            continue
        text = path.read_text()
        if MARK in text:
            skipped.append(p.name)
            continue
        block = BLOCK.format(mark=MARK, name=p.name, arch=p.archetype or "frontend-only")
        path.write_text(text.rstrip() + "\n" + block)
        wired.append(p.name)
        print(f"  wired {p.name} ({p.command})")
    print(f"\nwired: {wired or 'none'}\nskipped (already wired): {skipped or 'none'}")
    print("Next: re-run tools/install_cross_harness.py to propagate into the skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
