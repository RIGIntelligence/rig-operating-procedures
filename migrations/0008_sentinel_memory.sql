-- migrations/0008_sentinel_memory.sql
-- Sentinel — the 4-layer QA memory substrate. Backs the /sentinel engine and the
-- /sentinel-harness goal-locked converge loop (see .claude/commands/sentinel.md,
-- .claude/commands/sentinel-harness.md, docs/authored-experience/build-cards/bc-sentinel.md).
--
-- Sentinel is a continuous QA "proof engine": every QA run normalizes intent,
-- exercises impacted flows, classifies failures (bug|flake|drift), heals
-- fragility WITHOUT masking defects, and seals a proof artifact. This file is the
-- persistence layer for that loop, expressed as FOUR memory layers that compound
-- across runs:
--
--   L1 Working    -> sentinel_run_state    current run: phase, in-flight flows   (mutable, latest-per-goal)
--   L2 Episodic   -> sentinel_run_history  one row per completed run, proof-chained (APPEND-ONLY)
--   L3 Semantic   -> sentinel_intent       the Goal Card: intent, invariants, must-never (curated)
--   L4 Failure    -> sentinel_failures     known bugs/flakes/drift + learned recipes (grows)
--
-- Plus a control table:
--   sentinel_targets   the repos/PRs Sentinel watches (enabled / kill_switch),
--                      mirroring the corpus_sources control-row contract used by
--                      scrape-runner. The GitHub webhook reads this before acting.
--
-- L2 chains into 0003_proof_tables: sentinel_run_history.proof_packet_sha256
-- references the append-only, hash-chained proof_packets substrate — a run is
-- "done" only when it points at a sealed ProofPacket. "Verified, not counted."
--
-- ===========================================================================
-- FILES ONLY — NEVER executed against a live DB without an explicit, Gate-D
-- approved `rigapp db migrate` (typed APPROVE <missionId>). No migration runner
-- applies this automatically. Importing/reading it runs nothing.
-- Expand-only: every change is CREATE ... IF NOT EXISTS with safe defaults.
-- Nothing existing is dropped or narrowed. Idempotent (re-runnable).
-- Forward-only. Postgres dialect (psycopg2 / Supabase).
-- ===========================================================================
--
-- DOWN MIGRATION NOTE (manual, destructive — do NOT run without Gate-D):
--   DROP TABLE IF EXISTS sentinel_failures;
--   DROP TABLE IF EXISTS sentinel_run_history;
--   DROP TABLE IF EXISTS sentinel_intent;
--   DROP TABLE IF EXISTS sentinel_run_state;
--   DROP TABLE IF EXISTS sentinel_targets;
-- Dropping sentinel_run_history discards the QA audit trail — irreversible.
-- The REVOKE below means the app role cannot UPDATE/DELETE episodic rows; a
-- down-migration requires a superuser/owner role and is a deliberate Gate-D action.
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- sentinel_targets — control rows for what Sentinel watches.
-- One row per watched repo or PR. `enabled`/`kill_switch` gate the webhook and
-- the runner exactly like corpus_sources gates scrape-runner. `webhook_secret_ref`
-- is a REFERENCE (env/secret-manager key name), never the secret itself.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sentinel_targets (
    target_id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    repo_full_name     text NOT NULL,                 -- "owner/repo"
    kind               text NOT NULL DEFAULT 'repo'   -- 'repo' | 'pr'
                         CHECK (kind IN ('repo', 'pr')),
    pr_number          integer,                        -- NULL for repo-level
    enabled            boolean NOT NULL DEFAULT true,
    kill_switch        boolean NOT NULL DEFAULT false,
    gate_d             text NOT NULL DEFAULT 'none'    -- outward action requiring typed APPROVE
                         CHECK (gate_d IN ('none', 'merge', 'deploy')),
    webhook_secret_ref text,                           -- env key NAME, never the value
    created_at         timestamptz NOT NULL DEFAULT now(),
    updated_at         timestamptz NOT NULL DEFAULT now(),
    UNIQUE (repo_full_name, kind, pr_number)
);
CREATE INDEX IF NOT EXISTS idx_sentinel_targets_enabled
    ON sentinel_targets (enabled) WHERE enabled = true;

-- ---------------------------------------------------------------------------
-- L3 · sentinel_intent — the normalized Goal Card (the "what it should do").
-- One curated row per (target, goal). The semantic memory the harness locks
-- before any run and re-reads every iteration. Mutable: intent is curated.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sentinel_intent (
    goal_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    target_id      uuid REFERENCES sentinel_targets (target_id) ON DELETE SET NULL,
    target         text NOT NULL,                      -- "pr:1234" | "path:./app" | "running-app"
    goal           text NOT NULL,                      -- one sentence, the OUTCOME
    done_test      text NOT NULL,                      -- observable proof, buyer/outcome terms (never a count)
    invariants     jsonb NOT NULL DEFAULT '[]'::jsonb, -- hard rules that must hold
    must_never     jsonb NOT NULL DEFAULT '[]'::jsonb, -- behaviors that must never happen
    acceptance     jsonb NOT NULL DEFAULT '[]'::jsonb, -- acceptance criteria per flow
    out_of_scope   jsonb NOT NULL DEFAULT '[]'::jsonb, -- named adjacent things not being proven
    created_at     timestamptz NOT NULL DEFAULT now(),
    updated_at     timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_sentinel_intent_target ON sentinel_intent (target);

-- ---------------------------------------------------------------------------
-- L1 · sentinel_run_state — working memory for the in-flight run.
-- One row per active run; the converge loop updates phase + in-flight flow ids.
-- Mutable by design (this is scratch state). Latest row per goal is "now".
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sentinel_run_state (
    run_id      uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    goal_id     uuid REFERENCES sentinel_intent (goal_id) ON DELETE CASCADE,
    target      text NOT NULL,
    phase       text NOT NULL DEFAULT 'intake'         -- intake|plan|execute|oracle|report|seal
                  CHECK (phase IN ('intake','plan','execute','oracle','report','seal')),
    iter        integer NOT NULL DEFAULT 0,
    in_flight   jsonb NOT NULL DEFAULT '[]'::jsonb,     -- flow ids currently exercising
    status      text NOT NULL DEFAULT 'running'         -- running|converged|stopped
                  CHECK (status IN ('running','converged','stopped')),
    started_at  timestamptz NOT NULL DEFAULT now(),
    updated_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_sentinel_run_state_goal ON sentinel_run_state (goal_id);

-- ---------------------------------------------------------------------------
-- L2 · sentinel_run_history — APPEND-ONLY episodic memory.
-- One row per completed run. `proof_packet_sha256` chains into 0003 proof_packets
-- (a run is only "MET" when it points at a sealed proof). UPDATE/DELETE revoked
-- below — the QA audit trail is immutable, same contract as proof_packets.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sentinel_run_history (
    run_id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    goal_id             uuid REFERENCES sentinel_intent (goal_id) ON DELETE SET NULL,
    target              text NOT NULL,
    started_at          timestamptz NOT NULL DEFAULT now(),
    ended_at            timestamptz,
    verdict             text NOT NULL DEFAULT 'not_met'  -- met|not_met|blocked
                          CHECK (verdict IN ('met','not_met','blocked')),
    iterations          integer NOT NULL DEFAULT 0,
    flows_total         integer NOT NULL DEFAULT 0,
    bugs_confirmed      integer NOT NULL DEFAULT 0,
    flakes_healed       integer NOT NULL DEFAULT 0,
    guard_violations    integer NOT NULL DEFAULT 0,      -- assertion-guard hits; >0 => never "met"
    proof_packet_sha256 text,                            -- links to proof_packets.packet_sha256 (0003)
    commit_sha          text,
    stop_reason         text,                            -- done-test met | cap | STOP-gate | budget
    payload             jsonb NOT NULL DEFAULT '{}'::jsonb,  -- full run report (self-describing)
    created_at          timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_sentinel_run_history_target  ON sentinel_run_history (target, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_sentinel_run_history_verdict ON sentinel_run_history (verdict);
CREATE INDEX IF NOT EXISTS idx_sentinel_run_history_proof   ON sentinel_run_history (proof_packet_sha256);

-- ---------------------------------------------------------------------------
-- L4 · sentinel_failures — failure + procedural memory.
-- Known bugs, flakes, drift, root causes, quarantine, and learned test recipes
-- (selectors/waits/auth steps). Grows as the Oracle learns. `recipe` carries the
-- procedural knowledge so future runs don't start cold.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sentinel_failures (
    failure_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    target       text NOT NULL,
    flow_id      text NOT NULL,
    kind         text NOT NULL DEFAULT 'bug'            -- bug|flake|drift
                   CHECK (kind IN ('bug','flake','drift')),
    status       text NOT NULL DEFAULT 'open'           -- open|fixed|quarantined
                   CHECK (status IN ('open','fixed','quarantined')),
    root_cause   text,
    recipe       jsonb NOT NULL DEFAULT '{}'::jsonb,    -- learned fix/steps/selectors
    occurrences  integer NOT NULL DEFAULT 1,
    first_seen   timestamptz NOT NULL DEFAULT now(),
    last_seen    timestamptz NOT NULL DEFAULT now(),
    UNIQUE (target, flow_id, kind)
);
CREATE INDEX IF NOT EXISTS idx_sentinel_failures_target ON sentinel_failures (target, status);

-- ---------------------------------------------------------------------------
-- Append-only enforcement on L2 episodic (mirrors 0003 proof_packets).
-- The app/anon roles may INSERT and SELECT only. UPDATE/DELETE are revoked so
-- the QA audit trail is tamper-evident. (Owner/superuser bypasses for Gate-D
-- down-migrations only.)
-- ---------------------------------------------------------------------------
DO $$
BEGIN
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'authenticated') THEN
    EXECUTE 'REVOKE UPDATE, DELETE ON sentinel_run_history FROM authenticated';
  END IF;
  IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'anon') THEN
    EXECUTE 'REVOKE UPDATE, DELETE ON sentinel_run_history FROM anon';
  END IF;
END $$;

-- ---------------------------------------------------------------------------
-- Row Level Security — service role writes; authenticated reads. Expand-only:
-- enabling RLS + additive policies. (Supabase enables RLS per-table.)
-- ---------------------------------------------------------------------------
ALTER TABLE sentinel_targets     ENABLE ROW LEVEL SECURITY;
ALTER TABLE sentinel_intent      ENABLE ROW LEVEL SECURITY;
ALTER TABLE sentinel_run_state   ENABLE ROW LEVEL SECURITY;
ALTER TABLE sentinel_run_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE sentinel_failures    ENABLE ROW LEVEL SECURITY;

DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY['sentinel_targets','sentinel_intent','sentinel_run_state','sentinel_run_history','sentinel_failures']
  LOOP
    -- authenticated may read (dashboards); service_role does everything (runner/webhook).
    EXECUTE format(
      'DROP POLICY IF EXISTS %I ON %I; CREATE POLICY %I ON %I FOR SELECT TO authenticated USING (true);',
      t || '_read', t, t || '_read', t);
    EXECUTE format(
      'DROP POLICY IF EXISTS %I ON %I; CREATE POLICY %I ON %I FOR ALL TO service_role USING (true) WITH CHECK (true);',
      t || '_svc', t, t || '_svc', t);
  END LOOP;
END $$;

-- updated_at touch trigger (shared) — reuse if it already exists.
CREATE OR REPLACE FUNCTION sentinel_touch_updated_at() RETURNS trigger AS $$
BEGIN NEW.updated_at = now(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

DO $$
DECLARE t text;
BEGIN
  FOREACH t IN ARRAY ARRAY['sentinel_targets','sentinel_intent','sentinel_run_state']
  LOOP
    EXECUTE format('DROP TRIGGER IF EXISTS %I ON %I;', t || '_touch', t);
    EXECUTE format('CREATE TRIGGER %I BEFORE UPDATE ON %I FOR EACH ROW EXECUTE FUNCTION sentinel_touch_updated_at();', t || '_touch', t);
  END LOOP;
END $$;
