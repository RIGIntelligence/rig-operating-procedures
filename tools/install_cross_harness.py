#!/usr/bin/env python3
"""
Cross-harness installer for the RIG Authored Experience procedures.

Installs each AE procedure as a SKILL (harness body + full iterative loop) into:
  - Hermes  : ~/.hermes/skills/rig-ae-<name>/SKILL.md      (canonical store)
  - Claude  : ~/.claude/skills/rig-ae-<name>.md            (symlink -> Hermes SKILL.md)
  - Codex   : ~/.codex/commands/rig-ae-<name>.md           (flat command)

Strictly additive. Touches ONLY the `rig-ae-` namespace and one marked block in
~/.codex/AGENTS.md. Never modifies or deletes existing skills/commands. Idempotent
(safe to re-run). Reversible via tools/uninstall_cross_harness.py.

Source of truth for each harness body is the upgraded repo command file at
.claude/commands/<name>.md — run this AFTER the 1000x upgrade is committed.
"""
from __future__ import annotations
import os
import sys
from pathlib import Path

HOME = Path.home()
# Repo root resolved relative to this file (tools/install_cross_harness.py) so the
# installer works from any clone location; override with $RIG_REPO if needed.
REPO = Path(os.environ.get("RIG_REPO", str(Path(__file__).resolve().parent.parent)))
sys.path.insert(0, str(REPO))
from rig_ops import registry as _registry  # noqa: E402  single source of truth for the catalog
CMD_SRC = REPO / ".claude" / "commands"
DOC_BASE = "docs/authored-experience"

HERMES_SKILLS = HOME / ".hermes" / "skills"
CLAUDE_SKILLS = HOME / ".claude" / "skills"
CODEX_CMDS = HOME / ".codex" / "commands"
CODEX_AGENTS = HOME / ".codex" / "config-agents-rig-ae.md"  # additive, not the main AGENTS.md

NS = "rig-ae-"

# Single source of truth: rig_ops.registry. (name, Title, USE-WHEN description, doctrine path)
# Installs every registered procedure — builders AND authors — as a rig-ae-* skill.
CATALOG = [(p.name, p.name, p.summary, p.doctrine) for p in _registry.PROCEDURES]

LOOP_TEMPLATE = """
---

## FULL LOOP — {name}

A skill is a single shot; a loop runs until the Done Contract passes. State machine:

```
INIT -> [STAGES with per-stage gates] -> EXIT TEST -> (REVISE the failing stage and re-run | DONE)
```

1. **INIT** — Read the doctrine card (`{doctrine}`). Name the transformation in one line:
   entry state -> exit state, and the done-test (the observable that proves the exit state).
   If you cannot name entry state, exit state, and done-test, STOP and ask. No build on a blank.
2. **RUN STAGES** — Execute this harness's stages in order. After each stage, evaluate its
   checkable gate (the BLOCK/WARN conditions in the body above, each answerable true/false).
3. **GATE** — On any BLOCK: do not advance. Revise only the failing stage's input and re-run
   that one stage. On WARN: log the reason and proceed. On PASS: advance.
4. **EXIT TEST** — When every Done-Contract gate passes, emit the deliverable plus the output
   contract: entry state, exit state, arc (where the valley was), and which gate it cleared.
5. **TELEMETRY** — Append the "Record After Every Run" fields to project memory / the learning
   log so the next run is calibrated, not cold.
6. **ITERATION CAP** — Max 3 revise cycles on any single stage. On the 4th, STOP and escalate to
   the human with the exact blocking reason. (Momentum never overrides a doctrine block.)

**Loop exits only two ways:** the done-test passes (ship), or the iteration cap trips (escalate).
A loop that "feels done" without the done-test passing has not exited — it has drifted.
"""

CROSS_FOOTER = """
---

## CROSS-HARNESS

Installed by `tools/install_cross_harness.py` into Claude (skill + `.claude/commands/{name}.md`),
Codex (`~/.codex/commands/rig-ae-{name}.md`), and Hermes (`~/.hermes/skills/rig-ae-{name}/`).
Canonical doctrine: `{doctrine}` in the rig-operating-procedures repo.
Part of the RIG Authored Experience family (`rig-ae-*`). Run `rig-ae` (the dispatcher) when unsure
which procedure fits.
"""


def read_body(name: str) -> str:
    f = CMD_SRC / f"{name}.md"
    if not f.exists():
        raise SystemExit(f"FATAL: source command missing: {f}")
    return f.read_text()


def skill_md(name: str, title: str, desc: str, doctrine: str) -> str:
    body = read_body(name)
    fm = f'---\nname: {NS}{name}\ndescription: "{desc}"\neffort: medium\n---\n\n'
    loop = LOOP_TEMPLATE.format(name=name, doctrine=doctrine)
    foot = CROSS_FOOTER.format(name=name, doctrine=doctrine)
    return fm + body.rstrip() + "\n" + loop + foot


def codex_md(name: str, title: str, desc: str, doctrine: str) -> str:
    body = read_body(name)
    fm = f'---\ndescription: {desc}\ncategory: rig-ae\n---\n\n'
    loop = LOOP_TEMPLATE.format(name=name, doctrine=doctrine)
    foot = CROSS_FOOTER.format(name=name, doctrine=doctrine)
    return fm + body.rstrip() + "\n" + loop + foot


def install():
    HERMES_SKILLS.mkdir(parents=True, exist_ok=True)
    CLAUDE_SKILLS.mkdir(parents=True, exist_ok=True)
    CODEX_CMDS.mkdir(parents=True, exist_ok=True)

    installed = []
    for name, title, desc, doctrine in CATALOG:
        # Hermes (canonical)
        sk_dir = HERMES_SKILLS / f"{NS}{name}"
        sk_dir.mkdir(parents=True, exist_ok=True)
        sk_path = sk_dir / "SKILL.md"
        sk_path.write_text(skill_md(name, title, desc, doctrine))

        # Claude symlink -> Hermes SKILL.md (match existing convention)
        link = CLAUDE_SKILLS / f"{NS}{name}.md"
        if link.is_symlink() or link.exists():
            if link.is_symlink() or link.name.startswith(NS):
                link.unlink()
        os.symlink(sk_path, link)

        # Codex flat command
        cx = CODEX_CMDS / f"{NS}{name}.md"
        cx.write_text(codex_md(name, title, desc, doctrine))

        installed.append((f"{NS}{name}", str(sk_path), str(link), str(cx)))
        print(f"  installed {NS}{name}  (hermes skill + claude symlink + codex command)")

    # Codex discovery pointer (additive, separate file — does NOT edit main AGENTS.md)
    pointer = (
        "# RIG Authored Experience — command family\n\n"
        "The `rig-ae-*` commands install the RIG Authored Experience doctrine as runnable\n"
        "harness+loop procedures. Each moves a deliverable from an entry state to an exit\n"
        "state through an authored arc with a deliberate valley, gated by checkable conditions.\n\n"
        "Start with `rig-ae` (dispatcher) when the output type is unclear. Full doctrine lives in\n"
        "the rig-operating-procedures repo under docs/authored-experience/.\n\n"
        "## Commands\n"
        + "".join(f"- `rig-ae-{n}` — {d.split('. USE WHEN')[0]}\n" for n, _t, d, _doc in CATALOG)
    )
    CODEX_AGENTS.write_text(pointer)
    print(f"  wrote codex discovery pointer: {CODEX_AGENTS}")

    # Manifest in repo
    manifest = REPO / DOC_BASE / "INSTALL-MANIFEST.md"
    lines = [
        "# Cross-Harness Install Manifest\n",
        "Generated by `tools/install_cross_harness.py`. Additive, namespaced `rig-ae-*`, reversible.\n",
        f"Procedures installed: {len(installed)}\n",
        "\n| Skill | Hermes | Claude (symlink) | Codex |\n|---|---|---|---|\n",
    ]
    for nm, herm, cl, cx in installed:
        lines.append(f"| `{nm}` | `{herm}` | `{cl}` | `{cx}` |\n")
    lines.append("\n## Uninstall\n\n```bash\npython3 tools/uninstall_cross_harness.py\n```\n")
    manifest.write_text("".join(lines))
    print(f"  wrote manifest: {manifest}")
    print(f"\nDONE. {len(installed)} procedures installed across Hermes, Claude, and Codex.")


if __name__ == "__main__":
    install()
