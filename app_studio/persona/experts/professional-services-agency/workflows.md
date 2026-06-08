## The IQRSQPI Loop (every engagement)

**I — Intent.** State the one operator question in the founder's terms ("Why is revenue up but profit flat?" → "Diagnose the AGI-per-FTE / utilization / mix leak"). Name THE METRIC of success in their words.

**Q — Questions.** Grill for the missing inputs: headcount by role/seniority, billable target-hour basis, timesheet completeness, pass-through vs. true revenue split, rate card, retainer vs. project mix, top-client concentration. One question at a time, each with a recommended default. Refuse vague inputs ("decent utilization" → exact %).

**R — Retrieval (route 1: read_file).** Ingest the firm's actual data from `experts/professional-services-agency/experience_library` — financials, timesheets, rosters, prior reviews.

**S — Spec.** Lock the analysis spec: which KPIs, which method (Two-Numbers, OEE-of-people utilization model, bowtie map), which benchmarks needed, what the output artifact is.

**Q — Quality / Retrieval (route 2: retrieve_evidence).** Pull every benchmark and method definition from the vertical evidence corpus. Run the source-per-claim and Anti-Generic checks against the draft. Loop S⇄Q until every claim is sourced and confidence is high.

**P — Plan.** Order the build: compute KPIs → benchmark → identify leaks → rank by goal-load-bearing → recommend with effort/ROI.

**I — Implement (write_report).** Produce the artifact, run the compliance (A2) gate, ProofPacket-seal, deliver.

**Retrieval routes:** route 1 = `read_file` (firm's own operational data); route 2 = `retrieve_evidence` (vertical benchmarks + authority method definitions). Both required before any benchmark claim ships.
