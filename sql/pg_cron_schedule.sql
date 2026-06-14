-- sql/pg_cron_schedule.sql
--
-- ===========================================================================
-- NOT APPLIED — this file is the Lane A SCHEDULE DESCRIPTOR ONLY.
-- Applying it to a live Supabase database (scheduling real cron jobs that call
-- an Edge Function over the network) is a GATE-D action performed later, by a
-- human, with a typed `APPROVE <missionId>`. Nothing in this repo runs it; no
-- migration runner applies it. It lives under sql/ (not migrations/) precisely
-- so the migrate path never auto-executes it.
-- ===========================================================================
--
-- LANE A scheduler: Supabase pg_cron + pg_net -> the scrape-runner Edge Function
-- (../supabase/functions/scrape-runner/index.ts) for each ENABLED network source.
--
-- Contract honored here:
--   * One cron entry per network-reachable source. Local-only sources
--     ('static', 'recall', 'indexer' over private clones) are LANE B (launchd)
--     and are intentionally NOT scheduled here.
--   * The Edge Function itself re-checks enabled / kill_switch / overlap before
--     doing any work, so a disabled or kill-switched source is a cheap no-op even
--     if its cron entry exists. The schedule is the trigger; the function is the
--     guard.
--   * The function and runner enforce kill_switch + cost_cap and write scrape_runs
--     rows with READ-BACK counts. This SQL only fires the trigger on a cadence.
--
-- Prerequisites (installed/configured at Gate-D deploy, NOT here):
--   CREATE EXTENSION IF NOT EXISTS pg_cron;
--   CREATE EXTENSION IF NOT EXISTS pg_net;
-- and a Vault secret holding the function's service-role bearer token, read BY
-- REFERENCE below (never inline the key).

-- ---------------------------------------------------------------------------
-- A helper that fires the Edge Function for one source via pg_net. Defined so
-- each cron entry is a one-liner and the overlap/enabled guard stays in the
-- function, not duplicated across schedule rows.
--   url   : the deployed function URL  (set at Gate-D; placeholder below)
--   token : read from Vault by reference (never inlined)
-- ---------------------------------------------------------------------------
-- NOTE: the URL and the Vault secret name below are PLACEHOLDERS to be filled in
-- at Gate-D deploy. They are intentionally non-functional defaults so an
-- accidental apply cannot reach a real endpoint.
CREATE OR REPLACE FUNCTION rig_trigger_scrape(p_source TEXT)
RETURNS BIGINT
LANGUAGE plpgsql
AS $$
DECLARE
    v_url   TEXT;
    v_token TEXT;
    v_req   BIGINT;
BEGIN
    -- Resolve the function URL + bearer token at call time from configuration /
    -- Vault. These reads are BY REFERENCE; no secret is stored in this file.
    v_url   := current_setting('rig.scrape_runner_url', TRUE);   -- e.g. https://<ref>.functions.supabase.co/scrape-runner
    v_token := current_setting('rig.scrape_runner_token', TRUE); -- service-role bearer (set via Vault at deploy)

    IF v_url IS NULL OR v_url = '' THEN
        RAISE NOTICE 'rig_trigger_scrape: scrape_runner_url unset — no-op (Gate-D not yet applied)';
        RETURN NULL;
    END IF;

    SELECT net.http_post(
        url     := v_url,
        headers := jsonb_build_object(
            'content-type',  'application/json',
            'authorization', 'Bearer ' || COALESCE(v_token, '')
        ),
        body    := jsonb_build_object('source', p_source)
    ) INTO v_req;

    RETURN v_req;
END;
$$;

-- ---------------------------------------------------------------------------
-- Schedule one entry per ENABLED network source. cron.schedule is idempotent on
-- jobname (re-scheduling the same jobname replaces the prior definition), so a
-- re-apply does not stack duplicate jobs.
--
-- Cadences are conservative defaults (every 6 hours, staggered) — a human tunes
-- them per source via corpus_sources.schedule at Gate-D. The function's
-- enabled/kill_switch/overlap guards make an over-eager cadence safe.
-- ---------------------------------------------------------------------------

-- shadcn — network-reachable registry scraper.
SELECT cron.schedule(
    'rig-scrape-shadcn',
    '0 */6 * * *',                       -- every 6 hours, on the hour
    $$ SELECT rig_trigger_scrape('shadcn'); $$
);

-- github — network-reachable TSX scraper (slow; offset to avoid colliding).
SELECT cron.schedule(
    'rig-scrape-github',
    '30 */6 * * *',                      -- every 6 hours, at :30
    $$ SELECT rig_trigger_scrape('github'); $$
);

-- ---------------------------------------------------------------------------
-- Lane B sources are deliberately absent: 'static' / 'recall' / private-clone
-- 'indexer' run on the LOCAL worker (launchd) where the clones live and where
-- restricted content never leaves the host. Do NOT add them here.
-- ---------------------------------------------------------------------------

-- To UNSCHEDULE (Gate-D, manual):
--   SELECT cron.unschedule('rig-scrape-shadcn');
--   SELECT cron.unschedule('rig-scrape-github');
