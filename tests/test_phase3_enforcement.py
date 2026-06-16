"""Phase 3 — enforcement core: doctrine linter, Gate-D approval, doctor (non-vacuity).

Dogfood: this repo lints green. Each rule's FAIL arm is independently proven RED. Approval is
fail-closed (planned outward action without an exact typed phrase is denied; a wrong phrase
writes nothing). Doctor goes RED when the repo it checks is broken.

Run: python3 -m unittest tests.test_phase3_enforcement
"""
from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from app_studio.contracts.v1 import PACKET_BY_FILENAME
from app_studio.mission import Mission
from app_studio.process.approval import grant_approval, required_phrase, verify_approval
from app_studio.process.doctor import doctor
from app_studio.process.doctrine_linter import (
    FAIL,
    PASS,
    _rule_cards_frozen,
    _rule_contract_types,
    _rule_no_secrets,
    lint,
)

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "rig-v1000-mission"


def _status(report, rule_id):
    return next(r.status for r in report.results if r.rule_id == rule_id)


def _full_mission(dst: Path) -> Mission:
    m = Mission.new(dst, "rig-v1000-local-process-pack", "lint it")
    for fn, model in PACKET_BY_FILENAME.items():
        m.seal_packet(model.model_validate(json.loads((EXAMPLE / fn).read_text())))
    shutil.copy(EXAMPLE / "DoneContract.md", dst / "DoneContract.md")
    return m


class TestRepoDogfood(unittest.TestCase):
    def test_repo_lints_green(self) -> None:
        report = lint(repo_root=ROOT)
        self.assertTrue(report.ok, [f.to_dict() for f in report.failures()])
        for rid in ("D1", "D2", "D3", "D4"):
            self.assertEqual(_status(report, rid), PASS, f"{rid} should PASS on this repo")


class TestRepoRulesRed(unittest.TestCase):
    def test_cards_frozen_pass_then_red(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cards = Path(tmp) / "artifacts" / "source-cards"
            cards.mkdir(parents=True)
            (cards / "c1.md").write_text("doctrine body", encoding="utf-8")
            sha = hashlib.sha256((cards / "c1.md").read_bytes()).hexdigest()
            (cards / "HASHES.json").write_text(
                json.dumps({"schema": "rig-source-cards/1", "cards": [{"file": "c1.md", "sha256": sha}]}),
                encoding="utf-8",
            )
            self.assertEqual(_rule_cards_frozen(Path(tmp))[0], PASS)
            (cards / "c1.md").write_text("TAMPERED", encoding="utf-8")
            self.assertEqual(_rule_cards_frozen(Path(tmp))[0], FAIL)

    def test_contract_types_red_on_mismatch(self) -> None:
        # planted divergence between rules.json packetOrder and the typed registry
        bad = ["IntentPacket.json", "GhostPacket.json"]
        with mock.patch("app_studio.process.doctrine_linter.packet_order", return_value=bad):
            self.assertEqual(_rule_contract_types(ROOT)[0], FAIL)

    def test_no_secrets_red_on_planted_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp) / "app_studio"
            pkg.mkdir(parents=True)
            # innocent "sk-"/"task-" style strings must NOT false-positive
            (pkg / "clean.py").write_text('name = "task-tracker"  # disk-cache, risk-free\n', encoding="utf-8")
            self.assertEqual(_rule_no_secrets(Path(tmp))[0], PASS)
            # a credential-SHAPED literal (real AWS key shape) must -> FAIL
            (pkg / "leak.py").write_text('AWS = "AKIAIOSFODNN7EXAMPLE0"\n', encoding="utf-8")
            self.assertEqual(_rule_no_secrets(Path(tmp))[0], FAIL)


class TestMissionRules(unittest.TestCase):
    def test_full_mission_rules_green(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            m = _full_mission(Path(tmp) / "m")
            report = lint(mission_dir=m.dir)
            for rid in ("D5", "D6", "D7", "D8"):
                self.assertEqual(_status(report, rid), PASS, f"{rid} should PASS")

    def test_tampered_chain_is_red(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            m = _full_mission(Path(tmp) / "m")
            p = m.dir / "IntentPacket.json"
            d = json.loads(p.read_text())
            d["objective"] = "SILENT EDIT"
            p.write_text(json.dumps(d, indent=2), encoding="utf-8")
            report = lint(mission_dir=m.dir)
            self.assertEqual(_status(report, "D6"), FAIL)

    def test_incomplete_mission_harness_red(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            m = Mission.new(Path(tmp) / "m", "demo", "x")
            m.seal_packet(PACKET_BY_FILENAME["IntentPacket.json"].model_validate(
                json.loads((EXAMPLE / "IntentPacket.json").read_text())
            ))
            report = lint(mission_dir=m.dir)
            self.assertEqual(_status(report, "D7"), FAIL)  # incomplete chain
            self.assertEqual(_status(report, "D5"), PASS)  # but order so far is legal


class TestApproval(unittest.TestCase):
    def _mission_with_outward(self, d: Path, actions) -> None:
        d.mkdir(parents=True, exist_ok=True)
        (d / "mission.json").write_text(json.dumps({"missionId": "m1"}), encoding="utf-8")
        (d / "SpecPacket.json").write_text(
            json.dumps({"packet": "SpecPacket", "missionId": "m1", "plannedOutwardActions": actions}),
            encoding="utf-8",
        )

    def test_no_outward_is_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "m"
            self._mission_with_outward(d, [])
            self.assertTrue(verify_approval(d).allowed)

    def test_outward_without_approval_denied(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "m"
            self._mission_with_outward(d, ["deploy"])
            decision = verify_approval(d)
            self.assertFalse(decision.allowed)
            self.assertEqual(decision.required, "APPROVE m1")

    def test_grant_wrong_phrase_denied_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "m"
            self._mission_with_outward(d, ["deploy"])
            decision = grant_approval(d, "APPROVE wrong-id")
            self.assertFalse(decision.allowed)
            self.assertFalse((d / "GateDApproval.json").exists())

    def test_grant_correct_phrase_then_allowed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "m"
            self._mission_with_outward(d, ["deploy"])
            self.assertTrue(grant_approval(d, required_phrase("m1")).allowed)
            self.assertTrue((d / "GateDApproval.json").exists())
            self.assertTrue(verify_approval(d).allowed)


class TestDoctor(unittest.TestCase):
    def test_doctor_repo_green(self) -> None:
        self.assertTrue(doctor(ROOT).ok)

    def test_doctor_red_on_broken_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cards = Path(tmp) / "artifacts" / "source-cards"
            cards.mkdir(parents=True)
            (cards / "c1.md").write_text("body", encoding="utf-8")
            (cards / "HASHES.json").write_text(
                json.dumps({"cards": [{"file": "c1.md", "sha256": "0" * 64}]}), encoding="utf-8"
            )  # recorded hash is wrong -> D1 FAIL -> doctor RED
            self.assertFalse(doctor(Path(tmp)).ok)


if __name__ == "__main__":
    unittest.main()
