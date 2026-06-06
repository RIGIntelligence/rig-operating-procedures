"""Non-vacuity tests for the Critical-Must-Work gate.

Proves both arms actually bite: too few/many capabilities fail to declare, and an unproven
or failed critical capability cannot seal. Pure stdlib. Run: python3 -m unittest tests.test_critical_set
"""
import unittest

from app_studio.critical import (
    CriticalCapability, CriticalResult, critical_set_gate, check_declared, check_sealed,
)


def _caps(n):
    return [CriticalCapability(id=f"c{i}", statement=f"must work {i}", verify_command=f"run {i}")
            for i in range(n)]


class TestDeclare(unittest.TestCase):
    def test_too_few_fails(self):
        self.assertFalse(critical_set_gate(_caps(2)).ok)

    def test_too_many_fails(self):
        self.assertFalse(critical_set_gate(_caps(6)).ok)

    def test_three_to_five_ok(self):
        for n in (3, 4, 5):
            self.assertTrue(critical_set_gate(_caps(n)).ok, f"{n} caps should declare-pass")

    def test_missing_verify_command_fails(self):
        caps = [{"id": "a", "statement": "x"}, {"id": "b", "statement": "y", "verifyCommand": "z"},
                {"id": "c", "statement": "w", "verifyCommand": "q"}]
        self.assertFalse(critical_set_gate(caps).ok)  # 'a' has no verifyCommand

    def test_duplicate_id_fails(self):
        caps = [{"id": "dup", "statement": "a", "verifyCommand": "1"},
                {"id": "dup", "statement": "b", "verifyCommand": "2"},
                {"id": "c", "statement": "c", "verifyCommand": "3"}]
        self.assertFalse(critical_set_gate(caps).ok)


class TestSeal(unittest.TestCase):
    def test_all_green_seals(self):
        caps = _caps(3)
        results = [CriticalResult(id=c.id, passed=True, exit_code=0) for c in caps]
        self.assertTrue(critical_set_gate(caps, results).ok)

    def test_one_not_green_blocks_seal(self):
        caps = _caps(3)
        results = [CriticalResult(id="c0", passed=True), CriticalResult(id="c1", passed=False),
                   CriticalResult(id="c2", passed=True)]
        gate = critical_set_gate(caps, results)
        self.assertFalse(gate.ok)
        self.assertTrue(any("c1" in f for f in gate.failures))

    def test_missing_result_blocks_seal(self):
        caps = _caps(3)
        results = [CriticalResult(id="c0", passed=True), CriticalResult(id="c1", passed=True)]  # c2 missing
        self.assertFalse(critical_set_gate(caps, results).ok)

    def test_undeclared_result_fails(self):
        caps = _caps(3)
        results = [CriticalResult(id=c.id, passed=True) for c in caps] + [CriticalResult(id="ghost", passed=True)]
        self.assertFalse(critical_set_gate(caps, results).ok)


if __name__ == "__main__":
    unittest.main()
