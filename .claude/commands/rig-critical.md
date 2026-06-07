---
description: Critical Process Spotlight — identify the 3-5 make-or-break processes, gate each with a tighter energy SLA + hash-bound visual proof.
---

Every app has 2-5 things that absolutely must work. Spotlight them: extra detail, tighter gating,
working proof, and **visual** proof.

1. **Identify (planning, after SpecPacket):**
   `rigapp critical identify --dir <mission_dir> [--write]`
   Turns the SpecPacket's 3-5 `criticalCapabilities` into a `CriticalProcessPacket` — each process
   gets a TIGHTER energy SLA (`p_floor=0.05`, stricter than the global `0.01`) + a visual-proof
   requirement. The 3-5 bound is enforced by the critical-set gate. `--write` seals the packet.

2. **Prove (EVOLVE / seal):**
   `rigapp critical prove --dir <mission_dir> --serve <built_app_dir>`
   (or `--app-url <url>` to point at an already-running app). Each critical process must pass
   `g12_critical_visual` — a hard AND of: (1) its dedicated tests GREEN (read from
   `ProofPacket.criticalResults`; a missing result blocks), (2) its tighter energy SLA met
   (`score_energy` at the lower p_floor — this is where the Calibration-v2 energy gate becomes
   load-bearing), (3) a hash-bound **visual proof** — a real headless-Chromium screenshot + trace
   of the running app, captured by `process/playwright_capture.py` and content-bound to the
   ProofPacket. The same capture runs inside the full loop: `rigapp run full --dir <m> --serve <dir>`.
   Exit: 0 sealed · 1 blocked · 81 visual proof unavailable.

Honest-by-construction: if the browser/app isn't available to capture, g12 reports
`VISUAL_PROOF_UNAVAILABLE` — a DISTINCT non-pass (exit 81), never a fabricated screenshot-green.
Break a critical process (failed test, surprising count, or tampered screenshot) → g12 BLOCKS,
visibly RED. A critical process cannot seal unproven.
