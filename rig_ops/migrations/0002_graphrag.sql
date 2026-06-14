-- 0002_graphrag.sql — RIG OP Standard v2, Component 5 GraphRAG layer (the "Nuclear Reactor"), live.
-- GraphRAG over Postgres (entities + relations + mentions) so recall TRAVERSES relationships instead
-- of guessing by similarity. Layers on top of the 0001 vector store. Namespaced rig_ops.*. Idempotent.

CREATE TABLE IF NOT EXISTS rig_ops.entities (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name        text NOT NULL,
    etype       text NOT NULL DEFAULT 'concept',
    scope       text NOT NULL,
    provenance  text NOT NULL,
    gate_hash   text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    UNIQUE (name, scope)
);

CREATE TABLE IF NOT EXISTS rig_ops.relations (
    id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    src         uuid NOT NULL REFERENCES rig_ops.entities(id) ON DELETE CASCADE,
    dst         uuid NOT NULL REFERENCES rig_ops.entities(id) ON DELETE CASCADE,
    rel         text NOT NULL DEFAULT 'co_occurs',
    scope       text NOT NULL,
    weight      real NOT NULL DEFAULT 1.0,
    provenance  text NOT NULL,
    gate_hash   text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    UNIQUE (src, dst, rel, scope)
);

-- entity_mentions ties the graph back to the vector store: a graph hop can boost a chunk.
CREATE TABLE IF NOT EXISTS rig_ops.entity_mentions (
    entity_id   uuid NOT NULL REFERENCES rig_ops.entities(id) ON DELETE CASCADE,
    chunk_id    uuid NOT NULL REFERENCES rig_ops.chunks(id) ON DELETE CASCADE,
    scope       text NOT NULL,
    PRIMARY KEY (entity_id, chunk_id)
);

CREATE INDEX IF NOT EXISTS idx_rig_ops_rel_src ON rig_ops.relations (src);
CREATE INDEX IF NOT EXISTS idx_rig_ops_rel_dst ON rig_ops.relations (dst);
CREATE INDEX IF NOT EXISTS idx_rig_ops_mentions_chunk ON rig_ops.entity_mentions (chunk_id);
CREATE INDEX IF NOT EXISTS idx_rig_ops_mentions_entity ON rig_ops.entity_mentions (entity_id);

ALTER TABLE rig_ops.entities        ENABLE ROW LEVEL SECURITY;
ALTER TABLE rig_ops.relations       ENABLE ROW LEVEL SECURITY;
ALTER TABLE rig_ops.entity_mentions ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS scope_read ON rig_ops.entities;
CREATE POLICY scope_read ON rig_ops.entities FOR SELECT
    USING (scope = current_setting('rig_ops.scope', true) OR scope = 'public');
DROP POLICY IF EXISTS scope_read ON rig_ops.relations;
CREATE POLICY scope_read ON rig_ops.relations FOR SELECT
    USING (scope = current_setting('rig_ops.scope', true) OR scope = 'public');
DROP POLICY IF EXISTS scope_read ON rig_ops.entity_mentions;
CREATE POLICY scope_read ON rig_ops.entity_mentions FOR SELECT
    USING (scope = current_setting('rig_ops.scope', true) OR scope = 'public');
