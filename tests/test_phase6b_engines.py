"""Phase 6B — the 6 IQRSQPI packet-generator engines (non-vacuity + end-to-end generate).

Each engine: valid input → a packet that re-validates through its contracts/v1 model AND
satisfies its harness-relevant rule; a planted bad input → EngineError (non-vacuity). Then the
capstone: chain all 6 engines → a fully GENERATED mission whose chain the v1000 harness PASSes
(the GENERATE side feeding the ENFORCE side, end to end).

Run: python3 -m unittest tests.test_phase6b_engines
"""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from app_studio.checks.rig_v1000_harness import run_harness
from app_studio.contracts.v1 import (
    PlanPacket,
    QuestionLedgerPacket,
    ResearchPacket,
    SpecPacket,
    TestPlanPacket,
    UXWorkflowPacket,
)
from app_studio.mission import Mission
from app_studio.process.engines import (
    EngineError,
    esc_generate,
    flowframe_generate,
    glim_generate,
    planforge_generate,
    spectra_generate,
    verify_ux_generate,
)

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "rig-v1000-mission"
MID = "engine-dogfood"


# ── sample inputs (deterministic) ──────────────────────────────────────────────────────────
def _rounds():
    return [{"questions": [f"q{i}?"], "answers": [f"a{i}"]} for i in range(1, 4)]


def _claims():
    return [{"claim": "the harness gates the chain", "source": "rig_v1000_harness.py", "confidence": 0.95},
            {"claim": "energy is honest", "source": "calibration v2 card", "confidence": 0.9}]


def _caps():
    return [{"id": f"c{i}", "statement": f"must work {i}", "verify_command": f"run {i}"} for i in range(3)]


# the example mission's ProofPacket already declares GREEN results for these 3 cap ids; using
# them in SPECTRA lets the UNMODIFIED example ProofPacket close the generated mission (no hash break)
def _example_caps():
    return [{"id": "harness-rejects-incomplete", "statement": "harness rejects incomplete", "verify_command": "x"},
            {"id": "hashchain-verified", "statement": "hash chain verifies", "verify_command": "y"},
            {"id": "gate-d-blocks-unapproved", "statement": "gate-d blocks", "verify_command": "z"}]


def _screens():
    return [{"id": "home", "name": "Home", "state_transition": "draft -> active"},
            {"id": "detail", "name": "Detail", "state_transition": "active -> done"}]


def _workflows():
    return [{"id": "flow", "transitions": [{"from": "home", "to": "detail", "event": "open"},
                                           {"from": "detail", "to": "home", "event": "back"}]}]


def _chunks():
    return [{"id": "ch1", "description": "build", "acceptance_check": "compiles", "proof_command": "python3 -c pass"}]


def _checks():
    return [{"id": "t1", "command": "python3 -m unittest", "expected": "exit 0"}]


class TestEnginesValid(unittest.TestCase):
    def test_glim_valid_and_revalidates(self) -> None:
        pkt = glim_generate(_rounds(), mission_id=MID)
        self.assertIsInstance(pkt, QuestionLedgerPacket)
        self.assertGreaterEqual(len(pkt.grill_loops), 3)
        QuestionLedgerPacket.model_validate(pkt.to_packet_dict())  # round-trips

    def test_esc_valid(self) -> None:
        pkt = esc_generate(_claims(), mission_id=MID)
        self.assertIsInstance(pkt, ResearchPacket)
        self.assertTrue(all(c.source for c in pkt.claims))

    def test_spectra_valid_3_to_5(self) -> None:
        pkt = spectra_generate(mission_id=MID, acceptance_criteria=["x works"],
                               deterministic=["parse"], agentic=[], critical_capabilities=_caps())
        self.assertIsInstance(pkt, SpecPacket)
        self.assertTrue(3 <= len(pkt.critical_capabilities) <= 5)

    def test_flowframe_valid_no_orphans(self) -> None:
        pkt = flowframe_generate(mission_id=MID, screens=_screens(), workflows=_workflows())
        self.assertIsInstance(pkt, UXWorkflowPacket)

    def test_planforge_valid_independently_verifiable(self) -> None:
        pkt = planforge_generate(mission_id=MID, route="B2", chunks=_chunks())
        self.assertIsInstance(pkt, PlanPacket)
        self.assertTrue(all(c.independently_verifiable for c in pkt.chunks))

    def test_verify_ux_valid(self) -> None:
        pkt = verify_ux_generate(_checks(), mission_id=MID)
        self.assertIsInstance(pkt, TestPlanPacket)
        self.assertTrue(pkt.checks)


class TestEnginesNonVacuity(unittest.TestCase):
    def test_glim_too_few_rounds_raises(self) -> None:
        with self.assertRaises(EngineError):
            glim_generate(_rounds()[:2], mission_id=MID)

    def test_glim_empty_answers_raises(self) -> None:
        with self.assertRaises(EngineError):
            glim_generate([{"questions": ["q"], "answers": []}] * 3, mission_id=MID)

    def test_esc_bad_confidence_raises(self) -> None:
        with self.assertRaises(EngineError):
            esc_generate([{"claim": "x", "source": "s", "confidence": 2.0}], mission_id=MID)

    def test_esc_missing_source_raises(self) -> None:
        with self.assertRaises(EngineError):
            esc_generate([{"claim": "x", "confidence": 0.5}], mission_id=MID)

    def test_spectra_too_few_caps_raises(self) -> None:
        with self.assertRaises(EngineError):
            spectra_generate(mission_id=MID, acceptance_criteria=["x"], deterministic=[], agentic=[],
                             critical_capabilities=_caps()[:2])

    def test_flowframe_orphan_raises(self) -> None:
        screens = _screens() + [{"id": "ghost", "name": "Ghost", "state_transition": "a -> b"}]
        with self.assertRaises(EngineError):
            flowframe_generate(mission_id=MID, screens=screens, workflows=_workflows())

    def test_planforge_bad_route_raises(self) -> None:
        with self.assertRaises(EngineError):
            planforge_generate(mission_id=MID, route="B9", chunks=_chunks())

    def test_planforge_missing_proof_raises(self) -> None:
        with self.assertRaises(EngineError):
            planforge_generate(mission_id=MID, route="B1",
                               chunks=[{"id": "c", "acceptance_check": "ok"}])

    def test_verify_ux_empty_raises(self) -> None:
        with self.assertRaises(EngineError):
            verify_ux_generate([], mission_id=MID)


class TestGeneratedMissionPassesHarness(unittest.TestCase):
    """Capstone: the 6 engines GENERATE the middle packets; combined with Intent/EvolveRoute/
    Proof/Done (from the example), the v1000 harness PASSes the assembled mission."""

    def test_engines_feed_enforce_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as t:
            mdir = Path(t) / "m"
            mid = "rig-v1000-local-process-pack"  # match example Intent/Proof missionId
            m = Mission.new(mdir, mid, "generate then enforce")

            # Intent comes from the example (the loop's input); seal it first.
            from app_studio.contracts.v1 import PACKET_BY_FILENAME
            intent = PACKET_BY_FILENAME["IntentPacket.json"].model_validate(
                json.loads((EXAMPLE / "IntentPacket.json").read_text()))
            m.seal_packet(intent)

            # GENERATE the middle packets via the engines.
            m.seal_packet(glim_generate(_rounds(), mission_id=mid))
            m.seal_packet(esc_generate(_claims(), mission_id=mid))
            m.seal_packet(spectra_generate(
                mission_id=mid, acceptance_criteria=["harness PASSes the generated chain"],
                deterministic=["packet build"], agentic=[], critical_capabilities=_example_caps()))
            m.seal_packet(flowframe_generate(mission_id=mid, screens=_screens(), workflows=_workflows()))
            m.seal_packet(planforge_generate(mission_id=mid, route="B2", chunks=_chunks()))
            m.seal_packet(verify_ux_generate(_checks(), mission_id=mid))

            # EvolveRoute + Proof + Done from the example. Route must match the generated plan (B2).
            evolve = PACKET_BY_FILENAME["EvolveRoutePacket.json"].model_validate(
                json.loads((EXAMPLE / "EvolveRoutePacket.json").read_text()))
            evolve = evolve.model_copy(update={"route": "B2"})  # align with the generated PlanPacket
            m.seal_packet(evolve)

            # The UNMODIFIED example ProofPacket already declares GREEN results for the example
            # cap ids SPECTRA used — so its hashChain self-verify still holds (no content edit).
            proof = PACKET_BY_FILENAME["ProofPacket.json"].model_validate(
                json.loads((EXAMPLE / "ProofPacket.json").read_text()))
            m.seal_packet(proof)
            shutil.copy(EXAMPLE / "DoneContract.md", mdir / "DoneContract.md")

            self.assertEqual(m.store.verify_chain(), [])
            result = run_harness(mdir)
            self.assertEqual(result.status, "PASS", result.failures)


if __name__ == "__main__":
    unittest.main()
