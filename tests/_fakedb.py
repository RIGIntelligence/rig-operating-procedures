"""tests/_fakedb.py — In-memory psycopg2-style fake connection for HERMETIC tests.

This lets the corpus tests exercise the writer's SAVEPOINT/read-back logic and
the retriever's status filter WITHOUT a live Supabase/Postgres. It models just
enough psycopg2 surface to be faithful:

  - SAVEPOINT / RELEASE SAVEPOINT / ROLLBACK TO SAVEPOINT semantics on a
    per-record basis (so one poisoned record does not discard the whole batch).
  - A poisoned record (raise_on_indices) that raises inside cur.execute() to
    prove the SAVEPOINT isolates it.
  - INSERT ... ON CONFLICT upserts into an in-memory store keyed by source_url,
    tagging each row with status='staged' by default (unless the params carry an
    explicit status).
  - SELECT COUNT(*) ... [WHERE source=%s] answered from the in-memory store, so
    the writer's READ-BACK counts are real reads, not echoed attempt counters.
  - A naive SELECT for the retriever that honors a WHERE status='promoted' clause
    so staged rows are filtered out at the DB boundary.

p1-gev-intake additions (ADDITIVE — the rag_patterns surface above is unchanged):
  - rows carry an integer `id` (assigned on seed/insert) so the promotion state
    machine can address them by id (UPDATE ... WHERE id=%s).
  - UPDATE rag_patterns SET status=%s WHERE id=%s  — status transitions.
  - a generic `proof_packets` table: INSERT ... RETURNING id, SELECT for the
    chain head (ORDER BY id DESC LIMIT 1), COUNT(*) WHERE rag_pattern_id=%s.
  - SELECT status, COUNT(*) ... GROUP BY status  — promotion-rate telemetry.

It is deliberately small and not a general SQL engine — it understands only the
specific statements this pipeline issues. Unknown statements return [] (permissive)
— tests must assert on real effects, never trust a silent no-op as success.
"""
from __future__ import annotations

import re
from typing import Optional


class FakeDBError(Exception):
    """Stand-in for a psycopg2 error raised by a poisoned record."""


class _Row(dict):
    pass


class FakeCursor:
    def __init__(self, conn: "FakeConn"):
        self._conn = conn
        self._result: list = []
        # Pending (uncommitted) rows are buffered here and only merged into the
        # shared store on conn.commit(). Rollback-to-savepoint trims this buffer.
        self.executed: list[tuple] = []

    # -- savepoint bookkeeping -------------------------------------------------
    def _savepoint(self, name: str) -> None:
        # Record the current length of the pending buffer so a rollback can trim.
        self._conn._savepoints[name] = len(self._conn._pending)

    def _release(self, name: str) -> None:
        self._conn._savepoints.pop(name, None)

    def _rollback_to(self, name: str) -> None:
        mark = self._conn._savepoints.get(name)
        if mark is not None:
            del self._conn._pending[mark:]

    def execute(self, sql: str, params=None):
        self.executed.append((sql, params))
        s = sql.strip()
        upper = s.upper()

        if upper.startswith("SAVEPOINT"):
            self._savepoint(_token_after(s, "SAVEPOINT"))
            return
        if upper.startswith("RELEASE SAVEPOINT"):
            self._release(_token_after(s, "RELEASE SAVEPOINT"))
            return
        if upper.startswith("ROLLBACK TO SAVEPOINT"):
            self._rollback_to(_token_after(s, "ROLLBACK TO SAVEPOINT"))
            return

        if upper.startswith("INSERT INTO RAG_PATTERNS"):
            self._conn._insert_rag(params)
            self._result = []
            return

        # ── p2: recall_vault upsert (RETURNING id) — check BEFORE generic ────
        if upper.startswith("INSERT INTO RECALL_VAULT"):
            self._result = self._conn._upsert_recall(params)
            return

        if upper.startswith("UPDATE RECALL_VAULT"):
            self._conn._update_recall(sql, params)
            self._result = []
            return

        if "FROM RECALL_VAULT" in upper and upper.startswith("SELECT COUNT(*)"):
            self._result = [(self._conn._count_recall(),)]
            return

        if "FROM RECALL_VAULT" in upper and upper.startswith("SELECT"):
            self._result = self._conn._select_recall(sql, params)
            return

        # ── p2: chunks table — insert (de-dup) + retrieval select ────────────
        if upper.startswith("INSERT INTO CHUNKS"):
            self._result = self._conn._insert_chunk(params)
            return

        if "FROM CHUNKS" in upper and upper.startswith("SELECT COUNT(*)"):
            self._result = [(self._conn._count_chunks(params, sql),)]
            return

        if "FROM CHUNKS" in upper and upper.startswith("SELECT"):
            self._result = self._conn._select_chunks(sql, params)
            return

        # ── p1: proof_packets table (check BEFORE the generic rag branches) ──
        if upper.startswith("INSERT INTO PROOF_PACKETS"):
            self._result = self._conn._insert_proof(params)
            return

        if "FROM PROOF_PACKETS" in upper and upper.startswith("SELECT COUNT(*)"):
            self._result = [(self._conn._count_proofs_for(params),)]
            return

        if "FROM PROOF_PACKETS" in upper and upper.startswith("SELECT"):
            self._result = self._conn._select_proofs(sql, params)
            return

        # ── p3: scrape_runs accounting + overlap lock (check BEFORE rag) ─────
        if upper.startswith("INSERT INTO SCRAPE_RUNS"):
            self._result = self._conn._insert_scrape_run(params)
            return

        if upper.startswith("UPDATE SCRAPE_RUNS"):
            self._conn._update_scrape_run(sql, params)
            self._result = []
            return

        if "FROM SCRAPE_RUNS" in upper and upper.startswith("SELECT COUNT(*)"):
            self._result = [(self._conn._count_running_runs(params),)]
            return

        if "FROM SCRAPE_RUNS" in upper and upper.startswith("SELECT"):
            self._result = self._conn._select_scrape_runs(sql, params)
            return

        # ── fill-the-brain: corpus_sources.enabled flag (cli_sources reads it) ─
        if "FROM CORPUS_SOURCES" in upper and upper.startswith("SELECT"):
            self._result = self._conn._select_enabled_sources()
            return

        # ── fill-the-brain: schema_migrations version ledger ─────────────────
        if upper.startswith("INSERT INTO SCHEMA_MIGRATIONS"):
            self._conn._record_migration(params)
            self._result = []
            return

        if "FROM SCHEMA_MIGRATIONS" in upper and upper.startswith("SELECT"):
            self._result = self._conn._select_migrations(sql, params)
            return

        # ── fill-the-brain: THE GRANDFATHER backfill (status-where-status) ───
        # The grandfather migration runs
        #   UPDATE rag_patterns SET status='promoted' WHERE status='staged'
        # possibly wrapped in a DO $$ block inside a whole-file apply. Detect its
        # signature ANYWHERE in the statement (not just at the start) and model the
        # one-time backfill. Matched BEFORE the where-id status UPDATE.
        _norm = re.sub(r"\s+", " ", upper)
        if ("UPDATE RAG_PATTERNS" in _norm
                and "SET STATUS = 'PROMOTED'" in _norm
                and "WHERE STATUS = 'STAGED'" in _norm):
            self._conn._grandfather_promote(sql)
            self._result = []
            return

        # ── p1: status-transition UPDATE (WHERE id=%s) ──────────────────────
        if upper.startswith("UPDATE RAG_PATTERNS") and "SET STATUS" in upper:
            self._conn._update_status(params)
            self._result = []
            return

        # ── p1: GROUP BY status telemetry (check BEFORE COUNT(*) / retriever) ─
        if upper.startswith("SELECT STATUS") and "GROUP BY STATUS" in upper:
            self._result = self._conn._status_breakdown()
            return

        if upper.startswith("SELECT COUNT(*)"):
            self._result = [(self._conn._count_rag(params, sql),)]
            return

        if upper.startswith("SELECT") and "RAG_PATTERNS" in upper:
            self._result = self._conn._select_rag(sql, params)
            return

        # Unknown statement — no-op (keeps the fake permissive).
        self._result = []

    def fetchone(self):
        return self._result[0] if self._result else None

    def fetchall(self):
        return list(self._result)

    def close(self):
        pass


class FakeConn:
    """A fake psycopg2 connection.

    Parameters
    ----------
    raise_on_indices:
        Set of 0-based record indices that should raise FakeDBError inside the
        INSERT, simulating a bad record. The writer is expected to ROLLBACK TO
        SAVEPOINT for just that record and continue.
    promoted_urls:
        Optional set of source_urls that should be stored with status='promoted'
        instead of the default 'staged'. Used by retriever tests.
    seed_rows:
        Optional pre-existing rows (list of dicts) for retriever tests.
    """

    def __init__(self, raise_on_indices=None, promoted_urls=None, seed_rows=None,
                 legacy_no_status=False):
        self._store: dict[str, dict] = {}
        self._pending: list[tuple[str, dict]] = []  # (op, row) since last commit
        self._savepoints: dict[str, int] = {}
        # fill-the-brain: a forward-only migration version ledger (schema_migrations)
        # and a flag marking seed rows as the LEGACY (pre-status-column) corpus so
        # the grandfather migration can be proven to make them visible.
        self._migrations: dict[str, dict] = {}   # version -> {applied_at}
        self._next_migration_seq = 1
        self._legacy_no_status = bool(legacy_no_status)
        self._insert_seq = 0
        self._raise_on = set(raise_on_indices or [])
        self._promoted_urls = set(promoted_urls or [])
        self.committed = False
        self.rolled_back = False
        # p1: integer-id assignment for rag rows + an append-only proof ledger.
        self._next_row_id = 1
        self._proofs: list[dict] = []   # committed proof rows (durable)
        self._proofs_pending: list[dict] = []
        self._next_proof_id = 1
        # p2: recall_vault rows (keyed by filename) + chunks (keyed by
        # (parent_kind, parent_id, ordinal)). Both honor commit/rollback via the
        # same pending buffer so de-dup and read-back are real reads.
        self._recall: dict[str, dict] = {}       # filename -> row (durable)
        self._next_recall_id = 1
        self._chunks: dict[tuple, dict] = {}      # (kind,pid,ord) -> row (durable)
        self._next_chunk_id = 1
        self._recall_pending: list[dict] = []
        self._chunk_pending: list[dict] = []
        # p3: scrape_runs accounting rows (keyed by run_id) + the in-memory
        # overlap-lock set. A run row is written immediately on INSERT (a job
        # row must be visible to a concurrent overlap probe BEFORE it commits),
        # so scrape_runs are durable on insert rather than buffered to commit.
        self._scrape_runs: dict[str, dict] = {}    # run_id -> row (durable)
        self._next_run_id = 1
        # fill-the-brain: which corpus_sources are enabled=TRUE. cli_sources reads
        # `SELECT name FROM corpus_sources WHERE enabled = TRUE`; a freshly-migrated
        # DB has every source DISABLED (empty set) until a human enables one.
        self._sources_enabled: set[str] = set()
        if seed_rows:
            for r in seed_rows:
                row = dict(r)
                if "id" not in row:
                    row["id"] = self._next_row_id
                    self._next_row_id += 1
                # Legacy rows predate the status column: leave status absent so the
                # promoted-only retriever does NOT see them until grandfathered.
                self._store[r["source_url"]] = row

    # -- writer-facing operations ---------------------------------------------
    def _insert_rag(self, params) -> None:
        idx = self._insert_seq
        self._insert_seq += 1
        if idx in self._raise_on:
            raise FakeDBError(f"planted failure on record index {idx}")
        # _INSERT_SQL column order (post-fix):
        # domain, archetype, keywords, source, source_url, license, stars,
        # hints, content, status, sensitivity, content_hash, kind, kw_text
        p = list(params)
        source_url = p[4]
        status = "promoted" if source_url in self._promoted_urls else "staged"
        # If the params carry an explicit status column, honor it.
        if len(p) >= 10 and isinstance(p[9], str) and p[9] in (
            "staged", "candidate", "promoted", "rejected", "deprecated"
        ):
            status = p[9]
        row = {
            "domain": p[0],
            "archetype": p[1],
            "keywords": list(p[2]) if p[2] else [],
            "source": p[3],
            "source_url": source_url,
            "license": p[5] if len(p) > 5 else "",
            "stars": p[6] if len(p) > 6 else 0,
            "hints": p[7] if len(p) > 7 else "{}",
            "content": p[8] if len(p) > 8 else "",
            "status": status,
            # _INSERT_SQL column order: ... status(9), sensitivity(10), ...
            "sensitivity": p[10] if len(p) > 10 and isinstance(p[10], str) else "internal",
        }
        self._pending.append(("upsert", row))

    # -- p1: status transitions, proof ledger, telemetry ----------------------
    def _id_to_url(self, record_id) -> Optional[str]:
        for url, row in self._store.items():
            if row.get("id") == record_id:
                return url
        return None

    def _update_status(self, params) -> None:
        """UPDATE rag_patterns SET status=%s WHERE id=%s — applied to durable store."""
        status, record_id = params[0], params[1]
        url = self._id_to_url(record_id)
        if url is not None:
            self._store[url]["status"] = status

    def _insert_proof(self, params) -> list:
        """INSERT INTO proof_packets (...) RETURNING id. Append-only ledger.

        Column order: packet_sha256, prev_sha256, rag_pattern_id, gev_score,
        gev_verdict, signer, payload.
        """
        pid = self._next_proof_id
        self._next_proof_id += 1
        row = {
            "id": pid,
            "packet_sha256": params[0],
            "prev_sha256": params[1],
            "rag_pattern_id": params[2],
            "gev_score": params[3],
            "gev_verdict": params[4],
            "signer": params[5],
            "payload": params[6],
        }
        self._proofs_pending.append(row)
        return [(pid,)]

    def _count_proofs_for(self, params) -> int:
        """COUNT(*) FROM proof_packets WHERE rag_pattern_id=%s (durable + pending)."""
        rid = params[0] if params else None
        rows = list(self._proofs) + list(self._proofs_pending)
        return sum(1 for r in rows if r.get("rag_pattern_id") == rid)

    def _select_proofs(self, sql: str, params) -> list[tuple]:
        """Chain-head SELECT: packet_sha256 FROM proof_packets ORDER BY id DESC LIMIT 1."""
        rows = list(self._proofs) + list(self._proofs_pending)
        rows = sorted(rows, key=lambda r: r["id"])
        if "ORDER BY ID DESC" in sql.upper() and "LIMIT 1" in sql.upper():
            if not rows:
                return []
            return [(rows[-1]["packet_sha256"],)]
        # Generic projection of packet_sha256 (head queries are the only consumer).
        return [(r["packet_sha256"],) for r in rows]

    def _select_enabled_sources(self) -> list[tuple]:
        """SELECT name FROM corpus_sources WHERE enabled = TRUE — the enabled set."""
        return [(name,) for name in sorted(self._sources_enabled)]

    def _status_breakdown(self) -> list[tuple]:
        """SELECT status, COUNT(*) ... GROUP BY status over the durable store."""
        counts: dict[str, int] = {}
        for row in self._store.values():
            st = row.get("status", "staged")
            counts[st] = counts.get(st, 0) + 1
        return [(st, n) for st, n in sorted(counts.items())]

    # -- fill-the-brain: migration ledger + grandfather backfill --------------
    def _record_migration(self, params) -> None:
        """INSERT INTO schema_migrations (version, applied_at) — idempotent.

        Re-recording an already-applied version is a no-op (the runner only
        records a version it just applied; the ON CONFLICT DO NOTHING is honored).
        """
        version = params[0]
        if version in self._migrations:
            return
        self._migrations[version] = {
            "version": version,
            "applied_at": params[1] if len(params) > 1 else None,
            "seq": self._next_migration_seq,
        }
        self._next_migration_seq += 1

    def _select_migrations(self, sql: str, params) -> list[tuple]:
        """SELECT version FROM schema_migrations [ORDER BY ...] — the applied set."""
        rows = sorted(self._migrations.values(), key=lambda r: r["seq"])
        return [(r["version"],) for r in rows]

    def _grandfather_promote(self, sql: str) -> None:
        """Model `UPDATE rag_patterns SET status='promoted' WHERE status='staged'`.

        Faithful to the real Postgres sequence: migration 0002's
        `ADD COLUMN status ... DEFAULT 'staged'` first backfills any LEGACY row
        (no status column yet) to 'staged'; THEN the grandfather promotes every
        currently-staged row to 'promoted'. New rows inserted AFTER this point
        carry their own explicit status and are unaffected.
        """
        for row in self._store.values():
            if "status" not in row:
                # 0002 ADD COLUMN ... DEFAULT 'staged' backfill for legacy rows.
                row["status"] = "staged"
            if row.get("status") == "staged":
                row["status"] = "promoted"

    # -- p2: recall_vault upsert + chunks store -------------------------------
    def _upsert_recall(self, params) -> list:
        """INSERT INTO recall_vault (...) ON CONFLICT (filename) DO UPDATE
        ... RETURNING id, content_hash.

        Param order (p2 ingest): filename, title, tags, content, content_hash,
        sensitivity, <tsv-input>. Returns [(id, prior_content_hash)] so ingest can
        decide skip-unchanged. A new row gets a fresh id; an existing filename keeps
        its id and we report the PRIOR content_hash (pre-update) for the dedup test.
        """
        p = list(params)
        filename = p[0]
        new_hash = p[4] if len(p) > 4 else ""
        sensitivity = p[5] if len(p) > 5 else "internal"
        existing = self._recall.get(filename)
        if existing is not None:
            prior_hash = existing.get("content_hash", "")
            rid = existing["id"]
        else:
            prior_hash = None
            rid = self._next_recall_id
            self._next_recall_id += 1
        row = {
            "id": rid,
            "filename": filename,
            "title": p[1] if len(p) > 1 else "",
            "tags": list(p[2]) if len(p) > 2 and p[2] else [],
            "content": p[3] if len(p) > 3 else "",
            "content_hash": new_hash,
            "sensitivity": sensitivity,
        }
        self._recall_pending.append(row)
        return [(rid, prior_hash)]

    def _update_recall(self, sql: str, params) -> None:
        """UPDATE recall_vault SET chunked_at=now() WHERE id=%s (durable)."""
        if not params:
            return
        rid = params[-1]
        for row in self._recall.values():
            if row.get("id") == rid:
                row["chunked_at"] = "now"

    def _count_recall(self) -> int:
        return len(self._recall)

    def _select_recall(self, sql: str, params) -> list[tuple]:
        """SELECT id, content_hash FROM recall_vault WHERE filename=%s — dedup probe.

        Returns the durable row (post-commit) so a re-ingest in a *fresh*
        connection sees the prior hash.
        """
        upper = sql.upper()
        if "WHERE FILENAME" in upper and params:
            row = self._recall.get(params[0])
            if row is None:
                return []
            return [(row["id"], row.get("content_hash", ""))]
        # Bare SELECT * FROM recall_vault (retrieval) — project id, content, etc.
        return [
            (r["id"], r.get("filename"), r.get("title"), r.get("content"),
             r.get("sensitivity", "internal"))
            for r in self._recall.values()
        ]

    def _insert_chunk(self, params) -> list:
        """INSERT INTO chunks (...) ON CONFLICT (...) DO UPDATE ... RETURNING id.

        Param order: parent_kind, parent_id, ordinal, content, content_hash,
        sensitivity. De-dup is by (parent_kind, parent_id, ordinal): re-inserting
        the same key with the same content_hash is a no-op upsert (idempotent);
        a changed content_hash updates in place. Returns [(id,)].
        """
        p = list(params)
        key = (p[0], p[1], p[2])
        existing = self._chunks.get(key)
        if existing is not None:
            cid = existing["id"]
        else:
            cid = self._next_chunk_id
            self._next_chunk_id += 1
        row = {
            "id": cid,
            "parent_kind": p[0],
            "parent_id": p[1],
            "ordinal": p[2],
            "content": p[3] if len(p) > 3 else "",
            "content_hash": p[4] if len(p) > 4 else "",
            "sensitivity": p[5] if len(p) > 5 else "internal",
        }
        self._chunk_pending.append(row)
        return [(cid,)]

    def _count_chunks(self, params, sql: str) -> int:
        upper = sql.upper()
        rows = list(self._chunks.values())
        if "WHERE PARENT_ID" in upper and params:
            pid = params[-1]
            return sum(1 for r in rows if r.get("parent_id") == pid)
        if "WHERE PARENT_KIND" in upper and params:
            return sum(1 for r in rows if r.get("parent_kind") == params[0])
        return len(rows)

    def _select_chunks(self, sql: str, params) -> list[tuple]:
        """SELECT content, ordinal, sensitivity FROM chunks [WHERE parent_id=%s]
        ORDER BY ordinal — the retrieval read path.
        """
        upper = sql.upper()
        rows = list(self._chunks.values())
        if "WHERE PARENT_ID" in upper and params:
            pid = params[-1]
            rows = [r for r in rows if r.get("parent_id") == pid]
        rows = sorted(rows, key=lambda r: (r.get("parent_id", 0), r.get("ordinal", 0)))
        return [
            (r.get("content"), r.get("ordinal"), r.get("sensitivity", "internal"),
             r.get("parent_id"))
            for r in rows
        ]

    # -- p3: scrape_runs accounting + overlap lock ----------------------------
    def _insert_scrape_run(self, params) -> list:
        """INSERT INTO scrape_runs (...) RETURNING run_id.

        Param order (job_runner): run_id, source, started_at, status,
        kill_switched, cost_spent. A run row is durable on insert so a concurrent
        overlap probe (COUNT(*) WHERE source=%s AND status='running') can see it.
        """
        p = list(params)
        run_id = p[0]
        row = {
            "run_id": run_id,
            "source": p[1] if len(p) > 1 else "",
            "started_at": p[2] if len(p) > 2 else None,
            "finished_at": None,
            "items_seen": 0,
            "items_staged": 0,
            "items_promoted": 0,
            "status": p[3] if len(p) > 3 else "running",
            "kill_switched": bool(p[4]) if len(p) > 4 else False,
            "cost_spent": float(p[5]) if len(p) > 5 and p[5] is not None else 0.0,
            "error": None,
        }
        self._scrape_runs[run_id] = row
        return [(run_id,)]

    def _update_scrape_run(self, sql: str, params) -> None:
        """UPDATE scrape_runs SET <cols...> WHERE run_id=%s — applied to the
        durable run row. The job_runner finalizes counts/status/cost here.

        The SET column list is parsed from the SQL so any subset can be updated;
        the trailing param is always the run_id (WHERE run_id=%s).
        """
        if not params:
            return
        run_id = params[-1]
        row = self._scrape_runs.get(run_id)
        if row is None:
            return
        # Parse "SET a=%s, b=%s, ... WHERE run_id=%s" into ordered column names.
        m = re.search(r"SET\s+(.*?)\s+WHERE", sql, re.IGNORECASE | re.DOTALL)
        if not m:
            return
        assignments = [a.strip() for a in m.group(1).split(",")]
        cols = [a.split("=", 1)[0].strip() for a in assignments]
        values = list(params[:-1])
        for col, val in zip(cols, values):
            if col == "kill_switched":
                row[col] = bool(val)
            elif col in ("cost_spent",):
                row[col] = float(val) if val is not None else 0.0
            elif col in ("items_seen", "items_staged", "items_promoted"):
                row[col] = int(val) if val is not None else 0
            else:
                row[col] = val

    def _count_running_runs(self, params) -> int:
        """COUNT(*) FROM scrape_runs WHERE source=%s AND status='running'."""
        source = params[0] if params else None
        return sum(
            1 for r in self._scrape_runs.values()
            if r.get("source") == source and r.get("status") == "running"
        )

    def _select_scrape_runs(self, sql: str, params) -> list[tuple]:
        """SELECT items_seen, items_staged, items_promoted ... WHERE run_id=%s.

        The runner reads back the run row to verify durable counts; we project
        the accounting columns the runner asks for.
        """
        if not params:
            return []
        run_id = params[-1]
        row = self._scrape_runs.get(run_id)
        if row is None:
            return []
        return [(
            row["items_seen"], row["items_staged"], row["items_promoted"],
            row["status"], row["cost_spent"],
        )]

    def _count_rag(self, params, sql: str) -> int:
        source = None
        if params and "SOURCE=" in sql.upper().replace(" ", ""):
            source = params[0]
        # xmax=0 insert/update split: the writer may run two counts — total and
        # by-source. We answer from the committed store (read-back truth).
        rows = self._store.values()
        if source is not None:
            return sum(1 for r in rows if r.get("source") == source)
        return len(rows)

    def _select_rag(self, sql: str, params) -> list[tuple]:
        upper = sql.upper()
        promoted_only = "STATUS" in upper and "'PROMOTED'" in upper
        rows = []
        for r in self._store.values():
            if promoted_only and r.get("status") != "promoted":
                continue
            # retriever SELECT shape: domain, archetype, keywords, hints, rank
            rows.append((
                r.get("domain"),
                r.get("archetype"),
                r.get("keywords", []),
                r.get("hints", {}),
                0.0,
            ))
        return rows

    # -- connection protocol ---------------------------------------------------
    def cursor(self):
        return FakeCursor(self)

    def commit(self):
        # Merge pending upserts into the shared store keyed by source_url. Assign
        # a stable integer id on first insert; preserve it on update (p1).
        for _op, row in self._pending:
            existing = self._store.get(row["source_url"])
            if existing is not None and "id" in existing:
                row["id"] = existing["id"]
            elif "id" not in row:
                row["id"] = self._next_row_id
                self._next_row_id += 1
            self._store[row["source_url"]] = row
        self._pending.clear()
        # Land pending proof rows into the durable append-only ledger (p1).
        self._proofs.extend(self._proofs_pending)
        self._proofs_pending.clear()
        # p2: land recall_vault + chunk upserts (keyed, idempotent).
        for row in self._recall_pending:
            self._recall[row["filename"]] = row
        self._recall_pending.clear()
        for row in self._chunk_pending:
            key = (row["parent_kind"], row["parent_id"], row["ordinal"])
            self._chunks[key] = row
        self._chunk_pending.clear()
        self._savepoints.clear()
        self.committed = True

    def rollback(self):
        self._pending.clear()
        self._proofs_pending.clear()
        self._recall_pending.clear()
        self._chunk_pending.clear()
        self._savepoints.clear()
        self.rolled_back = True

    def close(self):
        pass

    # -- p1: public accessors for hermetic test assertions --------------------
    def rag_pattern_id(self, source_url: str):
        """The integer id of a seeded/committed rag row (None if absent)."""
        row = self._store.get(source_url)
        return row.get("id") if row else None

    def pattern_status(self, record_id) -> Optional[str]:
        url = self._id_to_url(record_id)
        return self._store[url]["status"] if url else None

    def proof_rows(self) -> list[dict]:
        """Committed proof rows (durable ledger), oldest first."""
        return sorted((dict(r) for r in self._proofs), key=lambda r: r["id"])

    def count_proofs(self) -> int:
        return len(self._proofs)

    # -- p2: recall_vault + chunks accessors ----------------------------------
    def recall_rows(self) -> list[dict]:
        """Committed recall_vault rows (durable), ordered by id."""
        return sorted((dict(r) for r in self._recall.values()), key=lambda r: r["id"])

    def count_recall_rows(self) -> int:
        return len(self._recall)

    def chunk_rows(self) -> list[dict]:
        """Committed chunk rows (durable), ordered by (parent_id, ordinal)."""
        return sorted(
            (dict(r) for r in self._chunks.values()),
            key=lambda r: (r.get("parent_id", 0), r.get("ordinal", 0)),
        )

    def count_chunk_rows(self) -> int:
        return len(self._chunks)

    def recall_id(self, filename: str):
        row = self._recall.get(filename)
        return row.get("id") if row else None

    # -- p3: scrape_runs + status accessors for hermetic test assertions ------
    def scrape_run(self, run_id) -> Optional[dict]:
        """The durable scrape_runs row for run_id (a copy), or None."""
        row = self._scrape_runs.get(run_id)
        return dict(row) if row else None

    def scrape_runs(self) -> list[dict]:
        """All durable scrape_runs rows (copies), in insertion order by run_id."""
        return [dict(r) for r in self._scrape_runs.values()]

    def count_status(self, status: str) -> int:
        """Number of committed rag_patterns rows currently in the given status."""
        return sum(1 for r in self._store.values() if r.get("status") == status)


def _token_after(sql: str, keyword: str) -> str:
    """Return the identifier following a keyword, e.g. SAVEPOINT rec_3 -> rec_3."""
    m = re.search(re.escape(keyword) + r"\s+(\w+)", sql, re.IGNORECASE)
    return m.group(1) if m else ""
