# Sentinel Runner Host — Design Spec
**AUTHORED EXPERIENCE BUILD CARD (design increment)**
**Where the QA actually executes**

> The `sentinel-runner` / `sentinel-webhook` edge functions are thin TRIGGERS. They open a run row and hand off. The **runner host** is where the heavy Sentinel loop actually executes: a Claude Code session driving `/sentinel-harness` with the Playwright / chrome-devtools / TestSprite MCPs against the target app, then sealing the result back to Supabase. This card specs that host. It does NOT build a bespoke runner from scratch — per standing doctrine ("don't build custom runners; Hermes/OpenClaw primary; CDP bridge for browser"), it rides an execution substrate already in the fleet.

---

## What the runner host MUST do (the contract)

1. **Receive / claim a job:** `{ run_id, target, goal, done_test, gate_d }` — either pushed from the `sentinel-runner` edge function, or polled from `sentinel_run_state` (status='running').
2. **Execute the Sentinel loop:** a Claude Code session runs `/sentinel-harness "<goal>" <target>` with the **real browser** (Playwright / chrome-devtools / CDP) + TestSprite MCP. Honor `kill_switch` (poll mid-run) and `gate_d` (never merge/deploy without typed APPROVE).
3. **Seal results back (service-role only):** write the APPEND-ONLY `sentinel_run_history` row + a `proof_packets` ProofPacket (0003), update `sentinel_run_state`, upsert `sentinel_failures`. **The `service_role` key lives ONLY on the runner host — never in the FE, never in a repo.**
4. **Be on-demand + bounded:** spin per job, cap wall-time/iterations (harness `max_iters`), tear down the browser session.

**Non-negotiables it inherits:** heal-but-never-hide (assertion guard), verified-not-counted (no row marked `met` without a sealed proof), honest UNAVAILABLE over fake green.

---

## The crux decision: PUSH vs POLL

A Supabase **cloud** edge function cannot directly reach a **Mac** behind NAT without an inbound tunnel. Two shapes:

- **PUSH** — edge function `fetch`es `RUNNER_INVOKE_URL`. Requires the runner host to expose a stable inbound URL (Tailscale Funnel / relay). Lowest latency; needs exposure + a shared secret.
- **POLL** — the runner host (a launchd daemon, like the Auto-Healer) polls `sentinel_run_state` for queued runs and claims them. **No inbound exposure, no tunnel, NAT-proof.** Slightly higher latency (poll interval). Matches the existing Mac-daemon pattern.

> Recommendation: **POLL for a Mac-based runner (Option A), PUSH for a cloud runner (Option B).** Polling removes the single most fragile dependency (exposing a Mac to the internet) and reuses the launchd-daemon pattern already proven by the Auto-Healer.

---

## The options (grounded in the live fleet)

### Option A — Hermes worker on the M5 Max  ★ RECOMMENDED for v1
- **Verified live this session:** `~/.hermes/` (bin, capabilities, `chrome-cdp-profile`, Claude routing). Hermes already owns a CDP browser profile — exactly what Sentinel's browser exercisers need.
- **Shape:** a Hermes "sentinel" capability + a launchd daemon (`sentinel-runner-poll`) that polls Supabase for queued runs, runs `/sentinel-harness` in a Claude Code session via the CDP bridge (port 9300, per doctrine), seals results with the service-role key held in `~/.hermes/.env`.
- **Pros:** live today; owns the browser; no new infra; matches "Hermes/OpenClaw primary" + "CDP bridge" + "don't build custom runners"; POLL = no inbound exposure.
- **Cons:** the Mac must be awake; cold-start a Claude session per run. (Mitigate: a warm pool / the existing idle scheduler.)

### Option B — MyClaw.ai cloud runtime
- Per the standing "MyClaw.ai is the runtime" decision. Edge function PUSHes a job to a MyClaw endpoint; always-on, no Mac dependency; cloud browser for Playwright.
- **⚠️ UNVERIFIED:** I could not confirm a live MyClaw endpoint this session. Needs a status check before we wire it. If MyClaw is current, this is the right long-term home (cloud, always-on); if it's stale, scratch it.

### Option C — GitHub Actions (self-hosted or hosted runner)
- The PR webhook → a GitHub Actions workflow runs `/sentinel` on the PR head with Playwright in CI. Ephemeral, native to PRs, **no inbound URL needed** (GitHub pulls). Cons: running Claude Code + the MCP stack inside CI is heavier to wire and slower; better as a later "CI gate" mode than the primary runner.

---

## Recommended v1 path

**Option A + POLL.** A launchd `sentinel-runner-poll` daemon on the M5 Max (Hermes), claiming queued runs from `sentinel_run_state`, executing `/sentinel-harness` via the CDP bridge, sealing to `rig-sentinel`. It reuses every proven pattern (launchd daemon, CDP doctrine, Hermes runtime, service-role-on-host) and removes the fragile inbound-tunnel dependency. Graduate to **B (MyClaw)** once verified live, for cloud always-on; keep **C** as an optional CI-gate mode.

**Then** the deferred Gate-D deploys make sense: deploy `sentinel-runner` + `sentinel-webhook` (the webhook just enqueues; the poller does the work), and stand up the account-wide GitHub App ("all repos").

---

## Open decision for Mike
1. **Substrate:** A (Hermes/Mac, recommended) · B (MyClaw, pending live-check) · C (GitHub Actions CI gate).
2. **Trigger model:** POLL (recommended for A) vs PUSH (for B).
3. If B: confirm MyClaw is live + its invoke endpoint.

Once locked, the build is mechanical: the poll daemon (or push endpoint) + the service-role secret on the host + deploy the two edge functions + the GitHub App.
