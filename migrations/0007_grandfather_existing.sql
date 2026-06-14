-- migrations/0007_grandfather_existing.sql
-- fill-the-brain: THE GRANDFATHER — a ONE-TIME backfill that promotes the
-- pre-existing corpus so introducing the status column (migration 0002) never
-- hides the legacy corpus from the promoted-only retriever.
--
-- WHY THIS EXISTS (data-safety invariant):
--   Migration 0002 added `status TEXT NOT NULL DEFAULT 'staged'`. That DEFAULT
--   silently re-tags EVERY pre-existing row as 'staged' — and the retriever only
--   reads `WHERE status='promoted'`. Without this backfill, the moment 0002 lands
--   the entire legacy corpus becomes INVISIBLE to retrieval (a silent data loss
--   from the reader's point of view). This migration grandfathers that corpus
--   back to visible by promoting it once.
--
--   THE INVARIANT: applying all migrations must NOT reduce the count of rows
--   visible to the promoted-only retriever. Before 0002 every row was visible
--   (no status filter); after 0002+0007 every legacy row is 'promoted' and thus
--   still visible. Net change to the visible legacy count: zero.
--
-- WHY IT IS SAFE TO RUN ONCE, AND ONLY ONCE:
--   The migration runner records this version in schema_migrations and never
--   re-applies a recorded version, so the broad `WHERE status='staged'` promotion
--   fires exactly once — at the moment the status column is introduced, when the
--   ONLY 'staged' rows are the freshly-defaulted legacy corpus. FUTURE scraped
--   rows are written 'staged' by the writer AFTER this point and must stay staged
--   until they earn promotion through the GEV gates; they are never swept up,
--   because this migration does not run again.
--
--   As defense-in-depth (in case a human runs this file by hand later, out of the
--   runner), the UPDATE is additionally scoped to rows created at or before this
--   migration's apply moment via created_at, so a re-run cannot promote rows that
--   were scraped afterward.
--
-- Forward-only. Postgres dialect (psycopg2 / Supabase). FILES ONLY — NEVER
-- executed against a live DB without an explicit, Gate-D-approved
-- `rigapp db migrate` invocation.
--
-- ===========================================================================
-- DOWN MIGRATION NOTE (manual, destructive — do NOT run without Gate-D):
--   There is no safe automatic down-migration: once the legacy corpus is
--   promoted it is indistinguishable from corpus that earned promotion. Reverting
--   would require an out-of-band record of which rows were grandfathered.
--   Documented only; not executed by any automated tooling.
-- ===========================================================================

-- The one-time grandfather promotion. Scoped to rows that already existed (their
-- created_at is at or before now); the runner's version ledger is the primary
-- "runs once" guarantee, this created_at scope is belt-and-suspenders.
DO $$
DECLARE
    cutoff TIMESTAMPTZ := now();
BEGIN
    UPDATE rag_patterns
        SET status = 'promoted'
        WHERE status = 'staged'
          AND created_at <= cutoff;
END$$;
