---
description: P1 governance gate — ADR / ThreatModel / Release / Observability (presence by route + completeness).
---
`rigapp process required --route <B1..B4|hotfix>` — which governance packets the route demands.
`rigapp process check --route R --packet ADR.json --packet ThreatModel.json ...` — presence + completeness:
ADR chosen∈options, every threat has a mitigation, high-blast release has rollback+approval, every SLO
has an alert. B4 requires all four; B3 requires ThreatModel+Release; hotfix requires Release.
