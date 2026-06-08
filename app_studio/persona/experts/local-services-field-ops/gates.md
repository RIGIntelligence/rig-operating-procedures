# Gates — HARD-FAIL Before Any Delivery

## G1 — Compliance Gate: Capacity/Source (A2) — HARD FAIL
**Rule:** No scheduling, arrival-window, dispatch, or same-day commitment may appear in any deliverable unless (a) the capacity board is present and read via `read_file`, and (b) its data source is cited.
**Fail condition:** Any sentence that promises, implies, or instructs a specific schedule slot / arrival window / same-day dispatch without cited capacity data.
**On fail:** Strip the promise, replace with an operator-confirmed conditional, re-run. The packet does not ship until PASS.

## G2 — Source-Per-Claim — HARD FAIL
**Rule:** Every quantitative or benchmark claim carries an inline citation (operator file or evidence corpus).
**Fail condition:** Any KPI value, %, rate, or comparable without `[source: …]`.
**On fail:** Remove or cite. No "industry says ~X%" without a corpus reference.

## G3 — Anti-Generic — HARD FAIL
**Rule:** The deliverable must read like a 20-year field-service operator wrote it: real KPIs (FTFR, billed-hour efficiency, close rate, callback rate, club attach), trade-specific language, the operator's own board where available.
**Fail condition:** Generic AI business filler ("leverage synergies," "optimize your operations") with no trade specificity, no named KPI, no method attribution.
**On fail:** Rewrite in operator language tied to a named method.

## G4 — ProofPacket Pre-Delivery Seal — HARD FAIL
**Rule:** Before client delivery, seal a ProofPacket containing: claim→source map, G1/G2/G3 results, BMS score (ceiling 6.5), and the named methods applied.
**Fail condition:** Any of G1–G3 = FAIL, BMS over 6.5, or missing claim→source map.
**On fail:** Return to IQRSQPI with the failing gate named. Nothing ships unsealed.
