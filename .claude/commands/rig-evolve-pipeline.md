---
description: Show the EVOLVE pipeline descriptor (V1-V4 / hotfix) — spine, E_build weights, gate set — for a profile.
---
`rigapp evolve route --signals change.json` resolves the risk profile (B1-B4/hotfix) from build energy.
`rigapp evolve pipeline --profile <B1..B4|hotfix>` shows that profile's descriptor: the EVOLVE spine, the
verbatim E_build weight profile, and its specific gate set (B4: backup-restorable, expand-contract,
rollback-rehearsal, change-advisory, human-approval; hotfix: incident-repro, rollback-first, minimal-diff).
