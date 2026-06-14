# LinkedIn Engineering Post

## Post

The cheapest way to slow down a team is a starter repo with no reproducibility contract.

I see it constantly in engineering-management threads: new hire starts, clone the internal starter, and suddenly the build is red. Not because of product code — because the scaffold was never sealed.

We just open-sourced the RIG Deterministic Build Starter.

It is a Vite + TypeScript template where the README does not lead with features. It leads with a sha256. CI verifies that hash on every push. `npm run verify` proves your checkout matches the sealed state.

Why this matters for managers:
- Onboarding becomes deterministic, not a debugging lottery.
- CI failures surface before they block a release.
- The team owns the scaffold instead of fighting it.

Free repo: https://github.com/rodgersintelligence/rig-deterministic-build-starter

For teams ready to scale the full system — multi-repo orchestration, adversarial verification, EVOLVE route planning — the RIG Process OS is at rodgersintelligence.com.

If your team has paid the "works on my machine" tax, I would love to hear the story in the comments.

#engineeringmanagement #cicd #typescript #devtools

## Comment templates

Reply to "we use create-next-app":
> create-next-app is great for framework buy-in. This is for teams that want a smaller, fully-owned base with a reproducibility contract.

Reply to "just use Docker":
> Docker helps, but it does not seal your source tree or prove your tests pass at a given commit. This adds the proof layer on top.

Reply to "what about AI-generated scaffolds":
> AI can generate fast. This proves the generated state stays reproducible. Different job.
