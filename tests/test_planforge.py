"""Non-vacuity tests for E_plan (the anti-big-bang plan gate).

Proves the gate actually catches an oversized chunk and passes a well-split plan — so a
green is not vacuous. Pure stdlib. Run: python3 -m unittest tests.test_planforge
"""
import unittest

from app_studio.planforge import PlanChunk, chunk_energy, plan_energy, e_plan_gate, DEFAULT_THRESHOLD


class TestEPlan(unittest.TestCase):
    def test_fat_chunk_fails(self):
        # spans 4 layers, 8 files, edits a contract, no tests, no rollback → way over threshold
        fat = PlanChunk(
            id="big-bang",
            files_touched=[f"f{i}.ts" for i in range(8)],
            layers=["ui", "api", "schema", "infra"],
            contract_edits=2, tests_first=False, rollback_point=False,
        )
        res = e_plan_gate([fat])
        self.assertFalse(res.ok)
        self.assertEqual(res.worst_chunk, "big-bang")
        self.assertGreater(res.plan_energy, DEFAULT_THRESHOLD)

    def test_split_plan_passes(self):
        # same work, split into small, tested, reversible chunks → all under threshold
        chunks = [
            PlanChunk(id="schema", files_touched=["schema.sql"], layers=["schema"],
                      tests_first=True, rollback_point=True),
            PlanChunk(id="api", files_touched=["api.ts"], layers=["api"],
                      tests_first=True, rollback_point=True),
            PlanChunk(id="ui", files_touched=["ui.tsx"], layers=["ui"],
                      tests_first=True, rollback_point=True),
        ]
        res = e_plan_gate(chunks)
        self.assertTrue(res.ok, res.detail)
        self.assertLessEqual(res.plan_energy, DEFAULT_THRESHOLD)

    def test_missing_tests_and_rollback_dominate(self):
        # even a 1-file/1-layer chunk is penalized for no tests + no rollback
        risky = PlanChunk(id="untested", files_touched=["x.ts"], layers=["api"])
        safe = PlanChunk(id="tested", files_touched=["x.ts"], layers=["api"],
                         tests_first=True, rollback_point=True)
        self.assertGreater(chunk_energy(risky), chunk_energy(safe))

    def test_empty_plan_is_not_a_pass(self):
        res = e_plan_gate([])
        self.assertFalse(res.ok)  # an empty plan never silently passes

    def test_plan_energy_is_worst_chunk(self):
        a = PlanChunk(id="a", files_touched=["1.ts"], layers=["ui"], tests_first=True, rollback_point=True)
        b = PlanChunk(id="b", files_touched=["1.ts", "2.ts", "3.ts"], layers=["ui", "api"], contract_edits=1)
        self.assertEqual(plan_energy([a, b]), chunk_energy(b))


if __name__ == "__main__":
    unittest.main()
