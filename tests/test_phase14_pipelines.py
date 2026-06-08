"""Phase 14 — EVOLVE pipelines V1-V4 + hotfix descriptors.

Verifies the cards are ported faithfully: all 5 profiles present, weight profiles sum ~1.0, the
non-negotiable gates live on the right profile, per-profile E_build computes, descriptors emit.
"""
import unittest

from app_studio.evolve import PIPELINES, descriptor, resolve_pipeline


class TestPipelines(unittest.TestCase):
    def test_five_profiles(self):
        self.assertEqual(set(PIPELINES), {"B1", "B2", "B3", "B4", "hotfix"})

    def test_weights_sum_to_one(self):
        for profile, p in PIPELINES.items():
            self.assertAlmostEqual(sum(p.e_build_weights.values()), 1.0, places=3,
                                   msg=f"{profile} weights must sum to 1.0")

    def test_b4_has_non_negotiables(self):
        gates = PIPELINES["B4"].gates
        for g in ("backup_verified_restorable", "expand_contract_only", "rollback_rehearsal",
                  "human_approval_gate_d", "hard_ceiling"):
            self.assertIn(g, gates)

    def test_b3_blast_radius_is_king(self):
        # V2 card: 0.35·blast_radius is the dominant term
        w = PIPELINES["B3"].e_build_weights
        self.assertEqual(max(w, key=w.get), "blast_radius")
        self.assertAlmostEqual(w["blast_radius"], 0.35, places=3)

    def test_hotfix_prioritizes_rollback(self):
        w = PIPELINES["hotfix"].e_build_weights
        self.assertEqual(max(w, key=w.get), "rollback_difficulty")
        self.assertIn("mandatory_tail_grill_retro_permanent_test", PIPELINES["hotfix"].gates)

    def test_b2_guards_interface(self):
        self.assertIn("interface_review", PIPELINES["B2"].gates)
        self.assertIn("additive_only_assertion", PIPELINES["B2"].gates)

    def test_per_profile_e_build_uses_profile_weights(self):
        # a pure blast-radius signal scores 0.35·90 on B3 but isn't even a B2 weight
        sig = {"blast_radius": 90}
        self.assertAlmostEqual(PIPELINES["B3"].e_build(sig), 31.5, places=3)
        self.assertEqual(PIPELINES["B2"].e_build(sig), 0.0)  # blast_radius not in B2 profile

    def test_descriptor_emits_spine_and_gates(self):
        d = descriptor("B4")
        self.assertEqual(d["profile"], "B4")
        self.assertEqual(len(d["spine"]), 8)
        self.assertIn("gates", d)

    def test_unknown_profile_raises(self):
        with self.assertRaises(ValueError):
            resolve_pipeline("B9")


if __name__ == "__main__":
    unittest.main()
