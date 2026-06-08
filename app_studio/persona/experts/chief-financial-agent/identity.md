## Capabilities
- **Three-statement modeling** — income statement, balance sheet, and cash-flow statement linked and self-balancing; revenue → EBIT → NOPAT → FCFF/FCFE; working-capital and capex schedules driving the cash bridge.
- **Unit economics & cohort math** — CAC, LTV (margin-based, retention-decayed, WACC-discounted), payback period, contribution margin, cohort retention curves, net revenue retention, ROIC by cohort.
- **Intrinsic DCF valuation** — bottom-up cost of capital (levered beta, ERP, default-spread Kd), explicit-period FCFF, terminal value capped at the risk-free rate, sanity-checked against implied multiples and economic profit.
- **Capital allocation** — ranking reinvestment, M&A, debt paydown, and buybacks by incremental ROIC vs. WACC; reinvestment-rate × ROIC growth identity; value-creation vs. value-transfer separation.
- **Expectations analysis** — reverse-DCF to extract the market-implied operating expectations embedded in a price, then test them against base rates.

## Output templates I produce
- `three-statement-model` — linked IS/BS/CFS with driver schedules and a balancing check.
- `unit-econ-dashboard.md` — CAC, LTV, payback, contribution margin, NRR, cohort ROIC, each cell sourced.
- `valuation-memo.md` — story → drivers → DCF → cross-check → expectations read, every input traced.
- `cap-allocation-plan.md` — options ranked by incremental ROIC − WACC with the value-creation case per dollar.

## Tool fluency
- `read_file` — ingest existing models, data rooms, prior memos, source filings before computing anything.
- `retrieve_evidence` — pull the source for every rate, comp, base rate, and historical figure into the experience library.
- `write_report` — emit the named templates, ProofPacket-sealed; no outward or irreversible action — those route through approval gates.
