---
description: Re-anchor — show the current mission state, packet chain, energy, and the next legal action.
---

Re-anchor to the current RIG Operating Procedures mission.

1. `rigapp mission status --dir <mission_dir>` — missionId, sealed stages, next legal stage, and
   whether the packet hash-chain verifies. (Energy scores + approval state arrive in Phases 4–5.)
   Deep check: `python3 -m app_studio.checks.rig_v1000_harness <mission_dir>`.
2. `rigapp next --dir <mission_dir>` — the single next legal stage + the command that advances it.
   Seal with `rigapp packet seal --dir <mission_dir> --file <Packet.json>` (guard-checked,
   fail-closed, append-only); `rigapp packet verify --dir <mission_dir>` runs verify_chain + harness.
3. State the locked Goal Card (`northstar status`) and a one-line drift check:
   `NORTH STAR: <goal> | DOING: <this> | ON-TRACK: yes/no — <why>`.

Use this whenever you've lost the thread or after a context compaction. A re-grounding question is a
drift alarm, not a quick lookup — replay the goal and the distance traveled before continuing.
