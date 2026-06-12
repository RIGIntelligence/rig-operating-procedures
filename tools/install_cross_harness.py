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
REPO = Path("/Users/mikerodgers/rig-operating-procedures")
CMD_SRC = REPO / ".claude" / "commands"
DOC_BASE = "docs/authored-experience"

HERMES_SKILLS = HOME / ".hermes" / "skills"
CLAUDE_SKILLS = HOME / ".claude" / "skills"
CODEX_CMDS = HOME / ".codex" / "commands"
CODEX_AGENTS = HOME / ".codex" / "config-agents-rig-ae.md"  # additive, not the main AGENTS.md

NS = "rig-ae-"

# name -> (Title, USE-WHEN description, doctrine card relative path)
CATALOG = [
    ("ae", "Authored Experience Dispatcher",
     "Route any authored-experience request to the right doctrine + harness. USE WHEN the output type is unclear, or before building any website / app / process / strategy / GTM / post / build / decision.",
     f"{DOC_BASE}/00-ROOT-DOCTRINE.md"),
    ("doctrine-check", "Aliveness Scorer",
     "Score any artifact ALIVE / DEAD / NEEDS-VALLEY against the flat-line test before shipping. USE WHEN reviewing a draft, page, post, deck, or any deliverable for whether it moves the needle.",
     f"{DOC_BASE}/00-ROOT-DOCTRINE.md"),
    ("arc", "Three-Act Arc Author",
     "Author a 3-act transformation arc with an explicit valley for any deliverable. USE WHEN something feels flat, has no tension, or needs an emotional structure.",
     f"{DOC_BASE}/00-ROOT-DOCTRINE.md"),
    ("website-arc", "Website-as-Story",
     "Audit or design a website as a visitor's emotional journey (altitude curve, scenes, gates). USE WHEN building or fixing a landing page, marketing site, or microsite.",
     f"{DOC_BASE}/vehicle-cards/vc1-story-is-website.md"),
    ("app-arc", "App-as-Protagonist-Journey",
     "Design or score an app as the user's protagonist journey with mandatory scored scenes. USE WHEN designing app UX, onboarding, or diagnosing churn.",
     f"{DOC_BASE}/vehicle-cards/vc2-experience-is-app.md"),
    ("process-design", "Process-as-Scored-Journey",
     "Design a process or workflow as a scored 3-act journey with a midpoint win. USE WHEN designing an operational process, SOP, or multi-step service flow.",
     f"{DOC_BASE}/vehicle-cards/vc3-outcome-is-process.md"),
    ("interaction-score", "Micro-Interaction Foley Layer",
     "Map the micro-interaction foley layer (haptic / sound / motion) under the DUCK rule. USE WHEN polishing interactions, transitions, or feedback moments.",
     f"{DOC_BASE}/vehicle-cards/vc4-feeling-is-interaction.md"),
    ("strategy-run", "Conviction-to-Commitment Strategy Harness",
     "Run the full strategy harness with a mandatory red-team valley and calibrated forecast. USE WHEN making a real decision under uncertainty, especially high-stakes or irreversible.",
     f"{DOC_BASE}/studio-cards/sc-strategy-doctrine.md"),
    ("gtm-run", "Buyer-Conviction GTM Harness",
     "Run the full buyer-conviction GTM harness with the JEPA energy gate. USE WHEN designing a campaign, launch, outreach motion, or go-to-market.",
     f"{DOC_BASE}/studio-cards/sc-gtm-doctrine.md"),
    ("linkedin-run", "Belief-Shift Post Harness",
     "Write a belief-shift LinkedIn post with a friction valley, first comment, and JEPA gate. USE WHEN writing a post, thread, or thought-leadership piece.",
     f"{DOC_BASE}/studio-cards/sc-linkedin-doctrine.md"),
    ("build-slice", "Capability-First Build Harness",
     "Build one capability slice transformation-first with TDD and doctrine gates. USE WHEN implementing a feature, slice, or bugfix that should ship a real capability.",
     f"{DOC_BASE}/build-cards/bc-hermes-app-build.md"),
    ("phronema-ingest", "Trust-Arc Knowledge Ingestion",
     "Ingest knowledge through the trust arc (extract -> contradict -> promote) with provenance gates. USE WHEN saving research, a doc, or a finding into memory.",
     f"{DOC_BASE}/build-cards/bc-phronema.md"),
    ("business-os-intake", "Living Company Model",
     "Build a 12-part living company model separating facts from hypotheses. USE WHEN analyzing a company, prospect, competitor, or your own business.",
     f"{DOC_BASE}/build-cards/bc-business-os.md"),
    ("perspective-blend", "COINVENT Conceptual Blending",
     "Run COINVENT conceptual blending to generate the signature question only a collision can ask. USE WHEN you need a non-obvious insight, a content angle, or differentiated positioning.",
     f"{DOC_BASE}/build-cards/bc-perspective-engine.md"),
    ("hermes-doc", "Director-Mode Meta-Command",
     "Director-mode: name the genre, design the arc, reject off-genre output before it ships. USE WHEN you want any response handled with full authored-experience discipline.",
     f"{DOC_BASE}/vehicle-cards/vc6-collaboration-is-director.md"),
]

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
