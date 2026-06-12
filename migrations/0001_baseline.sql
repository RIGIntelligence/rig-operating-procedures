-- migrations/0001_baseline.sql
-- Baseline schema for the RAG corpus pipeline.
--
-- This file captures the CURRENT implicit schema of the two Supabase/Postgres
-- tables the pipeline writes to. Until now the schema lived only inside the
-- upsert SQL strings (app_studio/scrapers/writer.py, app_studio/recall/sync.py)
-- and was never expressed as DDL anywhere in the repo. This makes it explicit.
--
-- Forward-only. Idempotent (IF NOT EXISTS). Postgres dialect (psycopg2 / Supabase).
-- This file is NEVER executed automatically against a live DB by the runner
-- without an explicit, Gate-D-approved `rigapp db migrate` invocation.
--
-- ===========================================================================
-- DOWN MIGRATION NOTE (manual, destructive — do NOT run without Gate-D):
--   DROP TABLE IF EXISTS rag_patterns;
--   DROP TABLE IF EXISTS recall_vault;
-- These drops are irreversible (data loss). They are documented here only so
-- the rollback path is recorded; they are intentionally NOT executed by any
-- automated tooling.
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- rag_patterns: UI pattern corpus written by the scraper pipeline.
-- Columns mirror the INSERT in app_studio/scrapers/writer.py (_INSERT_SQL).
-- The named unique constraint rag_patterns_source_url_uq is referenced by the
-- writer's `ON CONFLICT ON CONSTRAINT rag_patterns_source_url_uq` clause but
-- was never defined in-repo — it is defined here.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS rag_patterns (
    id           BIGSERIAL PRIMARY KEY,
    domain       TEXT        NOT NULL,
    archetype    TEXT        NOT NULL,
    keywords     TEXT[]      NOT NULL DEFAULT '{}',
    source       TEXT        NOT NULL,
    source_url   TEXT        NOT NULL,
    license      TEXT        NOT NULL DEFAULT '',
    stars        INTEGER     NOT NULL DEFAULT 0,
    hints        JSONB       NOT NULL DEFAULT '{}'::jsonb,
    content      TEXT        NOT NULL DEFAULT '',
    keywords_tsv TSVECTOR,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Named unique constraint the writer's ON CONFLICT clause depends on.
-- Wrapped in a DO block so re-running is a no-op (ADD CONSTRAINT has no
-- IF NOT EXISTS in Postgres).
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'rag_patterns_source_url_uq'
    ) THEN
        ALTER TABLE rag_patterns
            ADD CONSTRAINT rag_patterns_source_url_uq UNIQUE (source_url);
    END IF;
END$$;

-- Full-text search index used by the retriever (keywords_tsv @@ to_tsquery).
CREATE INDEX IF NOT EXISTS rag_patterns_keywords_tsv_idx
    ON rag_patterns USING GIN (keywords_tsv);

-- Source filter index (count_patterns(source), per-source status).
CREATE INDEX IF NOT EXISTS rag_patterns_source_idx
    ON rag_patterns (source);

-- ---------------------------------------------------------------------------
-- recall_vault: parsed Recall docs written by app_studio/recall/sync.py.
-- Columns mirror the INSERT in _UPSERT_SQL. Unique key is (filename).
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS recall_vault (
    id          BIGSERIAL PRIMARY KEY,
    filename    TEXT        NOT NULL UNIQUE,
    title       TEXT        NOT NULL DEFAULT '',
    tags        TEXT[]      NOT NULL DEFAULT '{}',
    content     TEXT        NOT NULL DEFAULT '',
    content_tsv TSVECTOR,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS recall_vault_content_tsv_idx
    ON recall_vault USING GIN (content_tsv);
