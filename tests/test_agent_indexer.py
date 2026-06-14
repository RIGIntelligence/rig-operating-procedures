"""test_agent_indexer.py — the REAL agent/workflow/persona indexer (REAL source).

HERMETIC. No live DB (FakeConn), no network. This test exercises the ACTUAL
``agent_indexer.index_agent_roots`` over a REAL on-disk fixture tree (tmp dir +
the default read-only _FSReader) through the fill pipeline — NOT an injected fake
scraper.

The agent indexer captures Mike's AGENT FLEET definitions — agent .md cards with
frontmatter, agent/squad .py classes, and workflow .yaml/.json files — NOT the
.tsx UI components (those belong to the SEPARATE repo_indexer source). It is the
brain-fill source that lets the corpus know what agents/workflows Mike has built.

What this proves (each planted-failure-verified):
  1. SHAPE CAPTURE + KIND: a .md agent card (frontmatter name/role/tools), a .py
     agent/squad class, and a .yaml workflow are each captured with the correct
     deterministic kind ('agent' / 'workflow'), staged, and — through the trusted
     internal fill — promoted as sensitivity='internal' with a sealed ProofPacket.
  2. UI IS NOT CAPTURED: a .tsx UI component in the SAME tree is NOT captured by
     this indexer (agents-only; the .tsx surface is repo_indexer's, not ours).
  3. NOISE IS NOT CAPTURED: a README.md and a package.json (config) produce ZERO
     records — bare docs/config are not agent definitions.
  4. SECRETS HARD-BLOCK: an agent root named on the secrets denylist
     ('credentials-box', blocked ONLY by the single 'credentials' token — verified
     to have NO generic substring backstop: every other denylist token, including
     the bare 'secrets'/'vault' generics, fails to match this basename, so the plant
     is genuinely load-bearing) contributes ZERO records and ZERO promotions through
     fill.
  5. IDEMPOTENT: a second trusted fill of the same roots promotes no NEW rows and
     seals no NEW proofs (content-hash dedup via the writer upsert + append-only).
  6. DRY-RUN HONESTY (the predictor lock): a trusted dry-run reports
     would_promote == would_stage (NOT 0). PLANT: forcing trusted=False drops
     would_promote to 0 — proving the trusted-aware predictor is load-bearing.

NON-VACUITY plants (must each go RED when broken):
  - Drop the .md frontmatter detection → test (1) under-captures and fails.
  - Capture .tsx in the agent indexer → test (2) fails (UI leaks in).
  - Remove the single 'credentials' token from RIG_SECRETS_DENYLIST → test (4) fails
    (the 'credentials-box' root then indexes — breach reopens; this basename is caught
    by 'credentials' ALONE, with no generic 'secrets'/'vault' backstop, so dropping
    that one token is sufficient to red the gate).
  - Force trusted=False on the agents source → tests (1) and (6) fail (trust is
    load-bearing, not cosmetic).
  - Revert fill._would_promote to ignore `trusted` → test (6) fails (honesty bug
    returns: a trusted source's preview lies and reports would_promote=0).
"""
from __future__ import annotations

import os
import tempfile
import unittest

from app_studio.corpus import fill
from app_studio.scrapers import agent_indexer
from tests._fakedb import FakeConn


_MISSION = "agentforge-1000x"
_APPROVAL = "APPROVE agentforge-1000x"


def _pass_llm(prompt: str, model: str) -> str:
    """Hermetic PASS-verdict LLM — NO network (unused for trusted, present for parity)."""
    return '{"verdict": "PASS_TO_VERIFIER", "rationale": "test stub"}'


def _write(path: str, body: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(body)


# ── real on-disk agent-fleet fixtures (one of each captured shape + noise) ────

_AGENT_MD = """\
---
name: atlas-engineering
description: Full-stack engineering specialist for system architecture and APIs.
department: engineering
role: head
model: claude-sonnet-4-6
tools:
  - Read
  - Write
  - Bash
---

You are Atlas, the principal architect. Think in years, not sprints.
"""

_AGENT_MD_LIGHT = """\
---
name: architect
description: Software architecture specialist. Use PROACTIVELY for system design.
tools: ["Read", "Grep", "Glob"]
model: opus
---

## Prompt Defense Baseline
Reason about systems before writing code.
"""

_SQUAD_PY = '''\
"""coding squad — TDD workflow."""
from ..base import Squad, Worker


class CodingSquad(Squad):
    """Spec -> implement -> review -> test."""
    name = "coding"

    def run(self, mission):
        return "ok"
'''

_WORKFLOW_YAML = """\
name: apollo-reply-monitor
version: "1.0.0"
description: Polls Apollo for replies and inserts a deal record.
trigger:
  type: schedule
steps:
  - id: poll
    action: http.get
  - id: insert
    action: db.insert
"""

_REGISTRY_YAML = """\
agents:
  atlas:
    name: atlas-engineering
    role: head
    instruction_file: agents/atlas-engineering.md
  compass:
    name: compass-product
    role: head
"""

# Noise — must NOT be captured.
_README_MD = """\
# My Repo

This is a readme. It has no agent frontmatter. Do not index me.
"""

_PACKAGE_JSON = '{"name": "my-app", "version": "1.0.0", "dependencies": {}}'

# UI — belongs to repo_indexer, NOT this agents-only indexer.
_UI_TSX = "export const AgentDashboard = () => <div className='agents'/>;"


def _make_agent_fleet(root: str) -> None:
    """A real on-disk 'agent fleet' tree with one of every captured shape + noise.

    Deliberately NO LICENSE file → captured license='UNKNOWN' (license_ok=False)
    and the deterministic score is low — so an EXTERNAL record here would fail both
    the license and score gates. A promotion therefore PROVES the trusted bypass
    cleared both, exactly like the repo_indexer trusted path.
    """
    # captured: agent cards (.md w/ frontmatter)
    _write(os.path.join(root, "agents", "atlas-engineering.md"), _AGENT_MD)
    _write(os.path.join(root, "agents", "architect.md"), _AGENT_MD_LIGHT)
    # captured: squad class (.py)
    _write(os.path.join(root, "rig-squads", "coding", "__init__.py"), _SQUAD_PY)
    # captured: workflow (.yaml)
    _write(os.path.join(root, "workflows", "apollo-reply-monitor.yaml"), _WORKFLOW_YAML)
    # captured: agent registry (.yaml with top-level agents:)
    _write(os.path.join(root, "registries", "agent_registry.yaml"), _REGISTRY_YAML)
    # NOISE — must NOT be captured
    _write(os.path.join(root, "README.md"), _README_MD)
    _write(os.path.join(root, "package.json"), _PACKAGE_JSON)
    # UI — must NOT be captured by the agents-only indexer
    _write(os.path.join(root, "src", "AgentDashboard.tsx"), _UI_TSX)


def _make_secret_fleet(root: str) -> None:
    """A real on-disk agent tree whose ROOT name hits the secrets denylist.

    Use a 'credentials-box' basename: it is blocked ONLY by the single 'credentials'
    denylist token. Crucially, NO generic token backstops it — the bare 'secrets'
    and 'vault' generics do NOT appear as substrings of 'credentials-box', and
    neither does any rig-* token. So the non-vacuity plant — remove the one
    'credentials' token → this root indexes — is minimal AND genuinely load-bearing
    (an earlier 'RIG-Vault' basename was vacuous: the bare 'vault' token backstopped
    it, so removing 'rig-vault' alone left the test green).
    """
    _write(os.path.join(root, "agents", "leaky.md"), _AGENT_MD)


class _Clock:
    def __init__(self):
        self._t = 0

    def __call__(self) -> str:
        self._t += 1
        return f"2026-01-01T00:00:{self._t:02d}Z"


# ── 1. unit-level detection over the REAL indexer (no DB) ─────────────────────

class TestAgentIndexerDetection(unittest.TestCase):
    def test_captures_agent_workflow_shapes_not_noise_or_ui(self):
        """The REAL indexer captures agent/workflow defs and rejects noise + UI."""
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "fleet")
            _make_agent_fleet(root)

            recs = agent_indexer.index_agent_roots([("fleet", root)])
            by_url = {r.source_url: r for r in recs}

            # the agent cards, squad, workflow, and registry are captured
            captured_files = [os.path.basename(u.replace("file://", ""))
                              for u in by_url]
            self.assertIn("atlas-engineering.md", captured_files)
            self.assertIn("architect.md", captured_files)
            self.assertIn("__init__.py", captured_files)
            self.assertIn("apollo-reply-monitor.yaml", captured_files)
            self.assertIn("agent_registry.yaml", captured_files)

            # NOISE + UI are NOT captured
            self.assertNotIn("README.md", captured_files,
                             "a bare README is not an agent definition")
            self.assertNotIn("package.json", captured_files,
                             "a config file is not an agent definition")
            self.assertNotIn("AgentDashboard.tsx", captured_files,
                             "UI .tsx belongs to repo_indexer, not the agent indexer")

            # deterministic kind inference (kind carried in archetype so it flows to
            # the writer's kind column + the GEV artifact without a schema change)
            def _kind(name: str) -> str:
                for u, r in by_url.items():
                    if os.path.basename(u) == name:
                        return r.archetype
                return ""
            self.assertEqual(_kind("atlas-engineering.md"), "agent")
            self.assertEqual(_kind("architect.md"), "agent")
            self.assertEqual(_kind("__init__.py"), "agent")
            self.assertEqual(_kind("apollo-reply-monitor.yaml"), "workflow")
            self.assertEqual(_kind("agent_registry.yaml"), "agent")

            # every record carries the source tag + a file:// url + content
            for r in recs:
                self.assertEqual(r.source, "agent_indexer")
                self.assertTrue(r.source_url.startswith("file://"))
                self.assertTrue(r.content, "definition text is captured")

    def test_volume_cap_is_honored(self):
        """A max_files cap bounds the records emitted per run (sane default exists)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "fleet")
            _make_agent_fleet(root)
            recs = agent_indexer.index_agent_roots([("fleet", root)], max_files=2)
            self.assertLessEqual(len(recs), 2, "max_files caps the emitted records")

    def test_secret_root_yields_zero_records(self):
        """A denylisted agent root contributes ZERO records (HARD-BLOCK at the gate).

        PLANT: removing the single 'credentials' token from RIG_SECRETS_DENYLIST
        makes this RED ('credentials-box' then indexes — no generic 'secrets'/'vault'
        token backstops this basename, so the one-token removal is sufficient).
        """
        with tempfile.TemporaryDirectory() as tmp:
            secret = os.path.join(tmp, "credentials-box")
            _make_secret_fleet(secret)
            recs = agent_indexer.index_agent_roots([("credentials-box", secret)])
            self.assertEqual(recs, [], "a secret-named root indexes nothing")


# ── 2. through the FULL fill pipeline (stage -> score -> trusted promote) ─────

class TestAgentIndexerTrustedPromote(unittest.TestCase):
    def test_agent_files_promote_as_internal(self):
        """Agent fleet files index through the REAL indexer and PROMOTE (trusted)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "fleet")
            _make_agent_fleet(root)

            fake = FakeConn()
            fake._sources_enabled = {"agents"}  # type: ignore[attr-defined]

            sources = fill.cli_sources(fake, agent_roots=f"fleet={root}")
            report = fill.fill(
                sources, fake,
                mission_id=_MISSION, approval=_APPROVAL,
                dry_run=False, llm=_pass_llm, now_fn=_Clock(),
            )

            per = report["sources"]["agents"]
            self.assertGreaterEqual(per["staged"], 5, "all five agent/workflow defs staged")
            self.assertEqual(per["promoted"], per["staged"],
                             "trusted internal source promotes every staged record")

            # The DB holds promoted rows, all sensitivity='internal', source tagged.
            self.assertGreaterEqual(fake.count_status("promoted"), 5)
            agent_rows = [r for r in fake._store.values()
                          if r.get("source") == "agent_indexer"]
            self.assertGreaterEqual(len(agent_rows), 5)
            for row in agent_rows:
                self.assertEqual(row.get("status"), "promoted")
                self.assertEqual(row.get("sensitivity"), "internal")
                self.assertIn(row.get("archetype"), ("agent", "workflow", "persona"))
            # NO .tsx UI row leaked through the agents source.
            for row in agent_rows:
                self.assertFalse(str(row.get("source_url", "")).endswith(".tsx"),
                                 "agents source must not carry UI .tsx rows")

            # A sealed ProofPacket exists per promoted record (auditable, not silent).
            self.assertGreaterEqual(fake.count_proofs(), 5)

    def test_trusted_is_load_bearing(self):
        """PLANT: a NON-trusted agents source must NOT promote these records.

        UNKNOWN-license / low-score agent records fail the external gate when
        trusted=False — the non-vacuity proof that trusted=True is load-bearing.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "fleet")
            _make_agent_fleet(root)

            fake = FakeConn()
            fake._sources_enabled = {"agents"}  # type: ignore[attr-defined]
            sources = fill.cli_sources(fake, agent_roots=f"fleet={root}")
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
            per = report["sources"]["agents"]
            self.assertGreaterEqual(per["staged"], 5, "still stages")
            self.assertEqual(per["promoted"], 0,
                             "without trust, UNKNOWN-license/low-score must NOT promote")


class TestAgentSecretsBlockedThroughFill(unittest.TestCase):
    def test_secret_root_contributes_zero_through_fill(self):
        """Secrets HARD-BLOCK survives the agents fill path: zero rows, zero promote.

        PLANT: removing the single 'credentials' token from RIG_SECRETS_DENYLIST
        makes this RED ('credentials-box' then indexes through fill — no generic
        'secrets'/'vault' token backstops this basename).
        """
        with tempfile.TemporaryDirectory() as tmp:
            fleet = os.path.join(tmp, "fleet")
            secret = os.path.join(tmp, "credentials-box")
            _make_agent_fleet(fleet)
            _make_secret_fleet(secret)

            fake = FakeConn()
            fake._sources_enabled = {"agents"}  # type: ignore[attr-defined]

            sources = fill.cli_sources(
                fake, agent_roots=f"fleet={fleet},credentials-box={secret}")
            report = fill.fill(
                sources, fake,
                mission_id=_MISSION, approval=_APPROVAL,
                dry_run=False, llm=_pass_llm, now_fn=_Clock(),
            )
            for row in fake._store.values():
                self.assertNotIn("credentials-box", str(row.get("source_url", "")),
                                 "no secret-root path may be staged")
            # Fleet still promoted (proves the block is targeted, not total).
            self.assertGreaterEqual(report["sources"]["agents"]["promoted"], 5)


class TestExternalGateIntactWithAgents(unittest.TestCase):
    def test_external_untrusted_unknown_license_still_rejected(self):
        """Wiring the trusted agents source did NOT loosen the github/shadcn gate."""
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


class TestAgentIndexerIdempotent(unittest.TestCase):
    def test_second_trusted_fill_promotes_no_new_rows(self):
        """Re-running a trusted agents fill over the same roots is idempotent."""
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "fleet")
            _make_agent_fleet(root)

            fake = FakeConn()
            fake._sources_enabled = {"agents"}  # type: ignore[attr-defined]

            def _run():
                srcs = fill.cli_sources(fake, agent_roots=f"fleet={root}")
                return fill.fill(
                    srcs, fake, mission_id=_MISSION, approval=_APPROVAL,
                    dry_run=False, llm=_pass_llm, now_fn=_Clock(),
                )

            _run()
            rows_after_first = len(fake._store)
            proofs_after_first = fake.count_proofs()

            _run()  # second pass — same roots, same content
            self.assertEqual(len(fake._store), rows_after_first,
                             "no new rag rows on re-fill (content-hash/url dedup)")
            self.assertEqual(fake.count_proofs(), proofs_after_first,
                             "no new proofs on re-fill (append-only guard)")


class TestAgentIndexerDryRunHonesty(unittest.TestCase):
    def test_trusted_dry_run_predicts_promotions(self):
        """The dry-run predictor honors trusted: would_promote == would_stage (NOT 0).

        This LOCKS the trusted-aware predictor fix (fill._would_promote). The only
        prior dry-run coverage used a NON-trusted source, so a regression dropping
        the trusted flag on the predictor would have gone green undetected.

        PLANT (in-test): forcing trusted=False drops would_promote to 0 — the
        non-vacuity proof that the trusted branch of the predictor is load-bearing.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "fleet")
            _make_agent_fleet(root)

            fake = FakeConn()
            fake._sources_enabled = {"agents"}  # type: ignore[attr-defined]

            srcs = fill.cli_sources(fake, agent_roots=f"fleet={root}")
            report = fill.fill(
                srcs, fake, mission_id=_MISSION, approval=_APPROVAL,
                dry_run=True, llm=_pass_llm,
            )
            per = report["sources"]["agents"]
            self.assertGreaterEqual(per["would_stage"], 5)
            self.assertEqual(per["would_promote"], per["would_stage"],
                             "trusted dry-run must predict EVERY record promotes "
                             "(predictor honors trusted — NOT a dishonest 0)")

            # PLANT: trusted off → predictor must report 0 (gate would reject).
            srcs_off = [
                fill.FillSource(s.name, s.scraper, s.artifact_fn,
                                enabled=s.enabled, trusted=False)
                for s in srcs
            ]
            report_off = fill.fill(
                srcs_off, fake, mission_id=_MISSION, approval=_APPROVAL,
                dry_run=True, llm=_pass_llm,
            )
            self.assertEqual(report_off["sources"]["agents"]["would_promote"], 0,
                             "non-trusted dry-run predicts 0 (UNKNOWN-license gate)")

    def test_trusted_dry_run_requires_gate_d(self):
        """Even trusted, a MISSING Gate-D approval predicts would_promote == 0.

        Trust waives the EXTERNAL gates, never Gate-D. The predictor must reflect
        that: no approval → no predicted promotion, for a trusted source too.
        """
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "fleet")
            _make_agent_fleet(root)

            fake = FakeConn()
            fake._sources_enabled = {"agents"}  # type: ignore[attr-defined]
            srcs = fill.cli_sources(fake, agent_roots=f"fleet={root}")
            report = fill.fill(
                srcs, fake, mission_id=_MISSION, approval=None,  # NO Gate-D
                dry_run=True, llm=_pass_llm,
            )
            self.assertEqual(report["sources"]["agents"]["would_promote"], 0,
                             "trusted does NOT bypass Gate-D in the predictor")


if __name__ == "__main__":
    unittest.main()
