"""Phase 20 — the self-audit (the OS scores its own artifacts).

Non-vacuous: the audit ranks real docs by RIG-L, the repo's own doctrine docs clear the +3σ floor
(the system holds itself to the bar it enforces), and the audit flags a planted generic doc.
"""
import tempfile
import unittest
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import rig_self_audit  # noqa: E402

REPO = Path(__file__).resolve().parent.parent


class TestSelfAudit(unittest.TestCase):
    def test_repo_docs_clear_the_floor(self):
        rows = rig_self_audit.audit(REPO, mode="standard", min_rig_l=3.0)
        self.assertGreater(len(rows), 20)               # scores the real doctrine + source cards
        below = [r for r in rows if r["belowMin"]]
        self.assertEqual(below, [], f"repo docs below RIG-L 3.0: {[r['path'] for r in below]}")

    def test_results_ranked_weakest_first(self):
        rows = rig_self_audit.audit(REPO, mode="standard", min_rig_l=3.0)
        rigls = [r["rigL"] for r in rows]
        self.assertEqual(rigls, sorted(rigls))

    def test_flags_a_planted_generic_doc(self):  # planted RED
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            (repo / "docs" / "process").mkdir(parents=True)
            (repo / "docs" / "process" / "junk.md").write_text(
                ("Unlock the power of our seamless platform to transform your business and scale "
                 "effortlessly. Leverage cutting-edge synergy and best-in-class innovative solutions "
                 "to empower your team and elevate your brand. Get started today and take it to the "
                 "next level with our world-class game-changing ecosystem. " * 3),
                encoding="utf-8")
            rows = rig_self_audit.audit(repo, mode="standard", min_rig_l=3.0)
            self.assertEqual(len(rows), 1)
            self.assertTrue(rows[0]["belowMin"], "a generic marketing doc must be flagged below floor")


if __name__ == "__main__":
    unittest.main()
