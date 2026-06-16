"""Phase 8 — g10 file-boundary + g11 self-verify gates.

Every gate is NON-VACUOUS: a planted breach flips it RED, the clean case is GREEN, and the gate
exit code agrees with the verdict (proof-discipline: a status that won't go red is theater).
"""
import unittest

from app_studio.gates.g10_file_boundary import (
    FileBoundary,
    check_file_boundary,
    g10_gate_result,
    scan_for_secrets,
)
from app_studio.gates.g11_self_verify import (
    Provenance,
    check_self_verify,
    g11_gate_result,
)


class TestG10FileBoundary(unittest.TestCase):
    BOUND = FileBoundary(allowed=("src/feature/*.py", "tests/test_feature.py"),
                         forbidden=("src/auth/*", "migrations/*"))

    def test_clean_diff_within_boundary_passes(self):
        r = check_file_boundary(
            ["src/feature/widget.py", "tests/test_feature.py"], self.BOUND,
            added_lines=["def widget(): return 1"],
            chunk_map={"src/feature/widget.py": "C01", "tests/test_feature.py": "C01"},
        )
        self.assertTrue(r.ok)
        self.assertEqual(g10_gate_result(r).exit_code, 0)

    def test_out_of_bounds_file_blocks(self):  # planted RED
        r = check_file_boundary(["src/other/thing.py"], self.BOUND)
        self.assertFalse(r.ok)
        self.assertIn("src/other/thing.py", r.out_of_bounds)
        self.assertEqual(g10_gate_result(r).exit_code, 1)

    def test_forbidden_file_blocks(self):  # planted RED
        r = check_file_boundary(["src/auth/login.py"], self.BOUND,
                                chunk_map={"src/auth/login.py": "C01"})
        self.assertFalse(r.ok)
        self.assertIn("src/auth/login.py", r.forbidden_touched)

    def test_secret_in_added_line_blocks(self):  # planted RED
        r = check_file_boundary(
            ["src/feature/widget.py"], self.BOUND,
            added_lines=['KEY = "AKIA" + "ABCDEFGHIJKLMNOP"'.replace('" + "', "")],
        )
        self.assertFalse(r.ok)
        self.assertEqual(len(r.secret_findings), 1)

    def test_unmapped_file_blocks(self):  # planted RED — changed file maps to no chunk
        r = check_file_boundary(["src/feature/widget.py"], self.BOUND, chunk_map={})
        self.assertFalse(r.ok)
        self.assertIn("src/feature/widget.py", r.unmapped)

    def test_empty_allowlist_is_default_deny(self):
        r = check_file_boundary(["anything.py"], FileBoundary())
        self.assertFalse(r.ok)  # nothing declared allowed → fail-closed

    def test_from_chunk_reads_both_key_styles(self):
        b = FileBoundary.from_chunk({"filesAllowed": ["a/*"], "files_forbidden": ["b/*"]})
        self.assertEqual(b.allowed, ("a/*",))
        self.assertEqual(b.forbidden, ("b/*",))

    def test_secret_scan_does_not_echo_secret(self):
        findings = scan_for_secrets(["token=ghp_" + "a" * 36])
        self.assertEqual(len(findings), 1)
        self.assertNotIn("ghp_aaa", findings[0])  # the secret value never appears in the finding

    def test_benign_token_words_not_flagged(self):  # the D4 false-positive lesson
        self.assertEqual(scan_for_secrets(["this is a task-list and a risk-register"]), [])


class TestG11SelfVerify(unittest.TestCase):
    def test_distinct_generator_verifier_passes(self):
        r = check_self_verify(Provenance(generator="claude", verifier="codex", tier="client"))
        self.assertTrue(r.ok)
        self.assertEqual(g11_gate_result(r).exit_code, 0)

    def test_generator_equals_verifier_blocks(self):  # planted RED
        r = check_self_verify(Provenance(generator="claude", verifier="Claude", tier="client"))
        self.assertFalse(r.ok)  # case-insensitive collision
        self.assertEqual(g11_gate_result(r).exit_code, 1)

    def test_missing_verifier_blocks(self):  # planted RED
        r = check_self_verify(Provenance(generator="claude", verifier="", tier="client"))
        self.assertFalse(r.ok)

    def test_published_tier_requires_independent_reviewer(self):  # planted RED
        r = check_self_verify(Provenance(generator="claude", verifier="codex", tier="published"))
        self.assertFalse(r.ok)
        self.assertTrue(any("adversarial reviewer" in c for c in r.collisions))

    def test_published_tier_reviewer_must_differ_from_generator(self):  # planted RED
        r = check_self_verify(Provenance(generator="claude", verifier="codex",
                                         reviewer="Claude", tier="published"))
        self.assertFalse(r.ok)

    def test_published_tier_full_independence_passes(self):
        r = check_self_verify(Provenance(generator="claude", verifier="codex",
                                         reviewer="hermes", tier="published"))
        self.assertTrue(r.ok)


if __name__ == "__main__":
    unittest.main()
