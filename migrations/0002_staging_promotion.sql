-- migrations/0002_staging_promotion.sql
-- Adds the staging→promotion lifecycle, GEV scoring, sensitivity classification,
-- and content de-duplication metadata to the corpus.
--
-- Expand-only: every change is an ADD COLUMN with a safe DEFAULT so existing
-- rows remain valid and existing readers keep working. Nothing is dropped or
-- narrowed. Idempotent (ADD COLUMN IF NOT EXISTS, Postgres 9.6+).
--
-- Forward-only. Postgres dialect (psycopg2 / Supabase). NEVER executed against a
-- live DB without an explicit, Gate-D-approved `rigapp db migrate` invocation.
--
-- ===========================================================================
-- DOWN MIGRATION NOTE (manual, destructive — do NOT run without Gate-D):
--   ALTER TABLE rag_patterns
--       DROP COLUMN IF EXISTS status,
--       DROP COLUMN IF EXISTS gev_score,
--       DROP COLUMN IF EXISTS gev_verdict,
--       DROP COLUMN IF EXISTS sensitivity,
--       DROP COLUMN IF EXISTS content_hash,
--       DROP COLUMN IF EXISTS kind;
--   ALTER TABLE recall_vault
--       DROP COLUMN IF EXISTS content_hash,
--       DROP COLUMN IF EXISTS sensitivity;
--   DROP INDEX IF EXISTS rag_patterns_status_idx;
--   DROP INDEX IF EXISTS rag_patterns_content_hash_idx;
-- Dropping columns discards staging/promotion state — irreversible. Documented
-- only; not executed by any automated tooling.
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- rag_patterns lifecycle + classification columns.
-- New rows default to 'staged' so freshly-scraped content is INVISIBLE to
-- retrieval (which filters status='promoted') until it is explicitly promoted.
-- ---------------------------------------------------------------------------
ALTER TABLE rag_patterns
    ADD COLUMN IF NOT EXISTS status      TEXT NOT NULL DEFAULT 'staged',
    ADD COLUMN IF NOT EXISTS gev_score   NUMERIC,
    ADD COLUMN IF NOT EXISTS gev_verdict JSONB,
    ADD COLUMN IF NOT EXISTS sensitivity TEXT NOT NULL DEFAULT 'internal',
    ADD COLUMN IF NOT EXISTS content_hash TEXT,
    ADD COLUMN IF NOT EXISTS kind        TEXT;

-- status allowlist. Wrapped in DO blocks: ADD CONSTRAINT has no IF NOT EXISTS.
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'rag_patterns_status_chk'
    ) THEN
        ALTER TABLE rag_patterns
            ADD CONSTRAINT rag_patterns_status_chk
            CHECK (status IN ('staged', 'candidate', 'promoted', 'rejected', 'deprecated'));
    END IF;
END$$;

-- sensitivity allowlist.
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'rag_patterns_sensitivity_chk'
    ) THEN
        ALTER TABLE rag_patterns
            ADD CONSTRAINT rag_patterns_sensitivity_chk
            CHECK (sensitivity IN ('public', 'internal', 'private', 'restricted'));
    END IF;
END$$;

-- Index the promotion filter — retrieval reads WHERE status='promoted'.
CREATE INDEX IF NOT EXISTS rag_patterns_status_idx
    ON rag_patterns (status);

-- Index content_hash for de-dup lookups.
CREATE INDEX IF NOT EXISTS rag_patterns_content_hash_idx
    ON rag_patterns (content_hash);

-- ---------------------------------------------------------------------------
-- recall_vault: add de-dup hash + sensitivity classification.
-- ---------------------------------------------------------------------------
ALTER TABLE recall_vault
    ADD COLUMN IF NOT EXISTS content_hash TEXT,
    ADD COLUMN IF NOT EXISTS sensitivity  TEXT NOT NULL DEFAULT 'internal';

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'recall_vault_sensitivity_chk'
    ) THEN
        ALTER TABLE recall_vault
            ADD CONSTRAINT recall_vault_sensitivity_chk
            CHECK (sensitivity IN ('public', 'internal', 'private', 'restricted'));
    END IF;
END$$;

CREATE INDEX IF NOT EXISTS recall_vault_content_hash_idx
    ON recall_vault (content_hash);
