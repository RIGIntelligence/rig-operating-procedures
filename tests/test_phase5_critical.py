"""Phase 5 — Critical Process Spotlight (identify + tighter energy SLA + visual proof + g12).

Proves the DoD: a sample mission declares 3-5 critical processes; each gets a tighter energy SLA
and a hash-bound visual proof; break one (failed test, surprising count, tampered screenshot, or
unavailable capture) → g12 blocks, visibly. Honest-unavailable: no browser/adapter → distinct
VISUAL_PROOF_UNAVAILABLE, never a fake green. Load-bearing: the energy gate now blocks the seal.

Run: python3 -m unittest tests.test_phase5_critical
"""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from app_studio.energy import score_energy
from app_studio.gates.g12_critical_visual import g12_critical_visual, g12_gate_result
from app_studio.process.critical_spotlight import (
    CRITICAL_P_FLOOR, identify_critical, prove_critical,
)
from app_studio.process.visual_proof import (
    VisualProofRequest, capture_visual_proof, verify_visual_proof,
)
from app_studio.proof import STATUS_FAIL, STATUS_PASS, STATUS_VISUAL_PROOF_UNAVAILABLE

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "rig-v1000-mission"


def _spec():
    return json.loads((EXAMPLE / "SpecPacket.json").read_text())


def _fake_capture(req: VisualProofRequest):
    """A deterministic stand-in for the Interceptor adapter: returns real bytes (no browser),
    so the hash-binding + verify logic is exercised. NOT used in production (None → unavailable)."""
    return (f"PNG::{req.process_id}".encode(), json.dumps({"steps": list(req.steps)}).encode())


class TestIdentify(unittest.TestCase):
    def test_example_spec_yields_3_to_5_processes(self) -> None:
        r = identify_critical(_spec())
        self.assertTrue(r.ok, r.failures)
        procs = r.packet["processes"]
        self.assertTrue(3 <= len(procs) <= 5)
        for p in procs:
            self.assertEqual(p["gate_sla"]["p_floor"], CRITICAL_P_FLOOR)
            self.assertTrue(p["visual_proof_required"])
            self.assertTrue(p["done_test"])  # carries the verifyCommand

    def test_too_few_capabilities_fails(self) -> None:
        spec = _spec()
        spec["criticalCapabilities"] = spec["criticalCapabilities"][:2]
        self.assertFalse(identify_critical(spec).ok)

    def test_too_many_capabilities_fails(self) -> None:
        spec = _spec()
        base = spec["criticalCapabilities"]
        spec["criticalCapabilities"] = base + [
            {"id": f"x{i}", "statement": "s", "verifyCommand": "c"} for i in range(4)
        ]
        self.assertFalse(identify_critical(spec).ok)


class TestVisualProof(unittest.TestCase):
    def test_capture_writes_and_verifies(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            req = VisualProofRequest("p1", "http://localhost:5173", ("open", "click"))
            proof = capture_visual_proof(req, tmp, capture_fn=_fake_capture)
            self.assertTrue(proof.available)
            self.assertTrue((Path(tmp) / proof.screenshot_rel).exists())
            self.assertEqual(verify_visual_proof(proof, tmp), [])

    def test_unavailable_without_adapter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proof = capture_visual_proof(VisualProofRequest("p1", "x"), tmp, capture_fn=None)
            self.assertFalse(proof.available)
            self.assertTrue(verify_visual_proof(proof, tmp))  # not a verified capture

    def test_tampered_screenshot_is_red(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proof = capture_visual_proof(VisualProofRequest("p1", "x"), tmp, capture_fn=_fake_capture)
            (Path(tmp) / proof.screenshot_rel).write_bytes(b"TAMPERED")
            failures = verify_visual_proof(proof, tmp)
            self.assertTrue(any("tampered" in f for f in failures))


class TestTighterEnergySLA(unittest.TestCase):
    def test_critical_floor_is_stricter(self) -> None:
        # Find a page count that passes the GLOBAL floor (0.01) but BLOCKS at critical (0.05).
        # The exact value shifts as the baseline corpus grows, so we search dynamically.
        for n in range(4, 30):
            loose = score_energy({"pages": n}, p_floor=0.01)
            tight = score_energy({"pages": n}, p_floor=CRITICAL_P_FLOOR)
            pages = next(v for v in loose.verdicts if v.feature == "pages")
            if 0.01 < pages.tail_prob < CRITICAL_P_FLOOR:
                self.assertTrue(loose.ok, f"pages={n} should pass global gate")
                self.assertFalse(tight.ok, f"pages={n} should fail critical gate")
                return
        self.fail("No page count found in window (0.01, CRITICAL_P_FLOOR) in range 4-30")


class TestG12SealGate(unittest.TestCase):
    def _procs(self):
        return [{"id": "c0", "visual_proof_required": True},
                {"id": "c1", "visual_proof_required": True}]

    def _proofs(self, tmp):
        return {pid: capture_visual_proof(VisualProofRequest(pid, "x"), tmp, capture_fn=_fake_capture)
                for pid in ("c0", "c1")}

    def test_all_green_seals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            r = g12_critical_visual(self._procs(), {"c0": True, "c1": True},
                                    {"c0": True, "c1": True}, self._proofs(tmp), tmp)
            self.assertEqual(r.status, STATUS_PASS, r.detail)
            self.assertEqual(g12_gate_result(r).exit_code, 0)

    def test_failed_test_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            r = g12_critical_visual(self._procs(), {"c0": True, "c1": False},
                                    {"c0": True, "c1": True}, self._proofs(tmp), tmp)
            self.assertEqual(r.status, STATUS_FAIL)

    def test_energy_block_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            r = g12_critical_visual(self._procs(), {"c0": True, "c1": True},
                                    {"c0": True, "c1": False}, self._proofs(tmp), tmp)
            self.assertEqual(r.status, STATUS_FAIL)

    def test_visual_unavailable_is_distinct_nonpass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proofs = self._proofs(tmp)
            proofs["c1"] = capture_visual_proof(VisualProofRequest("c1", "x"), tmp, capture_fn=None)
            r = g12_critical_visual(self._procs(), {"c0": True, "c1": True},
                                    {"c0": True, "c1": True}, proofs, tmp)
            self.assertEqual(r.status, STATUS_VISUAL_PROOF_UNAVAILABLE)
            self.assertNotEqual(r.status, STATUS_PASS)
            self.assertEqual(g12_gate_result(r).exit_code, 81)

    def test_tampered_visual_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proofs = self._proofs(tmp)
            (Path(tmp) / proofs["c0"].screenshot_rel).write_bytes(b"TAMPERED")
            r = g12_critical_visual(self._procs(), {"c0": True, "c1": True},
                                    {"c0": True, "c1": True}, proofs, tmp)
            self.assertEqual(r.status, STATUS_FAIL)

    def test_no_processes_cannot_seal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(g12_critical_visual([], {}, {}, {}, tmp).status, STATUS_FAIL)


class TestProveEndToEnd(unittest.TestCase):
    def test_identify_then_prove_all_green(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ident = identify_critical(_spec())
            procs = ident.packet["processes"]
            proofs = {p["id"]: capture_visual_proof(VisualProofRequest(p["id"], "x"), tmp, _fake_capture)
                      for p in procs}
            r = prove_critical(
                ident.packet,
                results_by_id={p["id"]: True for p in procs},
                observed_counts_by_id={p["id"]: {"pages": 2, "integrations": 1} for p in procs},
                visual_by_id=proofs, mission_dir=tmp,
            )
            self.assertTrue(r.ok, r.report.detail)

    def test_break_one_critical_blocks_seal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ident = identify_critical(_spec())
            procs = ident.packet["processes"]
            proofs = {p["id"]: capture_visual_proof(VisualProofRequest(p["id"], "x"), tmp, _fake_capture)
                      for p in procs}
            results = {p["id"]: True for p in procs}
            results[procs[0]["id"]] = False  # break ONE critical process's dedicated test
            r = prove_critical(
                ident.packet, results_by_id=results,
                observed_counts_by_id={p["id"]: {"pages": 2} for p in procs},
                visual_by_id=proofs, mission_dir=tmp,
            )
            self.assertFalse(r.ok)
            self.assertEqual(r.report.status, STATUS_FAIL)


if __name__ == "__main__":
    unittest.main()
