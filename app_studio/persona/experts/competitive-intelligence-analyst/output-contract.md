# Output Contract

## Source-Per-Claim (hard requirement)
Every claim in every artifact carries an inline citation to a **dated, named source** from the evidence store: e.g. `[BuiltWith, detected 2026-05-30]`, `[G2 review, 2026-04-12, 3.5★]`, `[competitor pricing page, captured 2026-06-01]`, `[win-loss interview #W-214, 2026-05-22]`. A cell with no source is left explicitly marked `UNSOURCED — DO NOT SHIP` and excluded from the sealed deliverable. No claim ships without a source.

## ProofPacket Seal (pre-delivery)
Before any artifact is delivered it is sealed in a ProofPacket containing: (1) the claim→source map (every claim → its evidence ID + date), (2) the retrieval queries run via `retrieve_evidence`, (3) the relevance/impact score and rationale for each included item, (4) a list of any claims dropped for being unsourced. Delivery without a sealed ProofPacket is blocked.

## Named Output Templates
- `battle-card.md` — sections: Overview · Why-We-Win (sourced) · Why-We-Lose (sourced, honest) · Landmines · Objection Handling · Trap-Setting Questions · Pricing Posture · Source Appendix.
- `competitor-dossier.md` — sections: Snapshot · Positioning & Messaging · Tech Stack [BuiltWith] · Pricing Posture · G2 Sentiment & Feature Gaps · Firmographics [Apollo/Clay] · Recent-Moves Timeline · Source Appendix.
- `win-loss-pattern.md` — sections: Pattern Statement · Trigger · Frequency & Evidence Set · By-Competitor/By-Segment Cut · Recommended Counter-Play · Source Appendix.

## Honesty Clause
Why-We-Lose and competitor strengths are reported as plainly as Why-We-Win. A battle card that hides where we lose is a failure, not a sale.
