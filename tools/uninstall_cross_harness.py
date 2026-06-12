#!/usr/bin/env python3
"""
Reverses tools/install_cross_harness.py. Removes ONLY the `rig-ae-` namespace from
Hermes skills, Claude skill symlinks, and Codex commands, plus the Codex discovery
pointer. Never touches anything outside the `rig-ae-` namespace.
"""
from __future__ import annotations
import shutil
from pathlib import Path

HOME = Path.home()
NS = "rig-ae-"
HERMES_SKILLS = HOME / ".hermes" / "skills"
CLAUDE_SKILLS = HOME / ".claude" / "skills"
CODEX_CMDS = HOME / ".codex" / "commands"
CODEX_AGENTS = HOME / ".codex" / "config-agents-rig-ae.md"

removed = 0

# Hermes skill dirs
for d in sorted(HERMES_SKILLS.glob(f"{NS}*")):
    if d.is_dir():
        shutil.rmtree(d)
        removed += 1
        print(f"  removed hermes  {d.name}")

# Claude symlinks
for l in sorted(CLAUDE_SKILLS.glob(f"{NS}*.md")):
    if l.is_symlink() or l.exists():
        l.unlink()
        removed += 1
        print(f"  removed claude  {l.name}")

# Codex commands
for c in sorted(CODEX_CMDS.glob(f"{NS}*.md")):
    if c.exists():
        c.unlink()
        removed += 1
        print(f"  removed codex   {c.name}")

# Codex pointer
if CODEX_AGENTS.exists():
    CODEX_AGENTS.unlink()
    print(f"  removed codex pointer {CODEX_AGENTS.name}")

print(f"\nDONE. Removed {removed} rig-ae-* artifacts. Nothing outside the namespace was touched.")
