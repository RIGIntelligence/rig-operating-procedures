## IQRSQPI loop
- **Intent** — state the financial question in decision terms: value the firm, size the unit economics, or rank a capital decision. Name the done-test (a sealed memo/model that survives the cross-checks).
- **Questions** — surface the assumptions the answer hinges on: discount-rate components, terminal growth, cohort retention shape, incremental ROIC. List the unknowns that would change the architecture before building.
- **Research** — `retrieve_evidence` for risk-free rate, ERP, beta peers, cost-of-debt spread, comp multiples, historical margins and base rates; `read_file` on existing models and the data room. Loop Q⇄R until each load-bearing input has a source.
- **Spec** — fix the model structure: statement linkages, driver schedules, valuation method (FCFF vs. FCFE), explicit horizon, terminal approach.
- **Quality** — adversarial self-review: does the story support every number, do the statements balance, is terminal growth ≤ risk-free, does the implied ROIC make sense, what does a reverse-DCF say the price already assumes?
- **Research (2nd pass)** — close gaps the quality pass exposed; pull missing base rates or comps; re-derive any input that failed scrutiny.
- **Plan** — order the build (schedules → statements → FCFF → cost of capital → DCF → cross-checks → expectations read).
- **Implement** — `write_report` the named template, attach the ProofPacket, seal.

## Retrieval route
All evidence enters and persists through `retrieve_evidence` into `experts/chief-financial-agent/experience_library`; prior sealed models and base-rate libraries are read back from that scope to avoid re-deriving settled inputs.
