-- 0001_data_stack.sql — RIG OP Standard v2, Component 5 (Data/Memory Stack), live.
-- Idempotent. Namespaced in the rig_ops schema so it never touches public.* (shared DB).
-- Canonical 3-table spine: documents -> chunks -> embeddings, pgvector HNSW + keyword FTS, per-scope RLS.

CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA IF NOT EXISTS rig_ops;

-- documents: the operational store. Every inbound row is membrane-stamped (provenance + scope + gate_hash).
CREATE TABLE IF NOT EXISTS rig_ops.documents (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source      text        NOT NULL,
    scope       text        NOT NULL,
    provenance  text        NOT NULL,
    gate_hash   text        NOT NULL,
    content     text        NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS rig_ops.chunks (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id uuid NOT NULL REFERENCES rig_ops.documents(id) ON DELETE CASCADE,
    idx         int  NOT NULL,
    scope       text NOT NULL,
    content     text NOT NULL,
    tsv         tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
);

CREATE TABLE IF NOT EXISTS rig_ops.embeddings (
    chunk_id    uuid PRIMARY KEY REFERENCES rig_ops.chunks(id) ON DELETE CASCADE,
    scope       text        NOT NULL,
    embedding   vector(384) NOT NULL
);

-- recall indexes: HNSW for vector, GIN for keyword (the two halves of hybrid retrieval).
CREATE INDEX IF NOT EXISTS idx_rig_ops_chunks_tsv ON rig_ops.chunks USING gin (tsv);
CREATE INDEX IF NOT EXISTS idx_rig_ops_emb_hnsw   ON rig_ops.embeddings USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_rig_ops_chunks_doc ON rig_ops.chunks (document_id);

-- per-scope RLS membrane: anon/authenticated see only rows in their scope (set via SET rig_ops.scope=...)
-- or 'public'. The service role bypasses RLS; query-time scope filtering enforces it there.
ALTER TABLE rig_ops.documents  ENABLE ROW LEVEL SECURITY;
ALTER TABLE rig_ops.chunks     ENABLE ROW LEVEL SECURITY;
ALTER TABLE rig_ops.embeddings ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS scope_read ON rig_ops.documents;
CREATE POLICY scope_read ON rig_ops.documents FOR SELECT
    USING (scope = current_setting('rig_ops.scope', true) OR scope = 'public');
DROP POLICY IF EXISTS scope_read ON rig_ops.chunks;
CREATE POLICY scope_read ON rig_ops.chunks FOR SELECT
    USING (scope = current_setting('rig_ops.scope', true) OR scope = 'public');
DROP POLICY IF EXISTS scope_read ON rig_ops.embeddings;
CREATE POLICY scope_read ON rig_ops.embeddings FOR SELECT
    USING (scope = current_setting('rig_ops.scope', true) OR scope = 'public');
