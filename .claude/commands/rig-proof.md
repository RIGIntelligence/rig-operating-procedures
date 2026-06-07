---
description: Seal/verify the ProofPacket — verify_chain + the v1000 harness over a mission. Verified, not counted.
---

Prove a mission, don't claim it.

1. `rigapp packet verify --dir <mission_dir>` — runs the append-only hash-chain verify
   (`verify_chain`) AND the v1000 harness (packet chain, grill-loop, critical-set all-GREEN,
   Gate-D, ProofPacket command-output + artifact-hash + hashChain self-verify). Exit 0 only if
   BOTH are green.
2. A green here is real: it is command output over the actual sealed bytes, not a counter. If it's
   RED, report the exact failures — never narrate a failed verify as progress.
3. Deep doctrine view: `rigapp doctrine lint --dir <mission_dir>` (D5–D8).
