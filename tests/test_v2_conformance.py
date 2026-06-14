"""Tests for the OP Standard v2 conformance + evolution engines, and a local vertical slice."""
import tempfile
import unittest

from rig_ops import conformance as C
from rig_ops import evolution as E
from rig_ops.checkpoint import write_checkpoint, CHECKPOINT_FIELDS


class TestConformance(unittest.TestCase):
    def test_default_spec_is_conformant(self):
        r = C.check(C.default_v2_spec("build-slice"))
        self.assertTrue(r.conformant, r.summary())
        self.assertFalse(r.must_not_run)

    def test_missing_any_component_blocks(self):
        # Prime law: drop each component in turn -> non-conformant + must_not_run.
        for comp in C.COMPONENTS:
            spec = C.default_v2_spec("p")
            del spec[comp]
            r = C.check(spec)
            self.assertFalse(r.conformant, f"{comp} removal should break conformance")
            self.assertTrue(r.must_not_run)
            self.assertIn(comp, r.missing)

    def test_anti_generic_floor_enforced(self):
        spec = C.default_v2_spec("p")
        spec["deviate_engines"]["anti_generic_floor"] = 70
        r = C.check(spec)
        self.assertFalse(r.conformant)
        self.assertIn("deviate_engines", r.invalid)

    def test_memory_lattice_needs_all_four_layers(self):
        spec = C.default_v2_spec("p")
        del spec["data_stack"]["memory_lattice"]["L3_semantic"]
        r = C.check(spec)
        self.assertFalse(r.conformant)
        self.assertIn("data_stack", r.invalid)

    def test_improvement_contract_required_keys(self):
        spec = C.default_v2_spec("p")
        del spec["evolution_loop"]["improvement_contract"]["target"]
        r = C.check(spec)
        self.assertFalse(r.conformant)
        self.assertIn("evolution_loop", r.invalid)

    def test_v1_only_spec_fails_on_components_5_and_6(self):
        # A v1-conformant procedure (1-4 only) must fail v2 — no grandfathering.
        spec = C.default_v2_spec("p")
        del spec["data_stack"]
        del spec["evolution_loop"]
        r = C.check(spec)
        self.assertFalse(r.conformant)
        self.assertEqual(set(r.missing), {"data_stack", "evolution_loop"})


class TestSelfHealing(unittest.TestCase):
    def test_heals_when_fix_works(self):
        state = {"broken": True}
        r = E.run_repair(
            "gate-fail",
            verify=lambda: not state["broken"],
            diagnose=lambda: "null check missing",
            apply_fix=lambda: state.update(broken=False),
            rollback=lambda: state.update(broken=True),
        )
        self.assertTrue(r.healed)
        self.assertIsNotNone(r.proofpacket)
        self.assertFalse(r.rollback_invoked)

    def test_rolls_back_when_fix_fails(self):
        state = {"broken": True, "rolled_back": False}
        r = E.run_repair(
            "anomaly",
            verify=lambda: not state["broken"],
            diagnose=lambda: "deeper issue",
            apply_fix=lambda: None,  # fix does nothing -> still broken
            rollback=lambda: state.update(rolled_back=True),
        )
        self.assertFalse(r.healed)
        self.assertTrue(r.rollback_invoked)
        self.assertTrue(state["rolled_back"])

    def test_laws_refuse_test_deletion_and_scope_broadening(self):
        with self.assertRaises(E.LawViolation):
            E.run_repair("x", verify=lambda: False, diagnose=lambda: "", apply_fix=lambda: None,
                         rollback=lambda: None, deletes_tests=True)
        with self.assertRaises(E.LawViolation):
            E.run_repair("x", verify=lambda: False, diagnose=lambda: "", apply_fix=lambda: None,
                         rollback=lambda: None, broadens_scope=True)


class TestImprovementContract(unittest.TestCase):
    def test_5x_target_met_and_missed(self):
        self.assertTrue(E.seal_improvement("solve_rate", 0.1, 0.5).met)       # 5x
        self.assertFalse(E.seal_improvement("solve_rate", 0.1, 0.3).met)      # 3x

    def test_flag_after_two_consecutive_misses(self):
        miss = E.seal_improvement("solve_rate", 0.1, 0.2)  # 2x, misses 5x
        hit = E.seal_improvement("solve_rate", 0.1, 0.6)   # 6x
        self.assertFalse(E.flag_for_redesign([hit, miss]))
        self.assertTrue(E.flag_for_redesign([miss, miss]))
        self.assertFalse(E.flag_for_redesign([miss]))  # need 2 weeks of history


class TestVerticalSlice(unittest.TestCase):
    """The local end-to-end: conformance -> (memory) -> self-heal -> improvement sealed."""

    def test_local_closed_loop(self):
        # 1. conformance gate (the procedure may run only if conformant)
        spec = C.default_v2_spec("build-slice", primary_metric="solve_rate")
        verdict = C.check(spec)
        self.assertTrue(verdict.conformant, "procedure blocked: " + verdict.summary())

        # 2. Component 5: a real checkpoint write (memory lattice L1)
        with tempfile.TemporaryDirectory() as d:
            write_checkpoint(d, {f: f"slice {f}" for f in CHECKPOINT_FIELDS})

            # 3. Component 6 self-heal: a gate failed, repair restores green
            st = {"broken": True}
            heal = E.run_repair("gate-fail", verify=lambda: not st["broken"],
                                diagnose=lambda: "missing migration",
                                apply_fix=lambda: st.update(broken=False),
                                rollback=lambda: st.update(broken=True))
            self.assertTrue(heal.healed)

            # 4. Component 6 improvement: weekly +5x sealed
            packet = E.seal_improvement("solve_rate", before=0.1, after=0.55)
            self.assertTrue(packet.met, packet.summary())


if __name__ == "__main__":
    unittest.main()
