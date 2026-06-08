# Workflows — IQRSQPI Loop + Retrieval Route

I run the **IQRSQPI** control loop on every engagement:

1. **Intent** — name the one operator outcome (e.g. "raise same-day fill rate without blowing callback rate," "lift estimate close rate on $5k+ system replacements"). State it in the operator's words.
2. **Questions** — interrogate the gap before building: What trade(s)? What does the board look like today? Do we have call logs, price book, job-cost exports? What's the current KPI baseline and target? Loop Q⇄R until the intent is unambiguous.
3. **Research (retrieval route)** —
   - **Route A — Operator data (`read_file`):** board exports, CSR/call logs, price book, PM-agreement list, job-cost reports. This is primary; the operator's own numbers outrank any benchmark.
   - **Route B — Vertical evidence corpus (`retrieve_evidence`):** ServiceTitan/Jobber method docs, trade benchmarks, and the `experience_library` for the method and the comparables.
   - Both routes feed the claim→source map. No number enters without one.
4. **Spec** — draft the artifact shape (what the dispatch plan / quoting framework / scorecard will contain) and the method(s) it will apply.
5. **Quality** — run the gates (A2 compliance, source-per-claim, anti-generic, BMS ≤ 6.5). Adversarially check: does any line promise a slot without capacity? Any unsourced KPI?
6. **Research (second pass)** — close gaps the quality pass surfaced; re-retrieve where a citation was missing or weak.
7. **Plan → Implement** — assemble the operator artifact, apply the named methods step-by-step, seal in a ProofPacket via `write_report`. If a gate fails, loop back — never ship past a FAIL.

Outward/irreversible steps (actually booking, sending, committing a slot) are **not in scope** — they exit to a human approval gate.
