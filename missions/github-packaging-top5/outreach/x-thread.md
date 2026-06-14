# X / Twitter Awareness Thread

## Single tweet version

I used to think a starter repo was just a time-saver.

Then I watched a new hire burn a day because the lockfile resolved differently on their machine.

We built a Vite + TypeScript starter that ships with a sealed ProofPacket — a hash-bound Definition of Done that proves the build is reproducible before anyone clones it.

https://github.com/rodgersintelligence/rig-deterministic-build-starter

## Thread version

1/ Your starter repo is probably lying to you.

Not on purpose. But "it works on my machine" is not a bug — it is the default state of most templates.

2/ The real cost of a bad starter is invisible:
- Lockfile drift between machines
- Type checks that pass locally, fail in CI
- New hires debugging tooling instead of shipping

It feels like the hard part is product code. It is not.

3/ We built a Vite + TypeScript starter that treats the scaffold like infrastructure.

It ships with a sealed ProofPacket: a hash-bound receipt that proves the source tree, tests, and build are in a known-good state.

4/ What that means:
- README leads with a sha256, not a feature list
- CI verifies the sealed hash on every push
- `npm run verify` proves your checkout matches the sealed state
- No AI keys, no vendor lock-in

5/ The starter is free and open-source:
https://github.com/rodgersintelligence/rig-deterministic-build-starter

If you want the full system for governed, deterministic software delivery, that is the RIG Process OS:
https://rodgersintelligence.com

6/ If you fork it and the ProofPacket does not pass, CI fails before you promote it.

That is the point. Proof first. Stars second.

Give it a clone and tell me what breaks.
