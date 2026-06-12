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

It is deliberately small and not a general SQL engine — it understands only the
specific statements this pipeline issues.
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
        if seed_rows:
            for r in seed_rows:
                self._store[r["source_url"]] = dict(r)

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
        # Merge pending upserts into the shared store keyed by source_url.
        for _op, row in self._pending:
            self._store[row["source_url"]] = row
        self._pending.clear()
        self._savepoints.clear()
        self.committed = True

    def rollback(self):
        self._pending.clear()
        self._savepoints.clear()
        self.rolled_back = True

    def close(self):
        pass


def _token_after(sql: str, keyword: str) -> str:
    """Return the identifier following a keyword, e.g. SAVEPOINT rec_3 -> rec_3."""
    m = re.search(re.escape(keyword) + r"\s+(\w+)", sql, re.IGNORECASE)
    return m.group(1) if m else ""
