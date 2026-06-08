"""Phase 9 — ops surface: replay, prompt registry, metrics, backup.

Non-vacuous: a broken regression, an invalid prompt registry, and a tampered backup each flip RED.
"""
import json
import tempfile
import unittest
from pathlib import Path

from app_studio.process import replay
from app_studio.process import prompt_registry as pr
from app_studio.process import backup
from app_studio.process import metrics


class TestReplay(unittest.TestCase):
    def test_create_and_run_boundary_fixture_holds(self):
        with tempfile.TemporaryDirectory() as d:
            fx = replay.create_fixture(
                "boundary_violation", "diff touched a forbidden file",
                inputs={"changedFiles": ["src/auth/login.py"], "allowed": ["src/feature/*"],
                        "forbidden": ["src/auth/*"]},
                replay_dir=d)
            res = replay.run_fixture(fx)
            self.assertTrue(res.live)
            self.assertTrue(res.held)  # gate still BLOCKs the known-bad input

    def test_regression_broken_is_detected(self):  # planted: a "bad" input that is actually clean
        # If the recorded input no longer trips the gate, the regression is BROKEN — held=False.
        fx = replay.ReplayFixture(id="x", failure_class="boundary_violation",
                                  description="stale", inputs={"changedFiles": ["src/feature/ok.py"],
                                                               "allowed": ["src/feature/*"], "forbidden": []})
        res = replay.run_fixture(fx)
        self.assertFalse(res.held)
        self.assertIn("REGRESSION BROKEN", res.detail)

    def test_unknown_failure_class_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                replay.create_fixture("not_a_class", "x", replay_dir=d)

    def test_frozen_fixture_for_judgment_class(self):
        fx = replay.ReplayFixture(id="y", failure_class="bad_spec", description="LLM-judged")
        res = replay.run_fixture(fx)
        self.assertFalse(res.live)          # no deterministic evaluator
        self.assertTrue(res.held)           # frozen on its recorded RED
        self.assertIn("frozen", res.detail)

    def test_eleven_failure_classes(self):
        self.assertEqual(len(replay.FAILURE_CLASSES), 11)


class TestPromptRegistry(unittest.TestCase):
    def test_seed_registry_validates(self):
        reg = pr.load_registry(Path(__file__).resolve().parent.parent / "prompts" / "registry.json")
        self.assertTrue(pr.validate(reg).ok)

    def test_missing_eval_cases_blocks(self):  # planted RED
        reg = {"prompts": {"p": {"allowed_tools": ["x"], "versions": {"1": "t"},
                                 "current": "1", "last_known_good": "1", "eval_cases": []}}}
        rep = pr.validate(reg)
        self.assertFalse(rep.ok)
        self.assertTrue(any("eval_cases" in i.issue for i in rep.issues))

    def test_last_known_good_must_exist(self):  # planted RED
        reg = {"prompts": {"p": {"allowed_tools": ["x"], "versions": {"1": "t"},
                                 "current": "1", "last_known_good": "9", "eval_cases": [{"id": "e"}]}}}
        self.assertFalse(pr.validate(reg).ok)

    def test_promote_then_rollback(self):
        reg = {"prompts": {"p": {"allowed_tools": ["x"],
                                 "versions": {"1.0": "a", "1.1": "b"},
                                 "current": "1.0", "last_known_good": "1.0",
                                 "eval_cases": [{"id": "e"}]}}}
        pr.promote(reg, "p", "1.1")
        self.assertEqual(reg["prompts"]["p"]["current"], "1.1")
        self.assertEqual(reg["prompts"]["p"]["last_known_good"], "1.1")
        reg["prompts"]["p"]["current"] = "1.0"
        pr.rollback(reg, "p")
        self.assertEqual(reg["prompts"]["p"]["current"], "1.1")  # restored to last_known_good

    def test_promote_unevaluated_version_rejected(self):
        reg = {"prompts": {"p": {"allowed_tools": ["x"], "versions": {"1": "a"},
                                 "current": "1", "eval_cases": []}}}
        with self.assertRaises(ValueError):
            pr.promote(reg, "p", "1")


class TestBackup(unittest.TestCase):
    def _make_repo(self, root: Path):
        (root / "missions").mkdir()
        (root / "missions" / "m.json").write_text('{"a":1}', encoding="utf-8")
        (root / "prompts").mkdir()
        (root / "prompts" / "registry.json").write_text('{"prompts":{}}', encoding="utf-8")

    def test_create_verify_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "repo"
            root.mkdir()
            self._make_repo(root)
            arc = Path(d) / "backup.tar.gz"
            res = backup.create_backup(root, arc, dirs=("missions", "prompts"))
            self.assertEqual(res.file_count, 2)
            self.assertTrue(backup.verify_backup(arc).ok)

    def test_restore_dry_run_lists_without_writing(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "repo"; root.mkdir(); self._make_repo(root)
            arc = Path(d) / "b.tar.gz"
            backup.create_backup(root, arc, dirs=("missions",))
            dest = Path(d) / "restore_here"
            would = backup.restore_dry_run(arc, dest)
            self.assertTrue(any("missions/m.json" in w for w in would))
            self.assertFalse(dest.exists())  # dry-run wrote nothing

    def test_tampered_archive_fails_verify(self):  # planted RED
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "repo"; root.mkdir(); self._make_repo(root)
            arc = Path(d) / "b.tar.gz"
            backup.create_backup(root, arc, dirs=("missions",))
            # rebuild the archive with a mutated file but the OLD manifest → mismatch
            import tarfile, io
            with tarfile.open(arc, "r:gz") as tf:
                manifest = tf.extractfile(backup.MANIFEST_NAME).read()
            with tarfile.open(arc, "w:gz") as tf:
                bad = b'{"a":999}'
                info = tarfile.TarInfo("missions/m.json"); info.size = len(bad)
                tf.addfile(info, io.BytesIO(bad))
                mi = tarfile.TarInfo(backup.MANIFEST_NAME); mi.size = len(manifest)
                tf.addfile(mi, io.BytesIO(manifest))
            v = backup.verify_backup(arc)
            self.assertFalse(v.ok)
            self.assertIn("missions/m.json", v.mismatched)


class TestMetrics(unittest.TestCase):
    def test_empty_is_honest(self):
        rep = metrics.compute_metrics([])
        self.assertEqual(rep.missions_total, 0)
        self.assertTrue(rep.not_tracked)  # honest gaps listed, not faked zeros

    def test_dashboard_writes_both_formats(self):
        with tempfile.TemporaryDirectory() as d:
            rep = metrics.compute_metrics([])
            jp, mp = metrics.write_dashboard(rep, out_dir=d)
            self.assertTrue(jp.exists() and mp.exists())
            json.loads(jp.read_text())  # valid JSON
            self.assertIn("RIG Process Metrics", mp.read_text())


if __name__ == "__main__":
    unittest.main()
