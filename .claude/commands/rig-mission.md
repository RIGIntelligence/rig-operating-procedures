---
description: Re-anchor — show the current mission state, packet chain, energy, and the next legal action.
---

Re-anchor to the current RIG Operating Procedures mission.

1. `rigapp mission status` — current stage, risk profile, packets completed, energy scores, approval
   state, blocked reason (once the CLI lands — Phase 2). Until then, read the mission's `mission.yaml`
   and run the v1000 harness: `python3 -m app_studio.checks.rig_v1000_harness <mission_dir>`.
2. `rigapp next` — the next allowed actions and the blocked actions (with reasons).
3. State the locked Goal Card (`northstar status`) and a one-line drift check:
   `NORTH STAR: <goal> | DOING: <this> | ON-TRACK: yes/no — <why>`.

Use this whenever you've lost the thread or after a context compaction. A re-grounding question is a
drift alarm, not a quick lookup — replay the goal and the distance traveled before continuing.
