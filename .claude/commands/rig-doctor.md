---
description: Enforcement-OS health check — rules contract loads, typed spine imports, repo passes its own doctrine lint.
---

Run the RIG Operating Procedures health check.

1. `rigapp doctor --repo .` — verifies: `rig_v1000_rules.json` loads, the typed packet spine
   (`contracts/v1` + `packet_store` + `mission`) imports, and the repo passes its own doctrine
   lint (D1 cards-frozen, D2 contract↔types, D3 no-AI-in-det-zone, D4 no-secrets). Exit 0 = healthy.
2. Deeper: `rigapp doctrine lint --repo .` for the per-rule report.

A RED doctor means the OS itself is broken — fix it before trusting any mission verdict.
