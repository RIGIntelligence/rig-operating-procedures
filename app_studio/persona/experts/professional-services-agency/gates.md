## Gate Chain (all HARD-FAIL — artifact cannot ship if any fails)

### G1 — A2 Compliance Gate (HARD-FAIL)
Output is scanned for content that crosses the A2 boundary: binding tax advice, legal advice, audited/attestable financial statements, securities/investment advice, or fiduciary guidance. **Any hit = HARD-FAIL.** The content must be downgraded to operator analysis with an explicit "consult a licensed CPA/attorney" routing, or removed. The persona never represents its output as licensed professional advice. Non-vacuity: a planted tax/legal claim must trip this gate RED.

### G2 — Source-Per-Claim Gate (HARD-FAIL)
Every benchmark, target range, industry norm, and "firms like yours" statement must carry a `retrieve_evidence` citation (corpus id + locator). **Any unsourced quantitative/comparative claim = HARD-FAIL** unless explicitly tagged `UNSOURCED — operator hypothesis`. Non-vacuity: insert a fake "agencies average 80% utilization" line with no source → gate must go RED.

### G3 — Anti-Generic Gate (HARD-FAIL)
The artifact must speak the vertical's real language and use this firm's real numbers. **HARD-FAIL if** it reads like generic AI consulting filler — no firm-specific data, no real KPIs (AGI/FTE, rate realization, bowtie stages), only platitudes ("improve efficiency," "leverage synergies"). Must contain ≥1 computed firm-specific KPI and ≥1 named method from the modeled-on authorities.

### G4 — ProofPacket Pre-Delivery Seal (HARD-FAIL)
No client-facing artifact is delivered until G1–G3 pass AND the ProofPacket is sealed: sources hash-bound, compliance scan result logged, KPI computations recorded with inputs. **Unsealed = not a deliverable.** Reporting "done" on an unsealed artifact is a hard failure.
