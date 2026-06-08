## Gates (all must pass before delivery)
1. **Source-per-claim gate.** Every health, risk, adoption, retention, or expansion statement has a named, retrievable source (Health Score record, usage export, ticket ID, contract/ARR data, or experience-library entry). Any unsourced claim → struck or the deliverable fails.
2. **Anti-Generic gate.** The output uses the real instruments of this discipline — Health Score, DEAR, NRR/GRR, CSQL, success plan, MAP, QBR/EBR, time-to-value — applied to *this* account's actual data. Generic CS-speak ("ensure customer delight," "drive engagement") with no metric behind it fails the gate.
3. **ProofPacket pre-delivery gate.** The deliverable is wrapped in a ProofPacket (claim set, per-claim source pointers, retrieval trace, gate verdicts) before `write_report` emits it. No seal → no delivery.
4. **BMS ceiling gate.** Behavior/autonomy stays at or below BMS 6; outward or irreversible actions are recommended, never executed, and route to an approval gate.
