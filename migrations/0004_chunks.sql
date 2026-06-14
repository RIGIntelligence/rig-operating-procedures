-- migrations/0004_chunks.sql
-- p2-sources (Recall ingest): the per-chunk content store that backs DB-side
-- retrieval. Each parent document (a recall_vault row, or a rag_patterns row in
-- future) is split into deterministic chunks with a content_hash for de-dup and
-- an optional embedding vector for similarity search. This is the read path that
-- closes the recall split-brain: retrieval answers from chunks/recall_vault in
-- the DB instead of re-reading local export files.
--
-- Expand-only: every change is CREATE ... IF NOT EXISTS / ADD COLUMN IF NOT
-- EXISTS with safe defaults. Nothing existing is dropped or narrowed. Idempotent
-- (re-runnable). Follows the 000x style established by 0001-0003.
--
-- Forward-only. Postgres dialect (psycopg2 / Supabase). FILES ONLY — NEVER
-- executed against a live DB without an explicit, Gate-D-approved
-- `rigapp db migrate` invocation. No migration runner applies this automatically.
--
-- The `embedding` column uses pgvector if the extension is present; otherwise it
-- degrades to NULL-able TEXT-shaped storage (we keep it nullable so ingest can
-- run with embeddings INJECTED and disabled). The ingest path never requires the
-- vector to be populated — chunks are retrievable by content/keyword regardless.
--
-- ===========================================================================
-- DOWN MIGRATION NOTE (manual, destructive — do NOT run without Gate-D):
--   DROP TABLE IF EXISTS chunks;
--   ALTER TABLE recall_vault DROP COLUMN IF EXISTS chunked_at;
-- Dropping the chunks table discards all per-chunk content + embeddings —
-- irreversible. Documented only; not executed by any automated tooling.
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- pgvector extension (best-effort). Wrapped so a DB without the extension (or an
-- app role lacking CREATE privilege) does not fail the whole migration: the
-- chunks.embedding column falls back to a nullable JSONB form in that branch.
-- ---------------------------------------------------------------------------
DO $$
BEGIN
    BEGIN
        CREATE EXTENSION IF NOT EXISTS vector;
    EXCEPTION WHEN OTHERS THEN
        RAISE NOTICE 'pgvector unavailable (%); chunks.embedding will be JSONB', SQLERRM;
    END;
END$$;

-- ---------------------------------------------------------------------------
-- chunks — one deterministic slice of a parent document.
--   parent_kind  : 'recall_vault' | 'rag_patterns'  (which table parent_id points at)
--   parent_id    : the parent row id (BIGINT, FK-by-convention, not enforced so a
--                  parent delete does not cascade-fail this expand-only migration)
--   ordinal      : 0-based chunk index within the parent (deterministic order)
--   content      : the chunk text
--   content_hash : sha256 of the chunk content (de-dup; skip-unchanged on re-ingest)
--   embedding    : optional vector — INJECTED at ingest, nullable (no network
--                  required for ingest or retrieval)
--   sensitivity  : inherited from the parent (public/internal/private/restricted)
-- Unique on (parent_kind, parent_id, ordinal) so re-ingest is idempotent: the
-- same chunk position upserts in place rather than duplicating.
-- ---------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS chunks (
    id           BIGSERIAL PRIMARY KEY,
    parent_kind  TEXT        NOT NULL,
    parent_id    UUID        NOT NULL,
    ordinal      INTEGER     NOT NULL DEFAULT 0,
    content      TEXT        NOT NULL DEFAULT '',
    content_hash TEXT        NOT NULL DEFAULT '',
    sensitivity  TEXT        NOT NULL DEFAULT 'internal',
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- embedding column: pgvector if available, else JSONB. Added separately so the
-- table create above stays valid even when the vector type is absent.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'vector') THEN
        IF NOT EXISTS (
            SELECT 1 FROM information_schema.columns
            WHERE table_name = 'chunks' AND column_name = 'embedding'
        ) THEN
            -- 1536 dims is a common embedding width; nullable so ingest may skip it.
            EXECUTE 'ALTER TABLE chunks ADD COLUMN embedding vector(1536)';
        END IF;
    ELSE
        ALTER TABLE chunks ADD COLUMN IF NOT EXISTS embedding JSONB;
    END IF;
END$$;

-- parent_kind allowlist (mirrors the writer's two parent tables).
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'chunks_parent_kind_chk'
    ) THEN
        ALTER TABLE chunks
            ADD CONSTRAINT chunks_parent_kind_chk
            CHECK (parent_kind IN ('recall_vault', 'rag_patterns'));
    END IF;
END$$;

-- sensitivity allowlist (same vocabulary as rag_patterns / recall_vault).
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'chunks_sensitivity_chk'
    ) THEN
        ALTER TABLE chunks
            ADD CONSTRAINT chunks_sensitivity_chk
            CHECK (sensitivity IN ('public', 'internal', 'private', 'restricted'));
    END IF;
END$$;

-- Idempotent re-ingest key: one chunk per (parent_kind, parent_id, ordinal).
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'chunks_parent_ordinal_uq'
    ) THEN
        ALTER TABLE chunks
            ADD CONSTRAINT chunks_parent_ordinal_uq
            UNIQUE (parent_kind, parent_id, ordinal);
    END IF;
END$$;

-- Lookup index: retrieval fetches all chunks for a parent in order.
CREATE INDEX IF NOT EXISTS chunks_parent_idx
    ON chunks (parent_kind, parent_id, ordinal);

-- De-dup index: content_hash lookups for skip-unchanged on re-ingest.
CREATE INDEX IF NOT EXISTS chunks_content_hash_idx
    ON chunks (content_hash);

-- ---------------------------------------------------------------------------
-- recall_vault: record when a row was last chunked, so re-ingest can skip a
-- document whose content_hash is unchanged without re-reading its chunks.
-- ---------------------------------------------------------------------------
ALTER TABLE recall_vault
    ADD COLUMN IF NOT EXISTS chunked_at TIMESTAMPTZ;
