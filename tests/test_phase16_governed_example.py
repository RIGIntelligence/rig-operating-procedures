"""Phase 16 — the governed example mission (examples/governed-mission).

A realistic B4 expand-contract migration carrying the full P1 governance set + a PlanPacket the
energy-bridge scores + distinct provenance. Locks the demonstration: the NEW enforcement layer
(governance · energy_plan · self_verify · chain) is GREEN end-to-end on a real mission's artifacts.

Honest scope: harness + doctrine are NOT asserted green here — this is a governance fixture, not a
mission driven through the full IQRSQPI loop with a built app + visual proof (that golden all-green
mission is the documented next step). Asserting only what is true keeps this non-vacuous.
"""
import unittest
from pathlib import Path

from app_studio.process.enforce import enforce_mission

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "governed-mission"


def _v(rep, gate):
    return next(x for x in rep.verdicts if x.gate == gate).status


class TestGovernedExample(unittest.TestCase):
    def setUp(self):
        self.rep = enforce_mission(EXAMPLE)

    def test_new_layer_all_green(self):
        for gate in ("chain", "self_verify", "governance", "energy_plan"):
            self.assertEqual(_v(self.rep, gate), "PASS", f"{gate} should be GREEN on the governed example")

    def test_governance_b4_full_set_present(self):
        # the example carries all four required B4 governance packets, all complete
        self.assertEqual(_v(self.rep, "governance"), "PASS")

    def test_energy_plan_passes_with_declared_rollback(self):
        # a B4 migration chunk that declares a tested rollback clears the structural E_plan gate
        self.assertEqual(_v(self.rep, "energy_plan"), "PASS")

    def test_self_verify_independent(self):
        # generator=claude, verifier=codex, reviewer=hermes — all distinct, tier published
        self.assertEqual(_v(self.rep, "self_verify"), "PASS")


if __name__ == "__main__":
    unittest.main()
