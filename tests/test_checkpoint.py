"""Tests for the operational single-writer checkpoint memory (MiMo Cycle/Rebuild)."""
import tempfile
import unittest
from pathlib import Path

from rig_ops.checkpoint import (
    CHECKPOINT_FIELDS,
    due_checkpoints,
    write_checkpoint,
    read_checkpoint,
    promote,
    PromotionLog,
    SchemaError,
    PromotionRefused,
)


def _full_fields():
    return {f: f"value-for-{f}" for f in CHECKPOINT_FIELDS}


class TestSchedule(unittest.TestCase):
    def test_early_extraction_fires_below_ceiling(self):
        self.assertFalse(due_checkpoints(0.10, 0))   # before first threshold
        self.assertTrue(due_checkpoints(0.20, 0))    # 20%
        self.assertTrue(due_checkpoints(0.45, 1))    # 45%, one already done
        self.assertTrue(due_checkpoints(0.70, 2))    # 70%
        self.assertFalse(due_checkpoints(0.70, 3))   # all three done

    def test_never_requires_the_ceiling(self):
        # By 75% all three checkpoints should already be due (none deferred to the limit).
        self.assertEqual(sum(due_checkpoints(0.75, i) for i in range(3)), 3)


class TestSchema(unittest.TestCase):
    def test_write_read_roundtrip_all_11_fields(self):
        with tempfile.TemporaryDirectory() as d:
            write_checkpoint(d, _full_fields())
            got = read_checkpoint(d)
            for f in CHECKPOINT_FIELDS:
                self.assertEqual(got.get(f), f"value-for-{f}")

    def test_missing_field_blocks(self):
        fields = _full_fields()
        del fields["design_decisions"]
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SchemaError):
                write_checkpoint(d, fields)

    def test_empty_field_blocks(self):
        fields = _full_fields()
        fields["next_action"] = ""
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SchemaError):
                write_checkpoint(d, fields)


class TestPromotionGate(unittest.TestCase):
    def test_promotes_only_after_stabilization_with_evidence(self):
        log = PromotionLog()
        obs = "offers modeled as a funnel, not a flat list"
        with tempfile.TemporaryDirectory() as d:
            mem = Path(d) / "MEMORY.md"
            log.observe(obs)
            # one sighting -> refused
            with self.assertRaises(PromotionRefused):
                promote(obs, ["chk1"], mem, log)
            log.observe(obs)  # second sighting -> stabilized
            self.assertTrue(promote(obs, ["chk1#a1", "chk2#b2"], mem, log))
            self.assertIn(obs, mem.read_text())

    def test_stabilized_but_no_evidence_blocks(self):
        log = PromotionLog()
        obs = "x"
        log.observe(obs); log.observe(obs)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(PromotionRefused):
                promote(obs, [], Path(d) / "MEMORY.md", log)


if __name__ == "__main__":
    unittest.main()
