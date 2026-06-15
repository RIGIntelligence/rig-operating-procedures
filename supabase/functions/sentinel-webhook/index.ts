// supabase/functions/sentinel-webhook/index.ts
//
// ============================================================================
// NOT DEPLOYED — this file is the Sentinel GitHub-webhook Edge Function
// DESCRIPTOR ONLY. Deploying it (`supabase functions deploy sentinel-webhook`)
// AND registering the GitHub App / repo webhook that points at it are GATE-D
// actions, performed later by a human with a typed `APPROVE <missionId>`.
// Nothing in this repo deploys it or creates the webhook; importing it runs nothing.
// ============================================================================
//
// SENTINEL — the Ito-style PR INTERCEPTION front door. GitHub POSTs pull_request
// events here. The function:
//
//   1. Verifies the HMAC-SHA256 signature (X-Hub-Signature-256) against the
//      shared webhook secret (read BY REFERENCE from env). An unverified or
//      missing signature is rejected — no run is triggered.
//   2. Filters to actionable events (pull_request: opened | synchronize | reopened).
//   3. Looks up / upserts the `sentinel_targets` control row for the repo+PR and
//      honors enabled / kill_switch. A disabled or kill-switched target ACKs the
//      webhook (200) but triggers nothing.
//   4. Triggers sentinel-runner for the PR (which opens the run + invokes the
//      runner host). It does NOT run QA inline — it is the thin trigger only.
//
// This is the "every PR re-enters the loop" entry point. The merge gate itself
// (and any merge/deploy) stays Gate-D: this function never merges.
//
// Required env (set at deploy time, Gate-D):
//   SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, GITHUB_WEBHOOK_SECRET, SENTINEL_RUNNER_URL

import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}

// Constant-time-ish HMAC verification of the GitHub signature header.
async function verifySignature(secret: string, payload: string, header: string | null): Promise<boolean> {
  if (!header || !header.startsWith("sha256=")) return false;
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const mac = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(payload));
  const expected = "sha256=" + Array.from(new Uint8Array(mac))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
  // length-checked compare
  if (expected.length !== header.length) return false;
  let diff = 0;
  for (let i = 0; i < expected.length; i++) diff |= expected.charCodeAt(i) ^ header.charCodeAt(i);
  return diff === 0;
}

Deno.serve(async (req: Request): Promise<Response> => {
  const SUPABASE_URL = Deno.env.get("SUPABASE_URL");
  const SERVICE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const WEBHOOK_SECRET = Deno.env.get("GITHUB_WEBHOOK_SECRET");
  const RUNNER_URL = Deno.env.get("SENTINEL_RUNNER_URL"); // the deployed sentinel-runner URL

  if (!SUPABASE_URL || !SERVICE_KEY || !WEBHOOK_SECRET || !RUNNER_URL) {
    return json({ error: "missing required env (set at Gate-D deploy)" }, 500);
  }
  if (req.method !== "POST") return json({ error: "method not allowed" }, 405);

  const raw = await req.text();
  const ok = await verifySignature(WEBHOOK_SECRET, raw, req.headers.get("x-hub-signature-256"));
  if (!ok) return json({ error: "invalid signature" }, 401);

  const event = req.headers.get("x-github-event");
  if (event !== "pull_request") return json({ ok: true, ignored: event });

  const payload = JSON.parse(raw) as {
    action?: string;
    number?: number;
    repository?: { full_name?: string };
    pull_request?: { number?: number; head?: { sha?: string } };
  };

  const ACTIONABLE = new Set(["opened", "synchronize", "reopened", "ready_for_review"]);
  if (!payload.action || !ACTIONABLE.has(payload.action)) {
    return json({ ok: true, ignored_action: payload.action });
  }

  const repo = payload.repository?.full_name;
  const prNumber = payload.pull_request?.number ?? payload.number;
  if (!repo || !prNumber) return json({ ok: true, ignored: "missing repo/pr" });

  const supabase = createClient(SUPABASE_URL, SERVICE_KEY, { auth: { persistSession: false } });

  // Upsert the control row for this PR; honor enabled/kill_switch.
  const { data: target } = await supabase
    .from("sentinel_targets")
    .upsert(
      { repo_full_name: repo, kind: "pr", pr_number: prNumber },
      { onConflict: "repo_full_name,kind,pr_number", ignoreDuplicates: false },
    )
    .select("target_id, enabled, kill_switch")
    .single<{ target_id: string; enabled: boolean; kill_switch: boolean }>();

  if (target && (!target.enabled || target.kill_switch)) {
    return json({ ok: true, triggered: false, reason: "target disabled or kill-switched" });
  }

  // Trigger sentinel-runner (thin). It opens the run + invokes the runner host.
  try {
    const resp = await fetch(RUNNER_URL, {
      method: "POST",
      headers: {
        "content-type": "application/json",
        authorization: `Bearer ${SERVICE_KEY}`,
      },
      body: JSON.stringify({
        target_id: target?.target_id,
        target: `pr:${prNumber}`,
        goal: `Prove PR #${prNumber} on ${repo} does not regress impacted user flows`,
      }),
    });
    const result = await resp.json();
    return json({ ok: true, triggered: true, pr: prNumber, repo, runner: result });
  } catch (e) {
    return json({ ok: true, triggered: false, error: String(e) }, 502);
  }
});
