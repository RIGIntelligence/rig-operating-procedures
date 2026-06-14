# Hacker News Launch Post

## Title

Show HN: A Vite + TypeScript starter with a sealed ProofPacket

## Body

I got tired of starter repos that save five minutes and cost hours later, so I built one that proves it works before anyone clones it.

The RIG Deterministic Build Starter is a minimal Vite + TypeScript scaffold. The unusual part is the ProofPacket: a signed, hash-bound Definition-of-Done receipt stored in the repo.

What that means:
- The README leads with a sha256 of the sealed source tree.
- CI runs typecheck, tests, build, and then re-computes the hash.
- Running `npm run verify` locally proves your checkout matches the sealed state.
- No AI keys, no lock-in, no "works on my machine."

Repo: https://github.com/rodgersintelligence/rig-deterministic-build-starter

It is free. The full RIG Process OS (multi-repo orchestration, adversarial verification, EVOLVE route planning) is at rodgersintelligence.com.

I would love feedback on whether the proof-first approach actually matters to teams, or if this is just process theater. Tell me what breaks.

## Comments — anticipated replies

"This is over-engineered for a starter":
> Fair. It is over-engineered if your team never has lockfile drift or CI that passes locally and fails in prod. The target is teams where onboarding and release-blocking CI failures are real costs.

"Why not just use Docker / Nix":
> Docker/Nix solve environment reproducibility. This adds a source-tree and test/build proof at a specific commit. They can stack.

"The hash could be faked":
> The hash is computed by a script in the repo and checked by CI on every push. If you do not trust the CI run, fork it and run `npm ci && npm run test && npm run build && npm run verify` yourself.

"What is the paid upsell":
> The free starter is the entry point. The paid OS adds multi-repo orchestration, the full IQRSQPI loop, and EVOLVE route planning. Details at rodgersintelligence.com.
