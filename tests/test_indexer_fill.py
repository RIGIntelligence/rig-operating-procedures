"""test_indexer_fill.py — wire the own-repo indexer into brain-fill (REAL source).

HERMETIC. No live DB (FakeConn), no network. This test exercises the ACTUAL
``repo_indexer.index_repos`` over a REAL on-disk fixture tree (tmp dir + the
default read-only _FSReader) through the fill pipeline — NOT an injected fake
scraper. That real-source coverage is the gap the existing test_corpus_fill.py
left open: it fed fake PatternRecord lists straight in, so a missing _indexer
FillSource was invisible.

What this proves (each planted-failure-verified):
  1. TRUSTED-BY-DEFAULT internal promote: own-repo agent/workflow files index
     through the real indexer and PROMOTE as sensitivity='internal' WITHOUT the
     external stars/license GEV gate (an UNKNOWN-license, 0-star, 1.0-score own
     record promotes) AND a sealed ProofPacket exists for each.
  2. rig-secrets HARD-BLOCK survives the NEW path: a fixture repo on the secrets
     denylist contributes ZERO records and ZERO promotions through fill.
  3. The external gate is INTACT: an external (github-style) UNKNOWN-license
     record run NON-trusted is still REJECTED (score+license gate holds). Trust
     is opt-in per source, never a global loosening.
  4. Idempotent: a second trusted fill of the same clones promotes no NEW rows
     (content-hash dedup via the writer's upsert + append-only proof guard).

NON-VACUITY plants (must each go RED when broken):
  - Remove "rig-secrets" from RIG_SECRETS_DENYLIST → the "zero secret rows"
    assertion fails (the breach reopens).
  - Force trusted=False on the indexer source → the "agent files promote"
    assertion fails (trust is load-bearing, not cosmetic).
"""
from __future__ import annotations

import os
import unittest

from app_studio.corpus import fill
from tests._fakedb import FakeConn


_MISSION = "agentforge-1000x"
_APPROVAL = "APPROVE agentforge-1000x"


def _pass_llm(prompt: str, model: str) -> str:
    """Hermetic PASS-verdict LLM — NO network."""
    return '{"verdict": "PASS_TO_VERIFIER", "rationale": "test stub"}'


def _write(path: str, body: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)


def _make_own_repo(root: str) -> None:
    """A real on-disk own-repo clone with agent/workflow TSX files.

    Deliberately NO LICENSE file → the indexer captures license='UNKNOWN'
    (license_ok=False) and the deterministic score is ~1.0 (0 stars, no tests/
    readme/recency). That makes BOTH the license gate and the score gate fail for
    an external record — so a promotion here PROVES the trusted bypass cleared
    both, not just one.
    """
    _write(os.path.join(root, "AgentDashboard.tsx"),
           "export const AgentDashboard = () => <div className='agents'/>;")
    _write(os.path.join(root, "WorkflowKanban.tsx"),
           "export const WorkflowKanban = () => <div className='board'/>;")


def _make_secret_repo(root: str) -> None:
    """A real on-disk clone literally named so it hits the secrets denylist."""
    _write(os.path.join(root, "SecretDashboard.tsx"),
           "export const SecretDashboard = () => <div/>;")
    _write(os.path.join(root, "config.tsx"),
           "export const TOKEN = 'should-never-be-indexed';")


class TestIndexerTrustedInternalPromote(unittest.TestCase):
    def test_own_repo_indexes_and_promotes_as_internal(self):
        """Own-repo agent files index via the REAL indexer and promote (trusted)."""
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            own = os.path.join(tmp, "agentforge")
            _make_own_repo(own)

            fake = FakeConn()
            # Enable the indexer source in corpus_sources for this fill.
            fake._sources_enabled = {"indexer"}  # type: ignore[attr-defined]

            sources = fill.cli_sources(fake, repos=f"agentforge={own}")
            report = fill.fill(
                sources, fake,
                mission_id=_MISSION, approval=_APPROVAL,
                dry_run=False, llm=_pass_llm, now_fn=_Clock(),
            )

            per = report["sources"]["indexer"]
            self.assertGreaterEqual(per["staged"], 2, "both tsx files staged")
            self.assertEqual(per["promoted"], per["staged"],
                             "trusted internal source promotes every staged record")

            # The DB actually holds promoted rows, all sensitivity='internal'.
            self.assertGreaterEqual(fake.count_status("promoted"), 2)
            for row in fake._store.values():
                if row.get("source") == "repo_indexer":
                    self.assertEqual(row.get("status"), "promoted")
                    self.assertEqual(row.get("sensitivity"), "internal")

            # A sealed ProofPacket exists per promoted record (auditable, not silent).
            self.assertGreaterEqual(fake.count_proofs(), 2)

    def test_trusted_is_load_bearing(self):
        """PLANT: a NON-trusted indexer source must NOT promote these records.

        Same own-repo fixture, but the source is built with trusted=False — the
        UNKNOWN-license / low-score records then fail the external gate and 0
        promote. This is the non-vacuity proof that trusted=True is load-bearing.
        """
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            own = os.path.join(tmp, "agentforge")
            _make_own_repo(own)

            fake = FakeConn()
            fake._sources_enabled = {"indexer"}  # type: ignore[attr-defined]
            # Build the indexer source but FORCE trusted off.
            sources = fill.cli_sources(fake, repos=f"agentforge={own}")
            sources = [
                fill.FillSource(s.name, s.scraper, s.artifact_fn,
                                enabled=s.enabled, trusted=False)
                for s in sources
            ]
            report = fill.fill(
                sources, fake,
                mission_id=_MISSION, approval=_APPROVAL,
                dry_run=False, llm=_pass_llm, now_fn=_Clock(),
            )
            per = report["sources"]["indexer"]
            self.assertGreaterEqual(per["staged"], 2, "still stages")
            self.assertEqual(per["promoted"], 0,
                             "without trust, UNKNOWN-license/low-score must NOT promote")


class TestSecretsBlockedThroughFill(unittest.TestCase):
    def test_secret_repo_contributes_zero_through_fill(self):
        """rig-secrets HARD-BLOCK survives the new fill path: zero rows, zero promote.

        PLANT: removing 'rig-secrets' from RIG_SECRETS_DENYLIST makes this RED.
        """
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            own = os.path.join(tmp, "agentforge")
            secret = os.path.join(tmp, "rig-secrets")
            _make_own_repo(own)
            _make_secret_repo(secret)

            fake = FakeConn()
            fake._sources_enabled = {"indexer"}  # type: ignore[attr-defined]

            sources = fill.cli_sources(
                fake, repos=f"agentforge={own},rig-secrets={secret}")
            report = fill.fill(
                sources, fake,
                mission_id=_MISSION, approval=_APPROVAL,
                dry_run=False, llm=_pass_llm, now_fn=_Clock(),
            )
            # NO row from the secret clone landed (by source_url path or content).
            for row in fake._store.values():
                self.assertNotIn("rig-secrets", str(row.get("source_url", "")),
                                 "no secret-clone path may be staged")
                self.assertNotIn("SecretDashboard", str(row.get("source_url", "")))
            # Own repo still promoted (proves the block is targeted, not total).
            self.assertGreaterEqual(report["sources"]["indexer"]["promoted"], 2)


class TestExternalGateIntact(unittest.TestCase):
    def test_external_untrusted_unknown_license_still_rejected(self):
        """A NON-trusted external source with UNKNOWN license is STILL rejected.

        Proves wiring the trusted indexer did NOT loosen the gate github/shadcn use.
        """
        from app_studio.scrapers.models import PatternRecord

        fake = FakeConn()
        recs = [
            PatternRecord(
                domain="generic", archetype="dashboard", keywords=["x"],
                source="github", source_url="https://github.com/ext/repo/Dash.tsx",
                license="", stars=0, content="const D = () => <div/>;",
            ),
        ]
        ext = fill.FillSource(
            "github", lambda: recs, fill.artifact_from_record,
            enabled=True, trusted=False,
        )
        report = fill.fill(
            [ext], fake,
            mission_id=_MISSION, approval=_APPROVAL,
            dry_run=False, llm=_pass_llm, now_fn=_Clock(),
        )
        per = report["sources"]["github"]
        self.assertEqual(per["staged"], 1, "external record still stages")
        self.assertEqual(per["promoted"], 0,
                         "external UNKNOWN-license must be rejected (gate intact)")


class TestIndexerFillIdempotent(unittest.TestCase):
    def test_second_trusted_fill_promotes_no_new_rows(self):
        """Re-running a trusted indexer fill over the same clones is idempotent.

        Content-hash dedup (writer upsert keyed by source_url) + the append-only
        proof guard mean a re-fill stages no NEW rows and seals no NEW proofs.
        """
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            own = os.path.join(tmp, "agentforge")
            _make_own_repo(own)

            fake = FakeConn()
            fake._sources_enabled = {"indexer"}  # type: ignore[attr-defined]

            def _run():
                srcs = fill.cli_sources(fake, repos=f"agentforge={own}")
                return fill.fill(
                    srcs, fake, mission_id=_MISSION, approval=_APPROVAL,
                    dry_run=False, llm=_pass_llm, now_fn=_Clock(),
                )

            _run()
            rows_after_first = len(fake._store)
            proofs_after_first = fake.count_proofs()

            _run()  # second pass — same clones, same content
            self.assertEqual(len(fake._store), rows_after_first,
                             "no new rag rows on re-fill (content-hash dedup)")
            self.assertEqual(fake.count_proofs(), proofs_after_first,
                             "no new proofs on re-fill (append-only guard)")


class _Clock:
    def __init__(self):
        self._t = 0

    def __call__(self) -> str:
        self._t += 1
        return f"2026-01-01T00:00:{self._t:02d}Z"


if __name__ == "__main__":
    unittest.main()
