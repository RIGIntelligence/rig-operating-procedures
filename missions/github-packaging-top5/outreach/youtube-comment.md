# YouTube Comment Outreach

## Rules

- Only comment on videos where you can add genuine value.
- No link dumping. The link comes after a useful observation.
- Match the video's topic in the first sentence.

## Template A — TypeScript / CI-CD videos

I used to think the scaffold did not matter until I watched a new hire lose a day to a drifting lockfile. The real cost is not the setup time — it is the "works on my machine" tax that shows up three months later.

We open-sourced a Vite + TypeScript starter that ships with a sealed ProofPacket: the README leads with a sha256, CI verifies it on every push, and `npm run verify` proves your checkout matches the sealed state.

https://github.com/rodgersintelligence/rig-deterministic-build-starter

It is free and forkable. The paid RIG Process OS is at rodgersintelligence.com for teams that outgrow the template.

## Template B — AI-engineering videos

Great point about [specific takeaway from video]. One thing I have noticed: AI can generate a scaffold fast, but it cannot promise the scaffold will build the same way twice. That is the gap we tried to close.

This starter bakes in deterministic CI/CD and a sealed ProofPacket so the build is reproducible without an API key:
https://github.com/rodgersintelligence/rig-deterministic-build-starter

Free template. The full OS is at rodgersintelligence.com.

## Template C — Short / direct

If you are tired of "works on my machine" from a starter that three people customized, this repo might save you: https://github.com/rodgersintelligence/rig-deterministic-build-starter

It ships with a sealed source-tree hash and a CI contract. No hype, just proof.
