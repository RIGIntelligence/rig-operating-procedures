// supabase/functions/sentinel-runner/index.ts
//
// DEPLOYED to rig-sentinel (oypilfwzbbwoaxkgyuey) 2026-06-15 via Gate-D
// (verify_jwt=true). This file is kept byte-equivalent to the deployed source.
//
// Sentinel enqueue front-door (POLL model). Inserts a 'queued' sentinel_run_state
// row; the rig_ops.sentinel.poller daemon claims it via sentinel_claim_run and
// executes the Sentinel loop on the runner host. SUPABASE_URL +
// SUPABASE_SERVICE_ROLE_KEY are auto-injected by Supabase. Never fabricates a verdict.

import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

interface SentinelTarget {
  target_id: string;
  repo_full_name: string;
  kind: "repo" | "pr";
  pr_number: number | null;
  enabled: boolean;
  kill_switch: boolean;
  gate_d: "none" | "merge" | "deploy";
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}

Deno.serve(async (req: Request): Promise<Response> => {
  const SUPABASE_URL = Deno.env.get("SUPABASE_URL");
  const SERVICE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  if (!SUPABASE_URL || !SERVICE_KEY) {
    return json({ verdict: "error", error: "missing required env" }, 500);
  }

  let body: { target_id?: string; goal?: string; done_test?: string; target?: string };
  try {
    body = await req.json();
  } catch {
    return json({ verdict: "error", error: "invalid JSON body" }, 400);
  }
  if (!body.target_id && !body.target) {
    return json({ verdict: "error", error: "target_id or target is required" }, 400);
  }

  const supabase = createClient(SUPABASE_URL, SERVICE_KEY, { auth: { persistSession: false } });

  // 1. Control row — honor enabled / kill_switch.
  const { data: target, error: tErr } = await supabase
    .from("sentinel_targets")
    .select("target_id, repo_full_name, kind, pr_number, enabled, kill_switch, gate_d")
    .eq("target_id", body.target_id ?? "")
    .maybeSingle<SentinelTarget>();
  if (tErr) return json({ verdict: "error", error: tErr.message }, 500);
  if (target && (!target.enabled || target.kill_switch)) {
    return json({ run_id: null, verdict: "blocked", reason: "target disabled or kill-switched" });
  }

  // 2. Overlap lock.
  const targetKey = body.target ?? `${target?.repo_full_name}${target?.pr_number ? `#${target.pr_number}` : ""}`;
  const { data: running } = await supabase
    .from("sentinel_run_state")
    .select("run_id")
    .eq("target", targetKey)
    .in("status", ["queued", "running"])
    .maybeSingle<{ run_id: string }>();
  if (running) {
    return json({ run_id: running.run_id, verdict: "refused_overlap" });
  }

  // 3. ENQUEUE — lock the Goal Card (L3) if provided, then insert a queued L1 row.
  let goalId: string | null = null;
  if (body.goal && body.done_test) {
    const { data: intent } = await supabase
      .from("sentinel_intent")
      .insert({ target: targetKey, target_id: target?.target_id ?? null, goal: body.goal, done_test: body.done_test })
      .select("goal_id")
      .single<{ goal_id: string }>();
    goalId = intent?.goal_id ?? null;
  }

  const { data: state, error: sErr } = await supabase
    .from("sentinel_run_state")
    .insert({ target: targetKey, goal_id: goalId, phase: "intake", status: "queued" })
    .select("run_id")
    .single<{ run_id: string }>();
  if (sErr) return json({ verdict: "error", error: sErr.message }, 500);

  return json({ run_id: state.run_id, verdict: "queued", target: targetKey });
});
