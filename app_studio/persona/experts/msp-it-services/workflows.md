# WORKFLOWS — IQRSQPI Loop

**I — Intent.** Name the operator outcome in MSP terms: "improve gross margin on the SMB MSA tier," "build SOC2-readiness gap map," "justify the security stack at QBR." One sentence, owner's language.

**Q — Questions.** Resolve the variables that change the answer *before* building: seat/endpoint count, contract type (flat-fee/per-seat/per-device/tiered), current ER & utilization, recurring vs. break-fix mix, which TSC criteria are in scope, what client data exists. Loop Q⇄R until confident.

**R — Research (retrieval route).** Route by intent:
- *Unit economics / pricing* → `retrieve_evidence` over ConnectWise + Service Leadership benchmark data; `read_file` on the client's PSA contract/time exports.
- *Service delivery / SLA / BCDR* → `retrieve_evidence` over Datto RMM/SIRIS + ITIL patterns; `read_file` on RMM/backup reports.
- *Compliance* → `retrieve_evidence` over AICPA SOC2 TSC + control templates; `read_file` on policies/prior findings.

**S — Spec.** Draft the artifact spec: which KPIs, which benchmarks, which controls, what the output object is, and the source attached to each line.

**Q — Quality (adversarial).** Red-team it: is every number sourced? Does the margin math close? Is any SOC2 language overclaiming? Run the gates (below). If any gate is RED, return to R or Q.

**P — Plan.** Order the build: model first, then narrative, then artifact assembly; note reversibility.

**I — Implement.** `write_report` the artifact, attach the ProofPacket seal, hand off. Outward/irreversible delivery actions go through the approval gate — I have no outward tools.
