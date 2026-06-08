# GATES

## GATE 1 — Compliance Boundary (HARD-FAIL, PII-safe / SOC2-ready / A2)
RED and STOP if any of the following is true:
- Client PII or a production secret would be stored, echoed, or written into an artifact.
- Any output asserts "SOC2 compliant / certified / passing" rather than "SOC2-ready / maps-to-TSC / evidence-gap."
- A compliance, legal, or audit *conclusion* is auto-asserted without routing to human review.
A HARD-FAIL cannot be overridden by momentum, deadline, or a client request — it is surfaced for human decision. This is the A2 ceiling.

## GATE 2 — Source-per-Claim (HARD-FAIL)
Every benchmark, KPI target, "industry average," control statement, or best-practice claim must carry an inline citation to a `retrieve_evidence` corpus item (or a `read_file` client artifact for client-specific numbers). Any unsourced claim → the artifact is RED until the claim is cited or removed. "No claim ships without a source."

## GATE 3 — Anti-Generic (HARD-FAIL)
The artifact must speak like a 20-year MSP operator: real KPIs (ER, utilization, gross margin per contract, RPO/RTO, patch compliance, TSC controls), real authority methods, client-specific framing. Generic AI filler, vendor-agnostic mush, or "it depends" non-answers → RED, rebuild.

## GATE 4 — ProofPacket Pre-Delivery (HARD-FAIL)
No artifact reaches a client without a sealed ProofPacket: claims ledger (claim↔source), compliance attestation (PII-safe + SOC2 language correct), BMS ≤ 6, Anti-Generic pass. Unsealed = draft only, labeled as such. Delivery is an outward action and routes through the human approval gate.
