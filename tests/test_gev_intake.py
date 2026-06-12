"""test_gev_intake.py — p1-gev-intake: deterministic GEV scorer + promotion sealing.

HERMETIC. No live DB, no network. Uses tests/_fakedb.py for the in-memory
connection and an injected deterministic LLM stub for the doctrine rubric.

Run hermetically:
    env -u JIB_DATABASE_URL python3 -m unittest tests.test_gev_intake

What this proves (each test maps to a doctrine law):
  (a) a planted GPL fixture with an otherwise-high score is BLOCKED — license_ok
      False HARD-FAILS promotion regardless of score (license whitelist).
  (b) a clean MIT high-score candidate PROMOTES and seals a proof row that
      VERIFIES on the existing chain (proof.verify_packet_sha256 + prev-linkage).
  (c) a forged/tampered proof FAILS verification (adversarial / non-vacuity).
  (d) promotion_rate telemetry computes correctly (promoted / total scored).
  (e) a below-threshold MIT candidate is REJECTED, never promoted.

Plus:
  - deterministic scorer is reproducible (same input → same score/breakdown).
  - the LLM doctrine step is dependency-injected: a good stub drives PASS,
    an erroring/garbage stub falls back deterministically and is labelled.
  - promotion without a valid Gate-D typed phrase is DENIED.
  - re-promoting the same record raises the append-only violation.
"""
from __future__ import annotations

import unittest

import app_studio.corpus.gev as gev
import app_studio.corpus.promotion as promo
from app_studio.proof import verify_packet_sha256
from tests._fakedb import FakeConn


# ── fixtures ────────────────────────────────────────────────────────────────

def _artifact(**over):
    """A high-quality MIT candidate by default; override fields per test."""
    base = {
        "source_url": "https://github.com/acme/widget",
        "domain": "finance",
        "archetype": "dashboard",
        "keywords": ["revenue", "kpi", "margin"],
        "license": "MIT",
        "stars": 4200,
        "tests_exist": True,
        "readme_quality": 0.9,      # 0..1
        "recency_days": 20,         # days since last update
        "dedup_distance": 0.8,      # 0..1, higher = more novel
        "content": "A polished finance dashboard with KPI cards and tests.",
    }
    base.update(over)
    return base


def _good_llm(prompt: str, model: str) -> str:
    """Deterministic LLM stub that returns a clean PASS verdict as JSON."""
    return '{"verdict": "PASS_TO_VERIFIER", "rationale": "specific and well-tested"}'


def _blocking_llm(prompt: str, model: str) -> str:
    return '{"verdict": "BLOCK", "rationale": "off-doctrine"}'


def _garbage_llm(prompt: str, model: str) -> str:
    return "not json at all"


def _erroring_llm(prompt: str, model: str) -> str:
    raise RuntimeError("planted LLM failure")


# ── (deterministic core) ─────────────────────────────────────────────────────

class TestDeterministicScorer(unittest.TestCase):
    def test_reproducible(self):
        a = _artifact()
        r1 = gev.score_candidate(a)
        r2 = gev.score_candidate(a)
        self.assertEqual(r1, r2, "same input must yield identical score/breakdown")
        self.assertIn("score", r1)
        self.assertIn("breakdown", r1)
        self.assertIn("license_ok", r1)
        self.assertGreaterEqual(r1["score"], 0.0)
        self.assertLessEqual(r1["score"], 10.0)

    def test_high_quality_mit_scores_high_and_license_ok(self):
        r = gev.score_candidate(_artifact())
        self.assertTrue(r["license_ok"])
        self.assertGreaterEqual(r["score"], promo.PROMOTION_THRESHOLD)

    def test_license_whitelist(self):
        for lic in ("MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC"):
            self.assertTrue(gev.score_candidate(_artifact(license=lic))["license_ok"], lic)
        for lic in ("GPL-3.0", "AGPL-3.0", "", "Unknown", "proprietary"):
            self.assertFalse(gev.score_candidate(_artifact(license=lic))["license_ok"], lic)

    def test_no_network_in_scorer(self):
        """The deterministic scorer never touches the network (pure function)."""
        import urllib.request
        orig = urllib.request.urlopen

        def _boom(*a, **k):  # pragma: no cover - only fires on violation
            raise AssertionError("scorer attempted network I/O")

        urllib.request.urlopen = _boom  # type: ignore[assignment]
        try:
            gev.score_candidate(_artifact())
        finally:
            urllib.request.urlopen = orig


class TestInjectedDoctrineRubric(unittest.TestCase):
    def test_good_stub_drives_pass_labelled_llm(self):
        verdict = gev.evaluate_doctrine(_artifact(), llm=_good_llm)
        self.assertEqual(verdict["verdict"], "PASS_TO_VERIFIER")
        self.assertEqual(verdict["source"], "llm")

    def test_blocking_stub(self):
        verdict = gev.evaluate_doctrine(_artifact(), llm=_blocking_llm)
        self.assertEqual(verdict["verdict"], "BLOCK")
        self.assertEqual(verdict["source"], "llm")

    def test_garbage_falls_back_deterministic(self):
        verdict = gev.evaluate_doctrine(_artifact(), llm=_garbage_llm)
        self.assertEqual(verdict["source"], "deterministic-fallback")
        self.assertIn(verdict["verdict"], ("PASS_TO_VERIFIER", "LOOP_BACK", "BLOCK"))

    def test_erroring_falls_back_deterministic(self):
        verdict = gev.evaluate_doctrine(_artifact(), llm=_erroring_llm)
        self.assertEqual(verdict["source"], "deterministic-fallback")


# ── promotion state machine + proof sealing ──────────────────────────────────

class _Base(unittest.TestCase):
    def _seed_conn(self, **art):
        """Build a fake conn seeded with one staged rag_patterns row, return (conn, id)."""
        a = _artifact(**art)
        conn = FakeConn(seed_rows=[{
            "domain": a["domain"], "archetype": a["archetype"],
            "keywords": a["keywords"], "source": "github",
            "source_url": a["source_url"], "license": a["license"],
            "stars": a["stars"], "hints": {}, "content": a["content"],
            "status": "staged",
        }])
        conn.commit()  # land the seed in the durable store
        rid = conn.rag_pattern_id(a["source_url"])
        return conn, rid, a


class TestPromotion(_Base):
    def test_gpl_high_score_is_blocked(self):
        """(a) GPL fixture w/ otherwise-high score → license_ok False → never promoted."""
        conn, rid, a = self._seed_conn(license="GPL-3.0")
        result = promo.evaluate_and_promote(rid, a, conn, llm=_good_llm, approval=None)
        self.assertEqual(result["final_status"], "rejected")
        self.assertFalse(result["promoted"])
        self.assertIn("license", result["reason"].lower())
        self.assertEqual(conn.pattern_status(rid), "rejected")
        # No proof row sealed for a license-blocked record.
        self.assertEqual(conn.count_proofs(), 0)

    def test_clean_mit_promotes_and_seals_verifiable_proof(self):
        """(b) clean MIT high-score → promoted → seals a proof that verifies."""
        conn, rid, a = self._seed_conn()
        approval = promo.required_approval("agentforge-1000x")
        result = promo.evaluate_and_promote(
            rid, a, conn, llm=_good_llm, approval=approval, mission_id="agentforge-1000x"
        )
        self.assertTrue(result["promoted"], result.get("reason"))
        self.assertEqual(result["final_status"], "promoted")
        self.assertEqual(conn.pattern_status(rid), "promoted")
        # Exactly one sealed proof row, and it self-verifies.
        proofs = conn.proof_rows()
        self.assertEqual(len(proofs), 1)
        packet = proofs[0]["payload"]
        self.assertTrue(verify_packet_sha256(packet), "sealed proof must self-verify")
        # The stored packet_sha256 column matches the packet's own self-hash.
        self.assertEqual(proofs[0]["packet_sha256"], packet["packet_sha256"])
        # Genesis link: prev is None.
        self.assertIsNone(proofs[0]["prev_sha256"])

    def test_tampered_proof_fails_verification(self):
        """(c) forge a sealed proof's verdict → recomputed hash mismatch → RED."""
        conn, rid, a = self._seed_conn()
        approval = promo.required_approval("agentforge-1000x")
        promo.evaluate_and_promote(
            rid, a, conn, llm=_good_llm, approval=approval, mission_id="agentforge-1000x"
        )
        packet = conn.proof_rows()[0]["payload"]
        self.assertTrue(verify_packet_sha256(packet))
        # Tamper: bump the recorded GEV score inside the sealed packet.
        forged = dict(packet)
        forged["gev"] = dict(forged["gev"])
        forged["gev"]["score"] = 10.0
        self.assertFalse(verify_packet_sha256(forged), "tampered packet must fail verify")

    def test_below_threshold_mit_is_rejected(self):
        """(e) low-quality MIT (below score threshold) → rejected, never promoted."""
        conn, rid, a = self._seed_conn(
            stars=1, tests_exist=False, readme_quality=0.0,
            recency_days=4000, dedup_distance=0.0,
        )
        # Sanity: it really is below threshold deterministically.
        self.assertLess(gev.score_candidate(a)["score"], promo.PROMOTION_THRESHOLD)
        approval = promo.required_approval("agentforge-1000x")
        result = promo.evaluate_and_promote(
            rid, a, conn, llm=_good_llm, approval=approval, mission_id="agentforge-1000x"
        )
        self.assertFalse(result["promoted"])
        self.assertEqual(result["final_status"], "rejected")
        self.assertEqual(conn.pattern_status(rid), "rejected")
        self.assertEqual(conn.count_proofs(), 0)

    def test_llm_block_rejects_even_high_score(self):
        conn, rid, a = self._seed_conn()
        approval = promo.required_approval("agentforge-1000x")
        result = promo.evaluate_and_promote(
            rid, a, conn, llm=_blocking_llm, approval=approval, mission_id="agentforge-1000x"
        )
        self.assertFalse(result["promoted"])
        self.assertEqual(result["final_status"], "rejected")
        self.assertIn("verdict", result["reason"].lower())

    def test_promotion_denied_without_valid_approval(self):
        """Gate-D: a missing or wrong typed phrase never promotes a clean candidate."""
        conn, rid, a = self._seed_conn()
        # No approval at all → denied (stays candidate, not promoted).
        r1 = promo.evaluate_and_promote(
            rid, a, conn, llm=_good_llm, approval=None, mission_id="agentforge-1000x"
        )
        self.assertFalse(r1["promoted"])
        self.assertNotEqual(conn.pattern_status(rid), "promoted")
        self.assertEqual(conn.count_proofs(), 0)
        # Wrong phrase → denied.
        r2 = promo.evaluate_and_promote(
            rid, a, conn, llm=_good_llm, approval="APPROVE wrong-mission",
            mission_id="agentforge-1000x",
        )
        self.assertFalse(r2["promoted"])
        self.assertNotEqual(conn.pattern_status(rid), "promoted")

    def test_append_only_no_double_seal(self):
        """Re-promoting the same record raises the append-only violation."""
        conn, rid, a = self._seed_conn()
        approval = promo.required_approval("agentforge-1000x")
        promo.evaluate_and_promote(
            rid, a, conn, llm=_good_llm, approval=approval, mission_id="agentforge-1000x"
        )
        with self.assertRaises(ValueError):
            promo.evaluate_and_promote(
                rid, a, conn, llm=_good_llm, approval=approval, mission_id="agentforge-1000x"
            )


# ── telemetry ────────────────────────────────────────────────────────────────

class TestPromotionRateTelemetry(_Base):
    def test_promotion_rate_computes(self):
        """(d) by_status counts + promotion_rate = promoted / total scored."""
        # Seed 4 staged rows; promote 1, reject 2, leave 1 staged/candidate.
        rows = []
        for i in range(4):
            rows.append({
                "domain": "finance", "archetype": "dashboard",
                "keywords": ["k"], "source": "github",
                "source_url": f"https://github.com/acme/w{i}",
                "license": "MIT" if i < 3 else "GPL-3.0",
                "stars": 9000 if i == 0 else 1, "hints": {},
                "content": "x", "status": "staged",
            })
        conn = FakeConn(seed_rows=rows)
        conn.commit()

        # row0: promote; row1,row2: reject (low score); row3: GPL reject
        from app_studio.corpus.telemetry import status_breakdown, promotion_rate

        a0 = _artifact(source_url="https://github.com/acme/w0", stars=9000)
        promo.evaluate_and_promote(
            conn.rag_pattern_id(a0["source_url"]), a0, conn,
            llm=_good_llm, approval=promo.required_approval("m"), mission_id="m",
        )
        for i in (1, 2):
            ai = _artifact(
                source_url=f"https://github.com/acme/w{i}", stars=1,
                tests_exist=False, readme_quality=0.0, recency_days=5000,
                dedup_distance=0.0,
            )
            promo.evaluate_and_promote(
                conn.rag_pattern_id(ai["source_url"]), ai, conn,
                llm=_good_llm, approval=promo.required_approval("m"), mission_id="m",
            )
        a3 = _artifact(source_url="https://github.com/acme/w3", license="GPL-3.0", stars=9000)
        promo.evaluate_and_promote(
            conn.rag_pattern_id(a3["source_url"]), a3, conn,
            llm=_good_llm, approval=promo.required_approval("m"), mission_id="m",
        )

        breakdown = status_breakdown(conn)
        self.assertEqual(breakdown.get("promoted", 0), 1)
        self.assertEqual(breakdown.get("rejected", 0), 3)
        # promotion_rate = promoted / (promoted + rejected + candidate + staged)
        rate = promotion_rate(breakdown)
        self.assertAlmostEqual(rate, 1.0 / 4.0, places=6)


if __name__ == "__main__":
    unittest.main()
