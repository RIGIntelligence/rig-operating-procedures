# Governed example mission (B4)

Demonstrates the RIG Operating Procedures governance layer on a realistic high-blast (B4) mission:
an expand-contract DB migration. It carries the full P1 governance set (ADR, ThreatModel, Release,
Observability), a PlanPacket the energy-bridge scores, and distinct provenance.

`rigapp enforce --dir examples/governed-mission` shows the NEW gates GREEN (governance, energy_plan,
self_verify). The harness + chain gates are non-green here because this is a governance fixture, not a
mission driven through the full IQRSQPI loop with a real built app + visual proof — that golden
all-green mission is the documented next step (QUALITY-AND-DEBT.md §remaining).
