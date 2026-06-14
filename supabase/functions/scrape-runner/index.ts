// supabase/functions/scrape-runner/index.ts
//
// ============================================================================
// NOT DEPLOYED — this file is the Lane A Edge Function DESCRIPTOR ONLY.
// Deploying it to Supabase (`supabase functions deploy scrape-runner`) is a
// GATE-D action performed later, by a human, with a typed `APPROVE <missionId>`.
// Nothing in this repo deploys it; no CI applies it; importing it runs nothing.
// ============================================================================
//
// LANE A — network-reachable corpus sources (shadcn, github, …).
//
// Architecture: Supabase pg_cron fires a schedule (see ../../migrations or
// sql/pg_cron_schedule.sql) that calls THIS function via pg_net for each
// `enabled` network source. The function does NOT itself scrape heavy Python
// scrapers — the deterministic scrape->stage->promote engine lives in
// app_studio/corpus/job_runner.py and runs on the worker/runner host. This Edge
// Function is the thin, network-facing TRIGGER + accounting front door:
//
//   1. Reads the source's control row from `corpus_sources`
//      (enabled / kill_switch / cost_cap). A disabled or kill-switched source
//      returns immediately WITHOUT opening a run.
//   2. Enforces the OVERLAP LOCK: refuses if a 'running' scrape_runs row already
//      exists for the source (matching job_runner.acquire_overlap_lock).
//   3. Invokes the runner endpoint on the worker host (RUNNER_INVOKE_URL),
//      passing the resolved kill_switch + cost_cap so the runner honors them.
//   4. The runner writes the scrape_runs row with READ-BACK counts; this
//      function just returns its result.
//
// The kill_switch and cost_cap CONTRACT is identical to the local lane: the
// runner polls kill_switch mid-run and caps cost_spent at cost_cap. This file
// never invents counts — it only triggers and relays.
//
// Secrets are read by REFERENCE from the environment (Supabase function secrets),
// never inlined. Required env (set at deploy time, Gate-D):
//   SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, RUNNER_INVOKE_URL, RUNNER_SHARED_SECRET

import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

interface CorpusSource {
  name: string;
  enabled: boolean;
  kill_switch: boolean;
  cost_cap: number | null;
}

interface RunResult {
  run_id: string | null;
  status: "completed" | "killed" | "cost_capped" | "refused_overlap" | "error";
  items_seen: number;
  items_staged: number;
  items_promoted: number;
  cost_spent: number;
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
    return json({ status: "error", error: "missing required env (set at Gate-D deploy)" }, 500);
  }

  let source: string;
  try {
    const body = await req.json();
    source = String(body?.source ?? "").trim();
  } catch {
    return json({ status: "error", error: "body must be {\"source\": \"<name>\"}" }, 400);
  }
  if (!source) return json({ status: "error", error: "source is required" }, 400);

  const db = createClient(SUPABASE_URL, SERVICE_KEY);

  // 1. Control row: enabled + kill_switch + cost_cap.
  const { data: ctrl, error: ctrlErr } = await db
    .from("corpus_sources")
    .select("name, enabled, kill_switch, cost_cap")
    .eq("name", source)
    .maybeSingle<CorpusSource>();

  if (ctrlErr) return json({ status: "error", error: ctrlErr.message }, 500);
  if (!ctrl) return json({ status: "skipped", reason: "unknown source" }, 404);
  if (!ctrl.enabled) return json({ status: "skipped", reason: "source disabled" });
  if (ctrl.kill_switch) return json({ status: "skipped", reason: "kill_switch engaged" });

  // 2. Overlap lock — refuse if a run is already 'running' for this source.
  const { count, error: lockErr } = await db
    .from("scrape_runs")
    .select("run_id", { count: "exact", head: true })
    .eq("source", source)
    .eq("status", "running");

  if (lockErr) return json({ status: "error", error: lockErr.message }, 500);
  if ((count ?? 0) > 0) {
    return json({ status: "refused_overlap", reason: "a run is already running" });
  }

  // 3. Invoke the runner host with the resolved control values. The runner opens
  //    the scrape_runs row, honors kill_switch + cost_cap, and writes READ-BACK
  //    counts. This function relays the runner's result verbatim.
  const headers: Record<string, string> = { "content-type": "application/json" };
  if (RUNNER_SECRET) headers["authorization"] = `Bearer ${RUNNER_SECRET}`;

  let result: RunResult;
  try {
    const resp = await fetch(RUNNER_INVOKE_URL, {
      method: "POST",
      headers,
      body: JSON.stringify({
        source,
        cost_cap: ctrl.cost_cap,
        // The runner re-reads kill_switch from corpus_sources mid-run; we pass
        // the snapshot too so a source killed between trigger and run still stops.
        kill_switch: ctrl.kill_switch,
      }),
    });
    result = (await resp.json()) as RunResult;
  } catch (e) {
    return json({ status: "error", error: `runner invoke failed: ${String(e)}` }, 502);
  }

  return json(result);
});
