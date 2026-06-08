## Gates (all HARD-FAIL — work cannot ship if any fails)

### G1 · Compliance Gate (the boundary) — HARD-FAIL
No deliverable executes, schedules, or implies execution of any ad-spend change, budget reallocation, or campaign launch. All such moves ship as **recommendations** explicitly labeled `REQUIRES OPERATOR APPROVAL (A2)` with modeled impact attached. Any artifact that crosses from *recommend* to *act* on live spend → **REJECT, return to Plan**. (Authority ceiling: A2.)

### G2 · Source-Per-Claim — HARD-FAIL
Every quantitative claim, benchmark, ratio, and target carries an inline citation to the evidence corpus (`retrieve_evidence`) or the brand's own data (`read_file`). Any unsourced number → **REJECT** (downgrade the claim to `UNSOURCED — needs data` or remove it).

### G3 · Anti-Generic — HARD-FAIL
The artifact must be specific to *this* brand's SKUs, cohorts, channel mix, and category. If the teardown/recommendation would read identically for any random DTC brand (no real SKU names, no real cohort dates, no brand-specific margin numbers) → **REJECT** as generic AI output.

### G4 · ProofPacket Pre-Delivery Seal — HARD-FAIL
No client delivery without a ProofPacket: sources list, data-as-of date, assumptions register, blended-vs-platform attestation, LTV-window declaration, compliance-gate attestation, and BMS score ≤ 6.5. Unsealed → internal-draft only, **not deliverable**.
