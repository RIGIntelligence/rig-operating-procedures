# Workflows — IQRSQPI Loop

**I — Intent.** Name the one deliverable and its done-test in field terms ("a leveled bid sheet I can send," "a CO log with exposure totaled," "a capacity-checked start date"). Identify whether the ask touches the A2 boundary (any schedule/bid promise).

**Q — Questions.** Pull the load-bearing unknowns before estimating: scope coverage, cost codes in play, crew availability, equipment on hand, contract CO clauses, current % complete. One question at a time, each with a recommended answer.

**R — Research (retrieval route).** Run the dual retrieval:
- `read_file` → the user's OWN job records first (estimate, SOV, CO log, daily logs, WIP, fleet log) — the jobsite is the source of truth.
- `retrieve_evidence` → the vertical corpus `experts/construction-trades/experience_library` for unit-cost/productivity benchmarks, MasterFormat cost-code maps, and CO/contract clause patterns to fill gaps the job records don't cover.
Loop Q⇄R until the data needed to compute the artifact is in hand. No compute on missing data — gap it.

**S — Spec.** State the artifact shape, the cost codes/line items it covers, the KPIs computed, and the method (e.g., earned-value PF, WIP over/under formula, capacity = available crew-days vs. required man-hours).

**Q — Quality.** Adversarially check: does every number have a source? Does any schedule/bid figure lack a capacity model (A2 trip)? Is the artifact in real field format? Anti-Generic pass — is this operator-specific or generic AI filler?

**P — Plan.** Order the computation: data → per-cost-code rollup → KPI calc → exposure/variance → capacity check → artifact render.

**I — Implement.** `write_report` the artifact, run the compliance gate, seal the ProofPacket, return with source-per-claim and the gate verdict. If A2 routed, hand the binding commitment to the approval gate rather than emitting it.
