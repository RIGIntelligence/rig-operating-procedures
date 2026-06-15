/**
 * sentinelClient.ts — a tiny, dependency-free Supabase REST reader for the
 * Sentinel continuous-QA proof engine. No @supabase/supabase-js (not installed);
 * just `fetch` against PostgREST with the anon key in `apikey` + Authorization.
 *
 * The Sentinel Supabase project does not exist yet — it is created later via
 * Gate-D. So this module degrades gracefully: when the env vars are absent it
 * reports `{ configured: false }` and NEVER issues a network request. An absent
 * backend is an honest "not connected", never a crash and never a fake render.
 *
 * Reads are append-only / read-only here (the pane is a spectator, like the rest
 * of the shell): it observes QA runs, it does not mutate them.
 */
const RUN_HISTORY_TABLE = "sentinel_run_history";
const DEFAULT_LIMIT = 25;
/**
 * Read VITE_SUPABASE_URL / VITE_SUPABASE_ANON_KEY from the Vite env. Returns a
 * discriminated config; if either is missing/blank, `{ configured: false }` and
 * no request is ever made.
 */
export function readSentinelConfig() {
    const env = import.meta.env ?? {};
    const url = env.VITE_SUPABASE_URL?.trim();
    const anonKey = env.VITE_SUPABASE_ANON_KEY?.trim();
    if (!url || !anonKey) {
        return { configured: false };
    }
    // strip a trailing slash so endpoint composition is stable
    return { configured: true, url: url.replace(/\/+$/, ""), anonKey };
}
/**
 * Fetch the latest `limit` rows of sentinel_run_history, newest first.
 * Never throws: failures (and the unconfigured case) come back as a typed result
 * the pane renders as an explicit state.
 */
export async function fetchSentinelRuns(limit = DEFAULT_LIMIT, signal) {
    const config = readSentinelConfig();
    if (!config.configured) {
        return { status: "not_configured" };
    }
    const endpoint = `${config.url}/rest/v1/${RUN_HISTORY_TABLE}` +
        `?select=*&order=created_at.desc&limit=${encodeURIComponent(String(limit))}`;
    try {
        const res = await fetch(endpoint, {
            method: "GET",
            headers: {
                apikey: config.anonKey,
                Authorization: `Bearer ${config.anonKey}`,
                Accept: "application/json",
            },
            signal,
        });
        if (!res.ok) {
            const body = await res.text().catch(() => "");
            const detail = body ? ` — ${truncate(body, 160)}` : "";
            return {
                status: "error",
                message: `Supabase responded ${res.status} ${res.statusText}${detail}`,
            };
        }
        const data = await res.json();
        if (!Array.isArray(data)) {
            return {
                status: "error",
                message: "Unexpected response shape (expected a JSON array of runs).",
            };
        }
        return { status: "ok", runs: data };
    }
    catch (err) {
        // AbortError fires on unmount/refresh — surface it as a benign empty error
        // the caller can choose to ignore.
        const message = err instanceof Error ? err.message : String(err);
        return { status: "error", message };
    }
}
function truncate(s, max) {
    return s.length > max ? `${s.slice(0, max)}…` : s;
}
