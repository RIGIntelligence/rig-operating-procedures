-- migrations/0010_sentinel_runner_poll.sql
-- Sentinel runner host (Hermes/Mac + POLL model). Adds a 'queued' state and an
-- ATOMIC CLAIM function so the launchd poll daemon (rig_ops.sentinel.poller) can
-- claim exactly one queued run without double-execution — even if more than one
-- poller ever runs. Enqueue path (sentinel-runner edge fn / webhook) writes a
-- run_state row with status='queued'; the poller flips it to 'running' atomically.
--
-- Expand-only / idempotent. Forward-only. Postgres dialect (Supabase).

-- 1. widen the status CHECK to include 'queued' (the pre-claim state).
ALTER TABLE sentinel_run_state DROP CONSTRAINT IF EXISTS sentinel_run_state_status_check;
ALTER TABLE sentinel_run_state
  ADD CONSTRAINT sentinel_run_state_status_check
  CHECK (status IN ('queued','running','converged','stopped'));
ALTER TABLE sentinel_run_state ALTER COLUMN status SET DEFAULT 'queued';

-- 2. claim bookkeeping.
ALTER TABLE sentinel_run_state ADD COLUMN IF NOT EXISTS claimed_at timestamptz;
ALTER TABLE sentinel_run_state ADD COLUMN IF NOT EXISTS claimed_by text;
CREATE INDEX IF NOT EXISTS idx_sentinel_run_state_queued
  ON sentinel_run_state (started_at) WHERE status = 'queued';

-- 3. atomic claim: flip the oldest queued run to 'running' and return it.
-- SECURITY DEFINER so the service_role poller claims under one transaction;
-- FOR UPDATE SKIP LOCKED makes concurrent pollers safe (no double-claim).
CREATE OR REPLACE FUNCTION sentinel_claim_run(p_claimed_by text)
RETURNS sentinel_run_state
LANGUAGE plpgsql
SECURITY DEFINER
SET search_path = ''
AS $$
DECLARE
  claimed public.sentinel_run_state;
BEGIN
  SELECT * INTO claimed
  FROM public.sentinel_run_state
  WHERE status = 'queued'
  ORDER BY started_at ASC
  FOR UPDATE SKIP LOCKED
  LIMIT 1;

  IF NOT FOUND THEN
    RETURN NULL;
  END IF;

  UPDATE public.sentinel_run_state
     SET status = 'running', claimed_at = now(), claimed_by = p_claimed_by, updated_at = now()
   WHERE run_id = claimed.run_id
   RETURNING * INTO claimed;

  RETURN claimed;
END $$;

-- only the service_role (the poller) may claim; revoke from anon/authenticated.
REVOKE ALL ON FUNCTION sentinel_claim_run(text) FROM PUBLIC;
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'service_role') THEN
    EXECUTE 'GRANT EXECUTE ON FUNCTION sentinel_claim_run(text) TO service_role';
  END IF;
END $$;
