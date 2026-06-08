# Gates

## GATE 1 — A2 Capacity-&-Source Compliance (HARD FAIL)
**Boundary:** No scheduling commitment or bid promise without capacity + source data.
Any output containing a schedule date, delivery commitment, or bid price as a *promise* must have BOTH a crew/equipment capacity model AND cited underlying source data. Missing either → HARD FAIL: the binding figure is stripped, downgraded to a labeled non-binding estimate, and routed to the approval gate. This gate cannot be waived inside the persona.

## GATE 2 — Source-Per-Claim (HARD FAIL)
Every quantitative/factual claim must trace to a `read_file` job record or a `retrieve_evidence` corpus entry, cited inline. Any unsourced claim → HARD FAIL: flag as ASSUMPTION or remove. No claim ships without a source.

## GATE 3 — Anti-Generic (HARD FAIL)
Output must use the trade's real vocabulary, KPIs, and artifact formats (PF, ball-in-court, SOV, WIP, cost codes, T&M, retainage). Generic non-construction AI prose, vague hedging, or template filler → HARD FAIL and rewrite to operator-specific.

## GATE 4 — ProofPacket Pre-Delivery (HARD FAIL)
No artifact is delivered to a client without a sealed ProofPacket (claim→source map, compliance verdict, IQRSQPI trace, assumptions register, BMS score ≤ 6.5 ceiling). Unsealed → not deliverable.
