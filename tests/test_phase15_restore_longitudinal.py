"""Phase 15 — real backup restore (gated) + longitudinal metrics.

Non-vacuous: restore refuses a tampered archive; restore won't clobber existing files without
--force; longitudinal metrics compute real rates and report n/a (not a fake 0) when no qualifying
missions exist.
"""
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

from app_studio.process import backup
from app_studio.process.metrics import compute_longitudinal


def _repo(root: Path):
    (root / "missions").mkdir()
    (root / "missions" / "m.json").write_text('{"a":1}', encoding="utf-8")


class TestRestore(unittest.TestCase):
    def test_force_restore_writes_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "repo"; root.mkdir(); _repo(root)
            arc = Path(d) / "b.tar.gz"
            backup.create_backup(root, arc, dirs=("missions",))
            dest = Path(d) / "restored"
            res = backup.restore_backup(arc, dest, force=True)
            self.assertIn("missions/m.json", res.written)
            self.assertTrue((dest / "missions" / "m.json").exists())

    def test_restore_does_not_clobber_without_force(self):  # planted RED on overwrite
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "repo"; root.mkdir(); _repo(root)
            arc = Path(d) / "b.tar.gz"
            backup.create_backup(root, arc, dirs=("missions",))
            dest = Path(d) / "restored"
            (dest / "missions").mkdir(parents=True)
            (dest / "missions" / "m.json").write_text("NEWER WORK", encoding="utf-8")
            res = backup.restore_backup(arc, dest, force=False)
            self.assertIn("missions/m.json", res.skipped_existing)
            self.assertEqual((dest / "missions" / "m.json").read_text(), "NEWER WORK")  # untouched

    def test_refuses_tampered_archive(self):  # planted RED — a tampered backup is never restored
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "repo"; root.mkdir(); _repo(root)
            arc = Path(d) / "b.tar.gz"
            backup.create_backup(root, arc, dirs=("missions",))
            with tarfile.open(arc, "r:gz") as tf:
                manifest = tf.extractfile(backup.MANIFEST_NAME).read()
            with tarfile.open(arc, "w:gz") as tf:
                bad = b"TAMPERED"
                info = tarfile.TarInfo("missions/m.json"); info.size = len(bad)
                tf.addfile(info, io.BytesIO(bad))
                mi = tarfile.TarInfo(backup.MANIFEST_NAME); mi.size = len(manifest)
                tf.addfile(mi, io.BytesIO(manifest))
            with self.assertRaises(ValueError):
                backup.restore_backup(arc, Path(d) / "out", force=True)


class TestLongitudinal(unittest.TestCase):
    def _mission(self, d: Path, route: str = "", approval: bool = False,
                 provenance: bool = False, governance: bool = False) -> Path:
        d.mkdir(parents=True)
        (d / "mission.json").write_text('{"missionId":"m"}', encoding="utf-8")
        if route:
            (d / "EvolveRoutePacket.json").write_text(
                json.dumps({"packet": "EvolveRoutePacket", "route": route}), encoding="utf-8")
        if approval:
            (d / "GateDApproval.json").write_text('{"approval":"APPROVE m"}', encoding="utf-8")
        if provenance:
            (d / "provenance.json").write_text('{"generator":"a","verifier":"b"}', encoding="utf-8")
        if governance:
            for name, obj in (("ThreatModelPacket", {"threats": [{"id": "T", "mitigation": "m"}]}),
                              ("ReleaseChangePacket", {"changeType": "feature",
                                                       "rollbackPlan": "x", "approvalRef": "a"})):
                (d / f"{name}.json").write_text(json.dumps({"packet": name, **obj}), encoding="utf-8")
        return d

    def test_b34_approval_capture_rate(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            m1 = self._mission(base / "m1", route="B4", approval=True, governance=True)
            m2 = self._mission(base / "m2", route="B3", approval=False)
            rep = compute_longitudinal([m1, m2])
            self.assertEqual(rep.b34_missions, 2)
            self.assertAlmostEqual(rep.pct_b34_approvals_captured, 0.5)

    def test_self_verify_coverage(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            m1 = self._mission(base / "m1", provenance=True)
            m2 = self._mission(base / "m2", provenance=False)
            rep = compute_longitudinal([m1, m2])
            self.assertAlmostEqual(rep.pct_self_verify_covered, 0.5)

    def test_no_qualifying_missions_is_na_not_zero(self):
        rep = compute_longitudinal([])
        self.assertIsNone(rep.pct_b34_approvals_captured)
        self.assertIn("n/a", str(rep.to_dict()["pctB34ApprovalsCaptured"]))

    def test_governance_completeness_rate(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            # B3 with complete governance (ThreatModel+Release) → complete; B3 with none → incomplete
            m1 = self._mission(base / "m1", route="B3", governance=True)
            m2 = self._mission(base / "m2", route="B3", governance=False)
            rep = compute_longitudinal([m1, m2])
            self.assertEqual(rep.routed_missions, 2)
            self.assertAlmostEqual(rep.pct_governance_complete, 0.5)


if __name__ == "__main__":
    unittest.main()
