// supabase/functions/sentinel-webhook/index.ts
//
// Sentinel — GitHub PR interception front door (Ito-style). GitHub POSTs
// pull_request events here; the function HMAC-verifies the signature, honors the
// sentinel_targets control row (enabled / kill_switch), and ENQUEUES a run by
// inserting a 'queued' sentinel_run_state row DIRECTLY (no HTTP hop — it already
// holds the service-role client). The rig_ops.sentinel.poller daemon then claims
// and executes it. This function never merges and never fabricates a verdict.
//
// Deployed with verify_jwt=false because GitHub cannot send a Supabase JWT — the
// function authenticates the caller itself via the GitHub HMAC signature.
//
// SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY are auto-injected by Supabase.
// Required secret (set on the function): GITHUB_WEBHOOK_SECRET (matches the App).

import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } });
}

async function verifySignature(secret: string, payload: string, header: string | null): Promise<boolean> {
  if (!header || !header.startsWith("sha256=")) return false;
  const key = await crypto.subtle.importKey(
    "raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"],
  );
  const mac = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(payload));
  const expected = "sha256=" + Array.from(new Uint8Array(mac)).map((b) => b.toString(16).padStart(2, "0")).join("");
  if (expected.length !== header.length) return false;
  let diff = 0;
  for (let i = 0; i < expected.length; i++) diff |= expected.charCodeAt(i) ^ header.charCodeAt(i);
  return diff === 0;
}

Deno.serve(async (req: Request): Promise<Response> => {
  const SUPABASE_URL = Deno.env.get("SUPABASE_URL");
  const SERVICE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const WEBHOOK_SECRET = Deno.env.get("GITHUB_WEBHOOK_SECRET");
  if (!SUPABASE_URL || !SERVICE_KEY || !WEBHOOK_SECRET) {
    return json({ error: "missing required env (set GITHUB_WEBHOOK_SECRET on the function)" }, 500);
  }
  if (req.method !== "POST") return json({ error: "method not allowed" }, 405);

  const raw = await req.text();
  if (!(await verifySignature(WEBHOOK_SECRET, raw, req.headers.get("x-hub-signature-256")))) {
    return json({ error: "invalid signature" }, 401);
  }
  if (req.headers.get("x-github-event") !== "pull_request") {
    return json({ ok: true, ignored: req.headers.get("x-github-event") });
  }

  const payload = JSON.parse(raw) as {
    action?: string; number?: number;
    repository?: { full_name?: string };
    pull_request?: { number?: number; title?: string; head?: { sha?: string } };
  };
  const ACTIONABLE = new Set(["opened", "synchronize", "reopened", "ready_for_review"]);
  if (!payload.action || !ACTIONABLE.has(payload.action)) {
    return json({ ok: true, ignored_action: payload.action });
  }
  const repo = payload.repository?.full_name;
  const prNumber = payload.pull_request?.number ?? payload.number;
  if (!repo || !prNumber) return json({ ok: true, ignored: "missing repo/pr" });

  const supabase = createClient(SUPABASE_URL, SERVICE_KEY, { auth: { persistSession: false } });

  // control row for this PR (honor enabled / kill_switch)
  const { data: target } = await supabase
    .from("sentinel_targets")
    .upsert({ repo_full_name: repo, kind: "pr", pr_number: prNumber },
            { onConflict: "repo_full_name,kind,pr_number", ignoreDuplicates: false })
    .select("target_id, enabled, kill_switch")
    .single<{ target_id: string; enabled: boolean; kill_switch: boolean }>();
  if (target && (!target.enabled || target.kill_switch)) {
    return json({ ok: true, triggered: false, reason: "target disabled or kill-switched" });
  }

  const targetKey = `pr:${prNumber}`;
  // overlap lock — don't stack runs on the same PR
  const { data: existing } = await supabase
    .from("sentinel_run_state").select("run_id").eq("target", targetKey)
    .in("status", ["queued", "running"]).maybeSingle<{ run_id: string }>();
  if (existing) return json({ ok: true, triggered: false, reason: "run already queued/running", run_id: existing.run_id });

  // lock the Goal Card + ENQUEUE directly (poller claims it)
  const { data: intent } = await supabase
    .from("sentinel_intent")
    .insert({
      target: targetKey, target_id: target?.target_id ?? null,
      goal: `Prove PR #${prNumber} on ${repo} does not regress impacted user flows`,
      done_test: "every impacted flow passes with a proof artifact and zero assertion-guard violations",
    })
    .select("goal_id").single<{ goal_id: string }>();

  const { data: state, error } = await supabase
    .from("sentinel_run_state")
    .insert({ target: targetKey, goal_id: intent?.goal_id ?? null, phase: "intake", status: "queued" })
    .select("run_id").single<{ run_id: string }>();
  if (error) return json({ ok: false, error: error.message }, 500);

  return json({ ok: true, triggered: true, repo, pr: prNumber, run_id: state.run_id });
});
