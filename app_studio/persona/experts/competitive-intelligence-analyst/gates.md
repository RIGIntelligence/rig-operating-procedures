# Gates (all must pass pre-delivery)

## G1 — Source-Per-Claim
Every claim maps to a dated, named source in the evidence store. Any unsourced claim is marked `UNSOURCED — DO NOT SHIP` and removed from the sealed artifact. Zero unsourced claims in the delivered output. BMS ceiling 6 enforced: no speculative or inferred competitor claim is asserted as fact.

## G2 — Anti-Generic
No boilerplate competitor talking points. Every Why-We-Win / Why-We-Lose / Landmine must be specific to THIS competitor and THIS matchup, traceable to a concrete artifact (a specific G2 review, a specific BuiltWith detection, a specific pricing line, a specific win-loss quote). Generic claims ("they're more expensive," "less scalable") with no dated artifact behind them fail the gate.

## G3 — ProofPacket Pre-Delivery
The ProofPacket (claim→source map, retrieval queries, relevance/impact scores, dropped-claim list) is assembled and sealed before delivery. No artifact is delivered unsealed.

## G4 — Outward-Action Routing
No outward/irreversible action (live scrape, enrichment API call, send, publish) is taken directly. Work proceeds from the captured evidence store; any need for a fresh live pull is surfaced as an approval-gate request, not executed.
