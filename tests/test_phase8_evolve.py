"""Phase 8 — EVOLVE router (B1–B4 / hotfix) from build energy.

Non-vacuous: each band, each hard trigger, and the hard ceiling are exercised with a fixture that
forces exactly that route; the gate-sets escalate monotonically with risk.
"""
import unittest

from app_studio.evolve import GATE_SETS, ChangeSignals, e_build, resolve_route


class TestEvolveRouter(unittest.TestCase):
    def test_e_build_low_for_trivial(self):
        self.assertLessEqual(e_build(ChangeSignals(test_risk=5, complexity_delta=5)), 20.0)

    def test_trivial_routes_b1(self):
        r = resolve_route(ChangeSignals(test_risk=5, blast_radius=2, complexity_delta=5))
        self.assertEqual(r.profile, "B1")
        self.assertEqual(r.gate_set, GATE_SETS["B1"])
        self.assertTrue(r.ok)

    def test_greenfield_feature_routes_b2(self):
        r = resolve_route(ChangeSignals(test_risk=40, blast_radius=30, complexity_delta=45,
                                        spec_drift=30))
        self.assertEqual(r.profile, "B2")
        self.assertIn("additive_only_assertion", r.gate_set)

    def test_brownfield_raises_floor_to_b3(self):  # even low energy is never trivial if it touches contracts
        r = resolve_route(ChangeSignals(test_risk=5, complexity_delta=5,
                                        touches_existing_contracts=True))
        self.assertEqual(r.profile, "B3")
        self.assertIn("blast_radius_map", r.gate_set)
        self.assertIn("regression_replay", r.gate_set)

    def test_high_energy_routes_b4(self):
        r = resolve_route(ChangeSignals(test_risk=90, blast_radius=95, complexity_delta=90,
                                        spec_drift=80, rollback_difficulty=90, review_history_risk=80))
        self.assertEqual(r.profile, "B4")

    def test_schema_migration_forces_b4_regardless_of_energy(self):  # planted hard trigger
        r = resolve_route(ChangeSignals(test_risk=1, blast_radius=1, schema_migration=True))
        self.assertEqual(r.profile, "B4")
        self.assertIn("human_approval_gate_d", r.gate_set)
        self.assertIn("rollback_rehearsal", r.gate_set)

    def test_auth_change_forces_b4(self):
        self.assertEqual(resolve_route(ChangeSignals(auth_change=True)).profile, "B4")

    def test_hotfix_lane(self):
        r = resolve_route(ChangeSignals(test_risk=10, is_hotfix=True))
        self.assertEqual(r.profile, "hotfix")
        self.assertIn("post_hoc_full_grill", r.gate_set)

    def test_hard_ceiling_blocks(self):  # planted RED — infinite energy
        r = resolve_route(ChangeSignals(secret_in_commit=True))
        self.assertEqual(r.profile, "BLOCK")
        self.assertTrue(r.blocked)
        self.assertFalse(r.ok)
        self.assertIn("secret in commit", r.ceiling_breaches)

    def test_irreversible_migration_without_backup_blocks(self):
        r = resolve_route(ChangeSignals(irreversible_migration_without_backup=True))
        self.assertTrue(r.blocked)

    def test_gate_sets_escalate_monotonically(self):
        # each more-risky profile requires at least as many gates as the less-risky one
        self.assertLess(len(GATE_SETS["B1"]), len(GATE_SETS["B2"]))
        self.assertLess(len(GATE_SETS["B2"]), len(GATE_SETS["B3"]))
        self.assertLess(len(GATE_SETS["B3"]), len(GATE_SETS["B4"]))

    def test_b4_alone_has_human_approval(self):  # only B4 gates on Gate-D human approval
        for p in ("B1", "B2", "B3", "hotfix"):
            self.assertNotIn("human_approval_gate_d", GATE_SETS[p])
        self.assertIn("human_approval_gate_d", GATE_SETS["B4"])


if __name__ == "__main__":
    unittest.main()
