"""test_persona_cli — the persona OS is operable from the command line, law intact.

Exercises `python -m app_studio.persona` via subprocess: list returns the registry, show emits
the harness + memory layers, and spawn honors the law (unknown/overreach -> exit 2, valid -> 0).
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "app_studio.persona", *args],
                          cwd=ROOT, capture_output=True, text=True)


class TestPersonaCLI(unittest.TestCase):
    def test_list(self) -> None:
        r = _run("list")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertGreaterEqual(d["count"], 8)
        self.assertTrue(any(p["id"] == "healthcare-systems-operator" for p in d["personas"]))

    def test_show_has_methods_and_layers(self) -> None:
        r = _run("show", "healthcare-systems-operator")
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertIn("IHI Triple Aim", d["methods"])
        self.assertTrue(all(d["memory_layers"].values()))

    def test_spawn_valid_exit0(self) -> None:
        r = _run("spawn", "coder-generator", "--tool", "read_file")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["decision"], "granted")

    def test_spawn_unknown_exit2(self) -> None:
        r = _run("spawn", "ghost-persona")
        self.assertEqual(r.returncode, 2)

    def test_spawn_overreach_exit2(self) -> None:
        r = _run("spawn", "healthcare-systems-operator", "--tool", "git_push")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(json.loads(r.stdout)["decision"], "refused")


if __name__ == "__main__":
    unittest.main()
