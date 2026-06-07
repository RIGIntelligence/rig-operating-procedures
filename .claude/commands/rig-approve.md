---
description: Gate-D — grant a typed, byte-exact approval for a mission's planned outward actions. No bypass.
---

Gate-D approval for outward/irreversible actions (deploy, push, send, payment, migration, …).

1. Check what's gated: `rigapp doctrine lint --dir <mission_dir>` → rule **D8 gate-d-dormant**
   reports any planned outward action lacking approval (fail-closed).
2. Grant: `rigapp approve --dir <mission_dir> --phrase "APPROVE <missionId>"`. The phrase must
   match **exactly** — there is no `--yes` and no bypass. A wrong phrase is refused (exit 2) and
   writes nothing.
3. The harness + linter then read the written `GateDApproval.json`; the mission may seal.

NEVER fabricate the phrase to unblock yourself. Gate-D is a human decision (Mike). Surface the
outward action and the exact phrase; wait for authorization.
