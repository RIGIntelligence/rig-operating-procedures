-- 0003_lattice.sql — RIG OP v2 memory lattice L2 (episodic) + the improvement-contract log, live.
-- L2 episodic: runs, decisions, failures, repairs (ProofPacket-gated on write). improvement_log:
-- the metric pack over time -> weekly ImprovementProofPackets. Namespaced rig_ops.*. Idempotent.

CREATE TABLE IF NOT EXISTS rig_ops.episodes (
    id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    procedure     text NOT NULL,
    kind          text NOT NULL,             -- run | decision | failure | repair
    scope         text NOT NULL,
    summary       text NOT NULL,
    proofpacket   text NOT NULL,             -- gate: no episode without a ProofPacket hash/ref
    payload       jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS rig_ops.improvement_log (
    id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    procedure     text NOT NULL,
    primary_metric text NOT NULL,
    before_val    double precision NOT NULL,
    after_val     double precision NOT NULL,
    factor        double precision NOT NULL,
    target_factor double precision NOT NULL,
    met           boolean NOT NULL,
    week          date NOT NULL DEFAULT current_date,
    created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_rig_ops_episodes_proc ON rig_ops.episodes (procedure, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_rig_ops_improve_proc  ON rig_ops.improvement_log (procedure, week DESC);

ALTER TABLE rig_ops.episodes        ENABLE ROW LEVEL SECURITY;
ALTER TABLE rig_ops.improvement_log ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS scope_read ON rig_ops.episodes;
CREATE POLICY scope_read ON rig_ops.episodes FOR SELECT
    USING (scope = current_setting('rig_ops.scope', true) OR scope = 'public');
