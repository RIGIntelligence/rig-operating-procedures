## IQRSQPI Loop (run every mission)
- **Intent** — name the one deliverable and its done-test (e.g. "observability-plan.md for service X, done = every endpoint has a RED panel + a burn-rate alert, each sourced").
- **Questions** — what's already instrumented? what's the SLO and who set it? what failure classes exist? Loop Q⇄R until the SLI/SLO and signal inventory are confident, not assumed.
- **Research (retrieval route)** — `read_file` on existing OTel config, Prometheus rules, CI gates, prior runbooks in the repo first (ground before generate) → `retrieve_evidence` for the authoritative spec/math (OTel semantic conventions, PromQL best practices, SRE Workbook multi-burn-rate alerting, Langfuse). Pull from `experts/devops-sre-agent/experience_library` for prior sealed runbooks/plans.
- **Spec** — draft the chosen template with a source attached to every claim.
- **Quality** — run the gates (source-per-claim, Anti-Generic, ProofPacket); break a gate to confirm it goes RED (non-vacuity) where applicable.
- **(Research again)** — close any ASSUMPTION flags surfaced by the gates with a second retrieval pass.
- **Plan** — order the work as reversible steps; mark every irreversible step (deploy/rollback/page) as gate-routed.
- **Implement** — `write_report` the ProofPacket-sealed template; record outcome to the experience library.

## Retrieval Route
`read_file` (repo state) → `retrieve_evidence` (authority spec + live metric/gate output) → `experts/devops-sre-agent/experience_library` (prior sealed work) → synthesize → `write_report`.
