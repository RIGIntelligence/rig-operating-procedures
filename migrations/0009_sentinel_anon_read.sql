-- migrations/0009_sentinel_anon_read.sql
-- Sentinel — allow the read-only dashboard (anon key, role=anon) to SELECT the
-- 4-layer memory tables. WRITES remain service_role-only (the runner/webhook);
-- the L2 episodic append-only REVOKE from 0008 still stands. This only widens
-- READ to anon so the shell's SentinelPane can render runs with the publishable
-- anon key (the service_role key must NEVER ship in the frontend).
--
-- Expand-only / idempotent. Forward-only. Postgres dialect (Supabase).
-- The data here is internal QA telemetry; if it ever becomes sensitive, narrow
-- this to `authenticated` + Supabase Auth in the shell.

DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY['sentinel_targets','sentinel_intent','sentinel_run_state','sentinel_run_history','sentinel_failures']
  LOOP
    EXECUTE format(
      'DROP POLICY IF EXISTS %I ON %I; CREATE POLICY %I ON %I FOR SELECT TO anon USING (true);',
      t || '_read_anon', t, t || '_read_anon', t);
  END LOOP;
END $$;
