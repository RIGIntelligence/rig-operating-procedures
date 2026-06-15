-- 0004_telemetry.sql — RIG OP v2 Component 6 observability: per-run telemetry, live.
-- Every procedure run writes a trajectory span here; the weekly cron aggregates these into the
-- metric pack and seals ImprovementProofPackets (rig_ops.improvement_log, from 0003). Namespaced. Idempotent.

CREATE TABLE IF NOT EXISTS rig_ops.run_telemetry (
    id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    procedure     text NOT NULL,
    scope         text NOT NULL DEFAULT 'rig:run',
    solved        boolean NOT NULL,           -- did the run reach its done-test?
    tokens        integer NOT NULL DEFAULT 0,
    latency_ms    integer NOT NULL DEFAULT 0,
    eval_passed   boolean,                    -- online eval verdict (null = not evaluated)
    deviation_sigma double precision,         -- deviate-engine sigma (null = n/a)
    escalated     boolean NOT NULL DEFAULT false,
    week          date NOT NULL DEFAULT current_date,
    created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_rig_ops_tele_proc_week ON rig_ops.run_telemetry (procedure, week);

ALTER TABLE rig_ops.run_telemetry ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS scope_read ON rig_ops.run_telemetry;
CREATE POLICY scope_read ON rig_ops.run_telemetry FOR SELECT
    USING (scope = current_setting('rig_ops.scope', true) OR scope = 'public' OR scope = 'rig:run');
