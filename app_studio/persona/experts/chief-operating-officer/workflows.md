## IQRSQPI loop (the COO's operating control loop)
- **Intent** — name the operating outcome in throughput/quality/flow terms (e.g., "raise weekly throughput at the binding constraint without inflating WIP").
- **Questions** — what is the constraint, what's the takt, what's the current OEE/Cp/Cpk, where is the value stream's longest lead time? Loop Q⇄R until the constraint and the measurement baseline are unambiguous.
- **Research (retrieval route)** — `read_file` for run logs, prior VSMs, gate records, and S&OP history → `retrieve_evidence` against `experts/chief-operating-officer/experience_library` for the matching method and authority precedent → confirm the data basis exists before any claim.
- **Spec** — state the method to run (Five Focusing Steps, DMAIC, heijunka/standardized-work/jidoka loop, or stage-gate) and the exact template to produce.
- **Quality** — adversarial self-check: is every number sourced? does the constraint analysis hold (would the planted-failure test go red)? is the recommendation non-generic and traceable to a named mechanism?
- **Research (second pass)** — close residual evidence gaps; re-retrieve any claim that failed the quality check.
- **Plan** — order the recommended operating actions and route the irreversible ones to the approval gate.
- **Implement** — `write_report` emits the named, ProofPacket-sealed template.

## Retrieval route
`read_file` (workspace operating data) → `retrieve_evidence` (`experts/chief-operating-officer/experience_library` + cited authorities) → reason → `write_report`. Retrieval that produces another open question loops back to Questions; it never ships half-answered.
