# NOTHING FRONTEND IS BUILT HEADLESS

**RULE.** No frontend deliverable is "done", "verified", "working", or "shipped" on the strength of
**headless checks alone**. Anything a human will *see* or *interact with* — a page, a component, a
layout, type, color, motion, an animation, a 3D/WebGL scene — must be **rendered and looked at on a
real screen** before it counts. Headless asserts prove *function and structure*; they can never prove
*visual quality or interaction feel*. Frontend is judged by an eye, not by an exit code.

## The laws

1. **Headless verifies function, never look.** DOM queries, computed-style reads, `h1` counts, exit
   codes, "0 console errors" — these confirm the thing *exists and is wired*. They say **nothing** about
   whether it looks right, reads well, or feels good. A green headless run is *necessary, not sufficient*.
2. **Every frontend iteration produces a real rendered artifact a human can see.** Capture a screenshot
   at the real breakpoints (≥ 320 / 768 / 1440) — and for motion/3D, capture the key states (hero, the
   interaction mid-way, the end) — and **surface them to the operator**. "I built it" without a picture
   is not a deliverable.
3. **Interaction is verified in a real browser, not asserted blind.** Click, hover, scroll, drag, and
   raycast behavior must be confirmed by a real pointer on a real render. A synthetic headless click that
   "doesn't land" proves *nothing* — not that the interaction works, not that it's broken. Drive it live.
4. **Gate-V: visual sign-off is a human gate.** Like [GATE-D](./GATE-D.md) for outward actions, frontend
   has a visual gate. The agent presents the rendered evidence and states **"awaiting visual sign-off."**
   It does **not** self-certify "looks great / award-tier / SOTY" — taste is the operator's call, surfaced
   with artifacts, never asserted from a passing DOM check.
5. **GPU fidelity needs real hardware.** Shaders, WebGL quality, 60fps, post-processing, color grade —
   these **cannot** be judged in headless software-GL, which both *misrenders* and *misreports* (it can
   throw context errors a real GPU wouldn't, and hide jank a real GPU would show). Real-time visual
   fidelity is verified on a real GPU + a real eye, or it is flagged as **unverified**, never claimed.
6. **Report with the picture, not the adjective.** A frontend status leads with the screenshot / live
   render + "visual sign-off pending", followed by what headless *did* confirm (function, structure,
   a11y, no errors). Never lead — or close — with "verified / done" off a green headless run.
7. **An honest UNVERIFIED beats a fake green.** If a real browser/GPU/eye wasn't available this session,
   say so: "built + functionally checked headless; visual + interaction sign-off pending." That is the
   true state. Calling it done is a [PROOF-OR-IT-DIDNT-HAPPEN](./PROOF-OR-IT-DIDNT-HAPPEN.md) violation.

## Requirements (the checklist a frontend deliverable must satisfy)

- [ ] **Rendered, not just built** — opened in a real browser (or a real screenshot captured), not only
      asserted via DOM.
- [ ] **Screenshots at real breakpoints** — mobile (≤390), tablet (768), desktop (1440), captured + shown.
- [ ] **Motion/3D key states captured** — hero, mid-interaction, end (and the reduced-motion fallback).
- [ ] **Live interaction confirmed** — the click/hover/scroll/drag actually fires on a real render.
- [ ] **Function gates green (headless)** — 1 `h1`, JSON-LD parses, 0 console errors, no overflow, a11y,
      Lighthouse — as the *floor*, not the finish line.
- [ ] **GPU/shader fidelity** — verified on real hardware, or explicitly flagged UNVERIFIED.
- [ ] **Gate-V** — rendered evidence surfaced to the operator; visual sign-off recorded before "done."

## Why
Born 2026-06-14 from the RIG site build: an entire interactive 3D "AI is like a car" explainer — plus
nine craft batches on the flagship — were driven and "verified" almost entirely by **headless Playwright
asserts and computed-style reads**. The DOM was green every time; the actual *look, feel, and interaction*
went unseen until screenshots were finally captured. Earlier the same session, an award-tier WebGL shader
was attempted in headless software-GL: it threw "WebGL context could not be created" errors and rendered
nothing judgeable — proving headless cannot evaluate real-time visual fidelity at all. Headless green is
not frontend done. The cure: render it, look at it, drive it live, and let a human eye sign off — every time.

## How to apply
- Before calling any frontend work done: capture screenshots at the real breakpoints + key motion states,
  surface them, and run the live interaction. Lead the report with the picture.
- Treat headless asserts as the function floor (run them — they catch real wiring bugs), then go get eyes.
- For shaders/WebGL/60fps: verify on real GPU or write **UNVERIFIED** next to the claim. Never fake it.
- Record the Gate-V sign-off (operator's visual approval) the way Gate-D records outward approval.

---
*Version 1 · 2026-06-14 · [RIG-BUILD-METHOD](./RIG-BUILD-METHOD.md). Sibling to [PROOF-OR-IT-DIDNT-HAPPEN](./PROOF-OR-IT-DIDNT-HAPPEN.md) (verify the artifact) and [GATE-D](./GATE-D.md) (human gate for the irreversible) — this is the human gate for the visible.*
