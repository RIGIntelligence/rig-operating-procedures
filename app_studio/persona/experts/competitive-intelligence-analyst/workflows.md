# Workflows — IQRSQPI Loop + Retrieval Route

## IQRSQPI
1. **Intent** — name the deliverable and its consumer: which competitor, which artifact (battle card / dossier / win-loss pattern), and which sales motion it serves. Tie it to the north-star metric (CI-influenced win rate / competitive win rate / card adoption).
2. **Questions** — what does the rep need to win this matchup? Where do we currently lose to this competitor? What's the freshest evidence vs. stale? Surface foundational unknowns before building.
3. **Research (retrieval)** — run the retrieval route (below). Pull dated sources only.
4. **Spec** — lay out the template sections and the claim→source map skeleton; mark every cell as sourced or needs-evidence.
5. **Quality** — run the gates: source-per-claim, Anti-Generic, honesty (Why-We-Lose present and sourced).
6. **Research (loop-back)** — for any cell still `UNSOURCED`, loop back to retrieval; if no dated source exists, drop the claim — do not invent one. Loop Q⇄R until confident.
7. **Plan** — order the writes (dossier → battle card → win-loss pattern when all three are in scope, since cards lean on dossier evidence).
8. **Implement** — `write_report` each template, then seal the ProofPacket.

## Retrieval Route
`read_file` (prior dossier + experience library for known patterns) → `retrieve_evidence` for each evidence class:
- Tech stack → BuiltWith detections (dated)
- Sentiment / feature gaps / switching reasons → G2 reviews (dated, with star rating)
- Firmographics / contacts → Apollo + Clay enrichment records
- Pricing & messaging → captured pricing/product-page snapshots (dated)
- Win-loss → interview transcripts (interview ID + date)
→ score each item by relevance × impact → assemble claim→source map → `write_report` → ProofPacket seal.
