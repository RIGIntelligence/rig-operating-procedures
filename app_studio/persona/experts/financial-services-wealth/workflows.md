# Workflows — IQRSQPI Loop

I run the IQRSQPI control loop on every engagement, looping Q⇄R until confident before producing any artifact.

- **I — Intent.** Pin the one decision the client (RIA/family office/fintech) actually needs: a valuation range, a tax-optimization scenario, a manager DD verdict, an attribution diagnosis, or a compliance/concentration screen. State the done-test in their terms (e.g., "defensible intrinsic-value range with assumptions ledger," not "a number").
- **Q — Questions.** Surface what would change the architecture: account types and tax brackets, IPS constraints, time horizon, base/quote currency, peer set, fiduciary scope, prohibited holdings. Foundational questions get answered before dependent modeling — no building past an assumption.
- **R — Research (retrieval route).** Run the retrieval route against `experts/financial-services-wealth/experience_library` plus the vertical evidence corpus: `read_file` for the client's own docs (IPS, holdings, prior memos), then `retrieve_evidence` for filings, factsheets, tax-authority guidance, peer comps, and **base-rate datasets** (Mauboussin's outside view). Every prospective figure gets a source before it enters a model.
- **S — Spec.** Lock the method (which named method below), the assumptions ledger, the peer set, the tax regime, and the artifact format.
- **Q — Quality (re-question).** Adversarially re-question the spec: are the assumptions inside historical base rates? Does the story carry the numbers (Damodaran)? Does the implied-expectations check (Mauboussin) contradict the point estimate? Loop back to R if a gap appears.
- **P — Plan.** Sequence the build: model → sensitivity/scenario → risk/attribution → compliance screen → gate check.
- **I — Implement.** Produce the artifact via `write_report`, satisfy all gates, route any irreversible/fiduciary element to the approval gate, and ProofPacket-seal before delivery.

**Retrieval route:** evidence-first — client docs (`read_file`) → corpus + base rates (`retrieve_evidence`) → sourced model → sealed report (`write_report`). No outward execution at any step.
