-- migrations/0006_scrape_runs.sql
-- p3-job-lanes: per-run accounting for the unattended scrape job runner, plus the
-- operational control columns the two job lanes (Lane A pg_cron->Edge Function,
-- Lane B launchd local worker) read to decide whether/how a source runs.
--
--   scrape_runs   — one row per job invocation, with counts READ BACK from the
--                   DB (items_seen/staged/promoted), a terminal status, a
--                   kill_switched flag, and accrued cost_spent. The 'running'
--                   row doubles as the overlap lock: a concurrent run of the same
--                   source sees it and refuses rather than double-running.
--   corpus_sources— the per-source control table: enabled, schedule (cron), a
--                   kill_switch the runner polls, and a cost_cap it enforces.
--                   New here (no prior migration created it); seeded conservatively
--                   so a freshly-migrated DB has every source DISABLED until a human
--                   turns it on.
--
-- Expand-only: every change is CREATE ... IF NOT EXISTS / ADD COLUMN IF NOT
-- EXISTS / ADD CONSTRAINT guarded by a DO-block existence check, with safe
-- defaults. Nothing existing is dropped or narrowed. Idempotent (re-runnable).
-- Follows the 000x style established by 0001-0004.
--
-- Forward-only. Postgres dialect (psycopg2 / Supabase). FILES ONLY — NEVER
-- executed against a live DB without an explicit, Gate-D-approved
-- `rigapp db migrate` invocation. No migration runner applies this automatically.
--
-- ===========================================================================
-- DOWN MIGRATION NOTE (manual, destructive — do NOT run without Gate-D):
--   DROP TABLE IF EXISTS scrape_runs;
--   ALTER TABLE corpus_sources
--       DROP COLUMN IF EXISTS enabled,
--       DROP COLUMN IF EXISTS schedule,
--       DROP COLUMN IF EXISTS kill_switch,
--       DROP COLUMN IF EXISTS cost_cap;
--   -- (Only drop the corpus_sources TABLE if this migration created it and no
--   --  later migration depends on it.)  DROP TABLE IF EXISTS corpus_sources;
-- Dropping scrape_runs discards all job accounting history — irreversible.
-- Documented only; not executed by any automated tooling.
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- scrape_runs — one row per scrape job invocation.
--   run_id        : opaque job id (the runner generates a uuid hex; PRIMARY KEY)
--   source        : the corpus source name (e.g. 'shadcn', 'github', 'indexer')
--   started_at    : when the run opened (a 'running' row is the overlap lock)
--   finished_at   : when the run reached a terminal status (NULL while running)
--   items_seen    : how many records the scraper produced (attempt count — the
--                   ONE place an attempt count is honestly recorded, as telemetry)
--   items_staged  : how many rows actually committed to rag_patterns — READ BACK
--                   from the DB, never the attempt counter
--   items_promoted: how many of those rows reached status='promoted' — READ BACK
--   status        : running | completed | killed | cost_capped | error
--   kill_switched : True iff the run halted because the kill switch tripped
--   cost_spent    : accrued cost for this run (enforced against corpus_sources.cost_cap)
--   error         : scrubbed error text on a failed run (DSN never logged)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS scrape_runs (
    run_id         TEXT        PRIMARY KEY,
    source         TEXT        NOT NULL,
    started_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at    TIMESTAMPTZ,
    items_seen     INTEGER     NOT NULL DEFAULT 0,
    items_staged   INTEGER     NOT NULL DEFAULT 0,
    items_promoted INTEGER     NOT NULL DEFAULT 0,
    status         TEXT        NOT NULL DEFAULT 'running',
    kill_switched  BOOLEAN     NOT NULL DEFAULT FALSE,
    cost_spent     NUMERIC     NOT NULL DEFAULT 0,
    error          TEXT
);

-- status allowlist (mirrors the runner's terminal vocabulary).
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'scrape_runs_status_chk'
    ) THEN
        ALTER TABLE scrape_runs
            ADD CONSTRAINT scrape_runs_status_chk
            CHECK (status IN ('running', 'completed', 'killed', 'cost_capped', 'error'));
    END IF;
END$$;

-- Overlap-lock probe index: the runner asks
--   SELECT COUNT(*) FROM scrape_runs WHERE source=%s AND status='running'
-- before opening a new run. Index it so the lock check stays cheap.
CREATE INDEX IF NOT EXISTS scrape_runs_source_status_idx
    ON scrape_runs (source, status);

-- A partial UNIQUE index would hard-enforce one running row per source at the DB
-- level. We keep it as a guarded ADD so a DB that already has overlapping legacy
-- rows is not broken by the migration; the runner's COUNT check is the primary
-- guard, this index is defense-in-depth where the data is clean.
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_class WHERE relname = 'scrape_runs_one_running_per_source_uq'
    ) THEN
        BEGIN
            EXECUTE
                'CREATE UNIQUE INDEX scrape_runs_one_running_per_source_uq '
                'ON scrape_runs (source) WHERE status = ''running''';
        EXCEPTION WHEN OTHERS THEN
            RAISE NOTICE 'scrape_runs unique-running index skipped (% — pre-existing overlapping rows?)', SQLERRM;
        END;
    END IF;
END$$;

-- ---------------------------------------------------------------------------
-- corpus_sources — per-source operational control. Created here if absent.
--   name        : the source name (PK), matching the in-code scrapers.registry
--   enabled     : the lanes only run a source when enabled — DEFAULT FALSE so a
--                 freshly-migrated DB runs NOTHING until a human turns it on
--   schedule    : cron expression for the lane scheduler (NULL = unscheduled)
--   kill_switch : a per-source emergency stop the runner polls mid-run; DEFAULT
--                 FALSE. Flipping TRUE halts in-flight + future runs for the source
--   cost_cap    : NUMERIC ceiling on a single run's cost_spent (NULL = uncapped)
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS corpus_sources (
    name        TEXT PRIMARY KEY
);

ALTER TABLE corpus_sources
    ADD COLUMN IF NOT EXISTS enabled     BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS schedule    TEXT,
    ADD COLUMN IF NOT EXISTS kill_switch BOOLEAN NOT NULL DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS cost_cap    NUMERIC;

-- Seed the known sources DISABLED + kill_switch off + uncapped. ON CONFLICT DO
-- NOTHING so re-running the migration never clobbers a human's later edits
-- (enabling a source, setting a schedule, tripping a kill switch).
INSERT INTO corpus_sources (name, enabled, schedule, kill_switch, cost_cap)
VALUES
    ('static',  FALSE, NULL, FALSE, NULL),
    ('recall',  FALSE, NULL, FALSE, NULL),
    ('shadcn',  FALSE, NULL, FALSE, NULL),
    ('github',  FALSE, NULL, FALSE, NULL),
    ('indexer', FALSE, NULL, FALSE, NULL),
    -- 'agents' = the agent-fleet indexer (app_studio/scrapers/agent_indexer.py).
    -- Seeded HERE (not in a later migration) so nothing ships AFTER the grandfather
    -- (0007) — the grandfather must remain the FINAL migration so no later file can
    -- re-stage what it promoted. Same safe posture as every other source: DISABLED,
    -- kill_switch off, uncapped; a human must flip enabled=TRUE to run it. This row
    -- writes NO rag_patterns and promotes nothing — it only registers the control row.
    ('agents',  FALSE, NULL, FALSE, NULL)
ON CONFLICT (name) DO NOTHING;
