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

        # ── p1: status-transition UPDATE ────────────────────────────────────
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

    def __init__(self, raise_on_indices=None, promoted_urls=None, seed_rows=None):
        self._store: dict[str, dict] = {}
        self._pending: list[tuple[str, dict]] = []  # (op, row) since last commit
        self._savepoints: dict[str, int] = {}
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
        if seed_rows:
            for r in seed_rows:
                row = dict(r)
                if "id" not in row:
                    row["id"] = self._next_row_id
                    self._next_row_id += 1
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

    def _status_breakdown(self) -> list[tuple]:
        """SELECT status, COUNT(*) ... GROUP BY status over the durable store."""
        counts: dict[str, int] = {}
        for row in self._store.values():
            st = row.get("status", "staged")
            counts[st] = counts.get(st, 0) + 1
        return [(st, n) for st, n in sorted(counts.items())]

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
        self._savepoints.clear()
        self.committed = True

    def rollback(self):
        self._pending.clear()
        self._proofs_pending.clear()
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


def _token_after(sql: str, keyword: str) -> str:
    """Return the identifier following a keyword, e.g. SAVEPOINT rec_3 -> rec_3."""
    m = re.search(re.escape(keyword) + r"\s+(\w+)", sql, re.IGNORECASE)
    return m.group(1) if m else ""
