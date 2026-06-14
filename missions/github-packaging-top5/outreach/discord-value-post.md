# Discord Value-First Post

## Rules

- Read the channel rules before posting.
- Post only in channels where sharing tools is allowed.
- Lead with a concrete problem the community talks about, not the repo link.
- One post per server; reply in thread if discussion happens.

## Template

I have been thinking about the "works on my machine" problem that keeps coming up in this channel. Most starters save setup time but silently drift once a second person clones them.

I open-sourced a Vite + TypeScript starter that ships with a sealed ProofPacket — basically a hash-bound receipt that proves the build is reproducible and the tests pass at a given commit. CI verifies it on every push.

Repo: https://github.com/rodgersintelligence/rig-deterministic-build-starter

If you try it and the proof does not pass, I want to know. The whole point is that the CI should fail before any human promotes a bad state.

For teams that want the full system behind it, the RIG Process OS is at https://rodgersintelligence.com.

## Reply templates

"What makes this different from the Vite official template":
> The official template is a great starting point. This adds deterministic CI, a test suite, and a verifiable source-tree hash. It is for teams that need a reproducibility contract, not just a fast start.

"Why should I trust your hash":
> You should not trust it. Fork it and run `npm ci && npm run test && npm run build && npm run verify`. The script is in the repo; the CI run is public.
