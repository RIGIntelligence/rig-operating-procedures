-- migrations/0003_proof_tables.sql
-- p1-gev-intake: the append-only proof / revoke / approval substrate that backs
-- corpus promotion. Each promotion seals a hash-chained ProofPacket row; a
-- reversal records a revoke_packet; a Gate-D typed approval is logged in
-- approval_queue. UPDATE/DELETE are REVOKED so the audit trail is immutable.
--
-- Expand-only: every change is CREATE ... IF NOT EXISTS with safe defaults.
-- Nothing existing is dropped or narrowed. Idempotent (re-runnable).
--
-- Forward-only. Postgres dialect (psycopg2 / Supabase). FILES ONLY — NEVER
-- executed against a live DB without an explicit, Gate-D-approved
-- `rigapp db migrate` invocation. No migration runner applies this automatically.
--
-- Column names mirror the in-repo proof machinery (one guarantee, one shape):
--   packet_sha256  <- proof.py packet self-hash (canonical-minus-field sha256)
--   prev_sha256    <- packet_store chain linkage ("previous" link)
--   payload        <- the full ProofPacket JSON (self-verifiable via packet_sha256)
-- and the ProtocolCard ProofPacket evidence standard (hashes, signer, timestamps,
-- source links).
--
-- ===========================================================================
-- DOWN MIGRATION NOTE (manual, destructive — do NOT run without Gate-D):
--   DROP TABLE IF EXISTS approval_queue;
--   DROP TABLE IF EXISTS revoke_packets;
--   DROP TABLE IF EXISTS proof_packets;
-- Dropping these tables discards the entire append-only promotion audit trail —
-- irreversible. Documented only; not executed by any automated tooling. Note the
-- REVOKE below means the app role cannot UPDATE/DELETE rows; a down-migration
-- requires a superuser/owner role and is a deliberate Gate-D action.
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- proof_packets — append-only, hash-chained promotion proofs.
-- One row per corpus promotion. `payload` is the full self-verifying ProofPacket
-- (its own packet_sha256 is the canonical-minus-field hash). `prev_sha256` links
-- to the prior proof's packet_sha256 (NULL at genesis) — the same tamper-evident
-- chain proof.py / packet_store implement. The app role may INSERT and SELECT
-- only; UPDATE/DELETE are revoked below.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS proof_packets (
    id             BIGSERIAL PRIMARY KEY,
    packet_sha256  TEXT NOT NULL,
    prev_sha256    TEXT,                 -- chain linkage; NULL at genesis
    rag_pattern_id BIGINT REFERENCES rag_patterns (id),
    gev_score      NUMERIC,
    gev_verdict    JSONB,
    signer         TEXT,                 -- the byte-exact Gate-D phrase that authorized it
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    payload        JSONB NOT NULL        -- the full, self-verifying ProofPacket
);

-- One sealed proof per promoted pattern (append-only at the schema level too).
CREATE UNIQUE INDEX IF NOT EXISTS proof_packets_packet_sha256_uq
    ON proof_packets (packet_sha256);
CREATE INDEX IF NOT EXISTS proof_packets_rag_pattern_idx
    ON proof_packets (rag_pattern_id);

-- ---------------------------------------------------------------------------
-- revoke_packets — append-only reversals (promoted → deprecated).
-- Same shape; records WHY a prior promotion was revoked, linking the revoked
-- proof. Append-only: a revocation is itself an immutable audit fact.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS revoke_packets (
    id              BIGSERIAL PRIMARY KEY,
    packet_sha256   TEXT NOT NULL,
    prev_sha256     TEXT,
    rag_pattern_id  BIGINT REFERENCES rag_patterns (id),
    revokes_proof   BIGINT REFERENCES proof_packets (id),
    reason          TEXT NOT NULL,
    signer          TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    payload         JSONB NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS revoke_packets_packet_sha256_uq
    ON revoke_packets (packet_sha256);
CREATE INDEX IF NOT EXISTS revoke_packets_rag_pattern_idx
    ON revoke_packets (rag_pattern_id);

-- ---------------------------------------------------------------------------
-- approval_queue — Gate-D typed approvals for promotions.
-- `required_phrase` is exactly "APPROVE <missionId>"; `granted` flips true only
-- on a byte-exact match (enforced in app code, mirrored in process/approval.py).
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS approval_queue (
    id              BIGSERIAL PRIMARY KEY,
    rag_pattern_id  BIGINT REFERENCES rag_patterns (id),
    mission_id      TEXT,
    required_phrase TEXT NOT NULL,
    granted         BOOLEAN NOT NULL DEFAULT false,
    granted_at      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS approval_queue_rag_pattern_idx
    ON approval_queue (rag_pattern_id);

-- ---------------------------------------------------------------------------
-- APPEND-ONLY ENFORCEMENT (the doctrine: UPDATE/DELETE revoked).
-- The proof + revoke ledgers are immutable: the app role may INSERT and SELECT,
-- never UPDATE or DELETE. Wrapped so re-running this migration is safe.
-- (REVOKE is idempotent; running it twice is a no-op.)
-- ---------------------------------------------------------------------------
REVOKE UPDATE, DELETE ON proof_packets  FROM PUBLIC;
REVOKE UPDATE, DELETE ON revoke_packets FROM PUBLIC;

-- If a dedicated app role exists, revoke there too (no-op if the role is absent).
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app') THEN
        EXECUTE 'REVOKE UPDATE, DELETE ON proof_packets  FROM app';
        EXECUTE 'REVOKE UPDATE, DELETE ON revoke_packets FROM app';
    END IF;
END$$;
