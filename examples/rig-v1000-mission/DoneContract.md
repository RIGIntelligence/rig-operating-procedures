# DoneContract: rig-v1000-local-process-pack

Done is a hard AND across the packet chain, harness result, and ProofPacket evidence.

The mission is done only when:

- the process harness exits with status PASS,
- every required packet exists and parses,
- the UX workflow has no orphan screen,
- every plan chunk is independently verifiable,
- ProofPacket command output and artifact hashes exist,
- ProofPacket hash chain verifies,
- Gate-D is clean because no outward action is planned.

The done claim is bound to `ProofPacket.json`. A missing or invalid ProofPacket means
not done.
