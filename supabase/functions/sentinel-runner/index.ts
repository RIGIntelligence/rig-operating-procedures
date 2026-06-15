// supabase/functions/sentinel-runner/index.ts
//
// ============================================================================
// NOT DEPLOYED — this file is the Sentinel run Edge Function DESCRIPTOR ONLY.
// Deploying it (`supabase functions deploy sentinel-runner`) is a GATE-D action
// performed later, by a human, with a typed `APPROVE <missionId>`. Nothing in
// this repo deploys it; no CI applies it; importing it runs nothing.
// ============================================================================
//
// SENTINEL — the thin, network-facing TRIGGER + accounting front door for a QA
// run. It does NOT run Playwright/TestSprite itself — the heavy browser/oracle
// work lives on the runner host (the /sentinel engine + /sentinel-harness loop,
// driven by Claude Code with the Playwright/chrome-devtools/TestSprite MCPs).
// This function is the same shape as scrape-runner:
//
//   1. Reads the target's control row from `sentinel_targets`
//      (enabled / kill_switch). A disabled or kill-switched target returns
//      immediately WITHOUT opening a run.
//   2. Enforces the OVERLAP LOCK: refuses if a 'running' sentinel_run_state row
//      already exists for the same goal/target.
//   3. Opens an L1 working row (sentinel_run_state), then invokes the runner
//      endpoint on the worker host (RUNNER_INVOKE_URL) which executes the
//      Sentinel loop and writes the APPEND-ONLY L2 row (sentinel_run_history)
//      with a sealed proof_packet_sha256.
//   4. Relays the runner's result. It NEVER invents verdicts or proof — a run is
//      only "met" when the runner attaches a real ProofPacket (verified, not counted).
//
// Secrets are read BY REFERENCE from the environment (Supabase function secrets),
// never inlined. Required env (set at deploy time, Gate-D):
//   SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, RUNNER_INVOKE_URL, RUNNER_SHARED_SECRET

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

interface RunResult {
  run_id: string | null;
  verdict: "met" | "not_met" | "blocked" | "refused_overlap" | "killed" | "error";
  iterations: number;
  bugs_confirmed: number;
  flakes_healed: number;
  guard_violations: number;
  proof_packet_sha256: string | null;
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}

Deno.serve(async (req: Request): Promise<Response> => {
  // Read secrets BY REFERENCE — never inline a key.
  const SUPABASE_URL = Deno.env.get("SUPABASE_URL");
  const SERVICE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
  const RUNNER_INVOKE_URL = Deno.env.get("RUNNER_INVOKE_URL");
  const RUNNER_SECRET = Deno.env.get("RUNNER_SHARED_SECRET");

  if (!SUPABASE_URL || !SERVICE_KEY || !RUNNER_INVOKE_URL) {
    return json({ verdict: "error", error: "missing required env (set at Gate-D deploy)" }, 500);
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

  const supabase = createClient(SUPABASE_URL, SERVICE_KEY, {
    auth: { persistSession: false },
  });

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

  // 2. Overlap lock — refuse a second concurrent run on the same target.
  const targetKey = body.target ?? `${target?.repo_full_name}${target?.pr_number ? `#${target.pr_number}` : ""}`;
  const { data: running } = await supabase
    .from("sentinel_run_state")
    .select("run_id")
    .eq("target", targetKey)
    .eq("status", "running")
    .maybeSingle<{ run_id: string }>();
  if (running) {
    return json({ run_id: running.run_id, verdict: "refused_overlap" });
  }

  // 3. Open L1 working state, then invoke the runner host (heavy work off-function).
  const { data: state, error: sErr } = await supabase
    .from("sentinel_run_state")
    .insert({ target: targetKey, phase: "intake", status: "running" })
    .select("run_id")
    .single<{ run_id: string }>();
  if (sErr) return json({ verdict: "error", error: sErr.message }, 500);

  try {
    const resp = await fetch(RUNNER_INVOKE_URL, {
      method: "POST",
      headers: {
        "content-type": "application/json",
        ...(RUNNER_SECRET ? { authorization: `Bearer ${RUNNER_SECRET}` } : {}),
      },
      body: JSON.stringify({
        run_id: state.run_id,
        target: targetKey,
        goal: body.goal ?? null,
        done_test: body.done_test ?? null,
        gate_d: target?.gate_d ?? "none",
      }),
    });
    const result = (await resp.json()) as RunResult;
    // The runner host writes the APPEND-ONLY sentinel_run_history row + seals the
    // ProofPacket. This function only relays — it never fabricates a verdict.
    return json(result, resp.ok ? 200 : 502);
  } catch (e) {
    await supabase
      .from("sentinel_run_state")
      .update({ status: "stopped" })
      .eq("run_id", state.run_id);
    return json({ run_id: state.run_id, verdict: "error", error: String(e) }, 502);
  }
});
