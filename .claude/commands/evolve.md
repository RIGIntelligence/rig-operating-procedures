---
description: Run the EVOLVE build loop and print/enforce the per-profile gate SLA (B1–B4 / hotfix) for a RIG Operating Procedures mission.
---

Run the **EVOLVE** loop (`artifacts/source-cards/RIG App Studio — EVOLVE Build Loop …`) for the current
mission.

1. Classify the build profile and select **exactly one** route: `B1` deterministic/local fix · `B2`
   additive greenfield · `B3` brownfield change · `B4` migration/high-blast (or `hotfix`).
   `rigapp evolve route` records it in the PlanPacket + EvolveRoutePacket.
2. Print the **SLA** for that profile — the gate ceilings the build must meet (energy cutoff, required
   tests, rollback, characterization tests for B3, expand-contract for B4, approval for B3/B4).
3. Run the loop: establish DoneContract → grill-verify spec → outline → lay tests first → vet energy →
   execute in isolation (smallest reversible commits) → GEV validate → seal Proof.
4. B3/B4 + any outward action require a Gate-D typed approval before integrate.

Higher route = higher bar. A design above the profile's ceiling is split or escalated, never forced.
