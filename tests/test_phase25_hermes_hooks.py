"""Phase 25 — Hermes hook wrapper scripts gate by exit code.

Non-vacuous: circuit_breaker.sh exits 1 (BLOCK) on a physics violation and 0 on a clean artifact;
adversarial_review.sh exits 1 on a self-review. The exit code IS the integration point — Hermes gates
on it. (Subprocess tests of the real wrappers.)
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent.parent / "integrations" / "hermes"


def _run(script: str, payload: dict | None, env: dict | None = None) -> int:
    args = [str(HOOKS / script)]
    tmp = None
    if payload is not None:
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump(payload, tmp); tmp.close()
        args.append(tmp.name)
    # Pin the interpreter to the one running the tests (the package requires >=3.11); otherwise the
    # scripts fall back to a bare `python3` that may be an unsupported version without the package.
    run_env = {**os.environ, "PYTHON": sys.executable}
    if env:
        run_env.update(env)
    proc = subprocess.run(args, capture_output=True, text=True, env=run_env)
    if tmp:
        Path(tmp.name).unlink(missing_ok=True)
    return proc.returncode


class TestHermesHooks(unittest.TestCase):
    def test_circuit_breaker_blocks_physics_violation(self):
        code = _run("circuit_breaker.sh",
                    {"features": {"FineTuning": {"ViableBand": 90, "ParameterSpace": 100}}, "tier": "client"})
        self.assertEqual(code, 1)   # BLOCK

    def test_circuit_breaker_blocks_subfloor_rigl(self):
        code = _run("circuit_breaker.sh", {"features": {}, "tier": "published", "mode": "standard"})
        self.assertEqual(code, 1)

    def test_adversarial_review_blocks_self_review(self):
        code = _run("adversarial_review.sh",
                    {"features": {}, "generator": "claude", "verifier": "claude",
                     "reviewer": "claude", "tier": "published"})
        self.assertEqual(code, 1)

    def test_cron_runs_clean(self):
        # Sandbox the recalibration to a temp corpus via RIG_CORPUS_PATH so it never rewrites the
        # git-tracked baseline (which would dirty the tree and poison later corpus-dependent tests).
        with tempfile.TemporaryDirectory() as d:
            env = {**os.environ, "RIG_CORPUS_PATH": str(Path(d) / "corpus_v1.json")}
            self.assertEqual(_run("cron_recalibrate.sh", None, env=env), 0)

    def test_completion_scorer_non_blocking(self):
        # always exit 0 even on a generic (block-verdict) artifact — it's a scorecard, not a gate
        self.assertEqual(_run("completion_scorer.sh", {"text": "Generic synergy platform.", "mode": "quick"}), 0)


if __name__ == "__main__":
    unittest.main()
