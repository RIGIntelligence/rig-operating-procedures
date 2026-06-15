"""Sentinel runner host — the POLL-model execution substrate.

The launchd daemon `rig_ops.sentinel.poller` claims queued runs from the
rig-sentinel Supabase project (via the atomic `sentinel_claim_run` RPC),
executes the Sentinel loop (`/sentinel-harness`) on the runner host, and seals
the append-only result back. Pairs with the thin `sentinel-runner` /
`sentinel-webhook` edge functions which only ENQUEUE.

Safety: defaults to DRY-RUN (SENTINEL_LIVE != '1'). The service_role key lives
ONLY here (host env), never in the frontend or the repo.
"""
